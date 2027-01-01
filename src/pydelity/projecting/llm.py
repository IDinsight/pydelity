"""Asking the model to fill a window, and to review a window's answer.

A projector request carries the projector's instructions, which end with the answer
form, then the window's text and a cache point. Every window of a run sends the same
instructions, so later windows read them from the provider's prompt cache, and retries
read the whole request from it. A verifier request carries the verifier's
instructions, then the window's text, the answer with the checks it still fails, and a
cache point. Both go through assembly's `run_agent` with projection's model and
settings, so they stream and their errors are projection's.

The verifier's correction is used only when it passes every check.
"""

# Standard Library
import json

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field

# Third Party Library
from pydantic import JsonValue
from pydantic_ai.messages import CachePoint, UserContent

# Package Library
from pydelity.assembling.llm import StepModel, run_agent
from pydelity.assembling.schemas import (
    AnswerVerification,
    ProjectionCheckResult,
    RejectedCorrection,
)
from pydelity.costs.schemas import _ProjectionTarget
from pydelity.pipeline import current as publication
from pydelity.projecting.agents import (
    PROJECTOR,
    VERIFIER,
    create_projector_agent,
    create_verifier_agent,
    window_label,
)
from pydelity.projecting.decoding import _RejectedVerdict
from pydelity.projecting.places import Place, Window, local_places
from pydelity.projecting.schemas import (
    SentBackAnswer,
    WindowAnswer,
    WindowInputs,
    WindowVerifierVerdict,
)
from pydelity.projecting.validators import (
    ResolvedAnswer,
    check_results,
    resolve_answer,
    run_projection_checks,
)
from pydelity.providers.factory import _decoder_proof
from pydelity.providers.ledger_model import _plan_request, _Signature
from pydelity.providers.profiles import _AnswerFormat, parse_model
from pydelity.review import CheckFailure, ProjectionCheckName
from pydelity.utils.check_retries import RetryRule
from pydelity.utils.fingerprints import _DecoderProof, _RequestInputs
from pydelity.utils.prompts import PromptPair


def _verification(
    verdict: WindowVerifierVerdict | _RejectedVerdict,
    *,
    attempts: int,
    checks: Sequence[ProjectionCheckResult],
) -> AnswerVerification[WindowVerifierVerdict] | RejectedCorrection:
    """Record the verifier's review, using its correction when it passes every check.

    Parameters
    ----------
    verdict
        The verdict the verifier gave.
    attempts
        How many verdicts the verifier gave.
    checks
        Each check's result on the verdict's correction, empty when it has none.

    Returns
    -------
    AnswerVerification[WindowVerifierVerdict] | RejectedCorrection
        The review, with the checks a correction that is not used still fails.
    """

    if isinstance(verdict, _RejectedVerdict):
        return RejectedCorrection(
            attempts=attempts,
            correction_applied=False,
            correction_failures=[*checks],
            passed=False,
            problems=verdict.problems,
            rejected_correction=verdict.problem,
        )

    applied = verdict.corrected is not None and all(check.passed for check in checks)
    return AnswerVerification[WindowVerifierVerdict](
        attempts=attempts,
        correction_applied=applied,
        correction_failures=[]
        if applied
        else [check for check in checks if not check.passed],
        verdict=verdict,
    )


@dataclass(frozen=True)
class WindowRequest:
    """What a window's requests send, and what their answers are checked against.

    Attributes
    ----------
    pdf_sha256
        The source document digest for this text request.
    places
        Every place of ``document.json``, by reference.
    prompts
        The projector's instructions, with the user's and the answer form, and the
        window's text, starting ``Projection window <window id>.``.
    schema
        The domain schema in use.
    styles
        Whether quotes keep the styles of the characters they match.
    verifier_instructions
        The verifier's instructions, with the user's and the answer form, the same
        for every window of a run.
    window
        The window.
    """

    pdf_sha256: str
    places: Mapping[str, Place]
    prompts: PromptPair
    schema: Mapping[str, JsonValue]
    styles: bool
    verifier_instructions: str
    window: Window
    _resolved: dict[str, ResolvedAnswer] = field(
        compare=False, default_factory=dict, init=False, repr=False
    )

    def _content(self, review: str | None) -> list[UserContent]:
        """Keep the complete window and the optional review in dispatch order."""

        content: list[UserContent] = [self.prompts.user_message]
        if review is not None:
            content.append(review)
        content.append(CachePoint())
        return content

    def _signature(self, *, inputs: WindowInputs, review: str | None) -> _Signature:
        """Recreate the actual streamed request without opening a provider client."""

        choice = parse_model(inputs.model)
        settings = inputs.settings
        identity = _RequestInputs(
            agent=PROJECTOR if review is None else VERIFIER,
            bounds=None,
            check_retries=settings.check_retries,
            model=inputs.model,
            page_index=None,
            pdf_sha256=self.pdf_sha256,
            recover_obscured=publication.authorized(),
            step="projection",
            target=self.window.id,
        )
        return _plan_request(
            answer=_AnswerFormat(
                check_retries=settings.check_retries,
                instructions=self.prompts.system_message
                if review is None
                else self.verifier_instructions,
                output_type=WindowAnswer if review is None else WindowVerifierVerdict,
                strict=False,
            ),
            choice=choice,
            content=self._content(review),
            inputs=identity,
            pdf=None,
            settings=choice._settings(
                effort=settings.effort,
                max_output_tokens=settings.max_output_tokens,
                step=identity.step,
            ),
            streamed=True,
        )

    def checks(self, value: JsonValue) -> dict[ProjectionCheckName, list[CheckFailure]]:
        """Run every check on an answer's value.

        Parameters
        ----------
        value
            The answer's ``value``.

        Returns
        -------
        dict[ProjectionCheckName, list[CheckFailure]]
            Each check's failures, in the order the checks run.
        """

        return run_projection_checks(self.resolve(value), places=self.places)

    def resolve(self, value: JsonValue) -> ResolvedAnswer:
        """Find an answer's sources once, for its checks and for the merge.

        Parameters
        ----------
        value
            The answer's ``value``.

        Returns
        -------
        ResolvedAnswer
            The answer with its sources. A retried or corrected answer has its own.
        """

        # The text keeps the order of properties and tells 1 from 1.0 and true.
        key = json.dumps(value)
        if key not in self._resolved:
            self._resolved[key] = resolve_answer(
                value,
                places=local_places(self.window, places=self.places),
                schema=self.schema,
                styles=self.styles,
                window=self.window,
            )
        return self._resolved[key]


@dataclass(frozen=True)
class WindowResult:
    """The projector's accepted answer for a window.

    Attributes
    ----------
    answer
        The accepted answer.
    attempts
        How many answers the model gave: 1 plus the retries used.
    decoder
        The decoding checks on the accepted answer, when applicable.
    exhausted_strict
        One digest for each strict failure kept on the last allowed attempt.
    failures
        Each check's failures on the accepted answer, in the order the checks run,
        each with its ``left_because``.
    sent_back
        Each answer sent back for failing a check, in the order given.
    """

    answer: WindowAnswer
    attempts: int
    decoder: _DecoderProof | None
    exhausted_strict: list[str]
    failures: dict[ProjectionCheckName, list[CheckFailure]]
    sent_back: list[SentBackAnswer]


@dataclass(frozen=True)
class WindowReview:
    """The verifier's review of a window's answer.

    Attributes
    ----------
    decoder
        Evidence for this verdict or checked rejection alone.
    sent_back
        Each correction sent back for failing a check, in the order given.
    verification
        The review, with whether its correction is used.
    """

    decoder: _DecoderProof | None
    sent_back: list[SentBackAnswer]
    verification: AnswerVerification[WindowVerifierVerdict] | RejectedCorrection


async def ask_projector(request: WindowRequest, *, model: StepModel) -> WindowResult:
    """Ask the model to fill a window, with the checks enforced.

    Parameters
    ----------
    request
        The window's request.
    model
        Projection's model and settings. Requests are recorded for the projector,
        with no page and the window's ID as the target.

    Returns
    -------
    WindowResult
        The accepted answer, the number of answers, the checks it still fails and
        the answers sent back.

    Raises
    ------
    ProjectionError
        If the model refuses, runs out of output tokens, or never gives an answer
        that matches the answer format and preserves its JSON values.
    ProviderError
        If a request fails after the provider retries.
    """

    sent_back: list[SentBackAnswer] = []
    label = f"{window_label(request.window)}, {PROJECTOR}"
    retry_rule: RetryRule[ProjectionCheckName] = RetryRule()
    created = create_projector_agent(
        check_retries=model.settings.check_retries,
        checks=request.checks,
        instructions=request.prompts.system_message,
        label=label,
        model=model.model.for_agent(
            agent=PROJECTOR, target=_ProjectionTarget(request.window.id)
        ),
        retry_rule=retry_rule,
        sent_back=sent_back,
    )
    result = await run_agent(
        created,
        content=request._content(None),
        model=model,
        where=label,
    )
    return WindowResult(
        answer=result.output,
        attempts=result.usage.requests,
        decoder=_decoder_proof(agent=created, result=result),
        exhausted_strict=retry_rule._exhausted_strict(
            check_retries=model.settings.check_retries, result=result
        ),
        failures=retry_rule.kept,
        sent_back=sent_back,
    )


async def verify_window(
    request: WindowRequest, *, answer: WindowAnswer, model: StepModel, shown: str
) -> WindowReview:
    """Ask the verifier to review a window's answer, with the checks enforced.

    Parameters
    ----------
    request
        The window's request.
    answer
        The projector's accepted answer.
    model
        Projection's model and settings. Requests are recorded for the verifier,
        with no page and the window's ID as the target.
    shown
        The submitted answer and its current findings as shown to the verifier.

    Returns
    -------
    WindowReview
        The review and the corrections sent back.

    Raises
    ------
    ProjectionError
        If the verifier refuses, runs out of output tokens, or never gives a verdict
        that matches the verdict format.
    ProviderError
        If a request fails after the provider retries.
    """

    sent_back: list[SentBackAnswer] = []
    label = f"{window_label(request.window)}, {VERIFIER}"
    retry_rule: RetryRule[ProjectionCheckName] = RetryRule()
    created = create_verifier_agent(
        check_retries=model.settings.check_retries,
        checks=request.checks,
        instructions=request.verifier_instructions,
        label=label,
        model=model.model.for_agent(
            agent=VERIFIER, target=_ProjectionTarget(request.window.id)
        )._reviewing(answer),
        retry_rule=retry_rule,
        sent_back=sent_back,
    )
    result = await run_agent(
        created,
        content=request._content(shown),
        model=model,
        where=label,
    )
    verdict, attempts = result.output, result.usage.requests
    has_correction = (
        isinstance(verdict, _RejectedVerdict) or verdict.corrected is not None
    )
    return WindowReview(
        decoder=_decoder_proof(agent=created, result=result),
        sent_back=sent_back,
        verification=_verification(
            verdict,
            attempts=attempts,
            checks=check_results(
                retry_rule.kept if has_correction else {},
                attempts=attempts,
            ),
        ),
    )
