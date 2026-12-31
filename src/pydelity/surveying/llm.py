"""Asking the models to survey a PDF and to review the survey, and their errors.

Each request carries the PDF, or a PDF of a range of its pages, the text sent with it
and a cache point after them. The verifier's requests carry the PDF as the survey's
last request did, so they make no upload of their own unless the provider no longer
has the file. Every request streams, since an answer may hold up to
``advanced.survey.max_output_tokens`` tokens.
"""

# Standard Library
from collections.abc import Callable
from dataclasses import dataclass

# Third Party Library
from pydantic_ai import Agent, AgentRunResult
from pydantic_ai.exceptions import (
    ContentFilterError,
    OutputTokenLimitExceeded,
    UnexpectedModelBehavior,
)
from pydantic_ai.messages import CachePoint, UserContent

# Package Library
from pydelity.config.schemas import Config
from pydelity.costs.budget import (
    _PDF_TRANSPORT,
    TYPICAL_OUTPUT_TOKENS,
    TYPICAL_SURVEY_VERDICT_OUTPUT_TOKENS,
)
from pydelity.errors import ProviderError, SurveyError
from pydelity.extracting.rendering import PdfWorker
from pydelity.providers.factory import _run_model
from pydelity.providers.ledger_model import (
    LedgerModel,
    _document_prompt,
    _fallback,
    _prepared,
)
from pydelity.providers.profiles import PdfTransport, _AnswerFormat, parse_model
from pydelity.providers.uploads import (
    PdfAttachment,
    attach_pdf,
    is_missing_file,
    replace_missing_upload,
    with_upload_error,
)
from pydelity.review import CheckFailure, SurveyCheckName, SurveyHintName
from pydelity.surveying.agents import (
    SurveyChecks,
    create_survey_agent,
    create_verifier_agent,
)
from pydelity.surveying.prompts import verify_survey
from pydelity.surveying.schemas import (
    PdfFacts,
    SurveyAnswer,
    SurveyInputs,
    SurveyVerdict,
)
from pydelity.utils.check_retries import RetryRule
from pydelity.utils.fingerprints import _RequestInputs, _Review, prompt_hash
from pydelity.utils.pdf import PdfInfo, PdfRange, _pdf_evidence
from pydelity.utils.prompts import PromptPair

# The name of each of the survey's agents, in the ledger and in errors.
SURVEYOR = "surveyor"
VERIFIER = "verifier"


async def _run_agent[OutputT](
    *,
    agent: Agent[None, OutputT],
    agent_name: str,
    attachment: PdfAttachment,
    config: Config,
    prompts: PromptPair,
) -> AgentRunResult[OutputT]:
    """Run an agent once, with the PDF, the text and a cache point after them.

    Parameters
    ----------
    agent
        The survey agent or the verifier.
    agent_name
        `SURVEYOR` or `VERIFIER`, for the error message.
    attachment
        How the request carries the PDF.
    config
        The run's settings, for the output token limit.
    prompts
        The agent's messages.

    Returns
    -------
    AgentRunResult[OutputT]
        The run's result, whose output is the accepted answer.

    Raises
    ------
    ProviderError
        If a request fails after the provider retries. After a fallback to sending
        the PDF in the request, the error also gives the upload error.
    SurveyError
        If the model refuses, runs out of output tokens, or never gives an answer that
        matches the agent's answer format. The message names the verifier for the
        verifier's requests.
    """

    if agent_name == VERIFIER:
        who, task, answer = "The verifier", "review the survey", "verdict on the survey"
    else:
        who, task, answer = "The model", "survey the PDF", "survey answer"
    # The cache point makes Anthropic cache the instructions, the PDF and the text, so
    # each retry reads them from the cache.
    content: list[UserContent] = [
        attachment.content,
        prompts.user_message,
        CachePoint(),
    ]
    try:
        return await _run_model(agent=agent, content=content, streamed=True)
    except ProviderError as error:
        if attachment.upload_error is None:
            raise
        raise with_upload_error(error, attachment.upload_error) from None
    except ContentFilterError:
        raise SurveyError(f"{who} refused to {task}.")._for_display() from None
    except OutputTokenLimitExceeded:
        raise SurveyError(
            f"{who} used all "
            f"{config.advanced.survey.max_output_tokens:,} output tokens before "
            "finishing its answer. Raise advanced.survey.max_output_tokens, or lower "
            "advanced.survey.effort."
        )._for_display() from None
    except UnexpectedModelBehavior:
        retries = config.advanced.survey.check_retries
        raise SurveyError(
            f"{who} gave no usable {answer}: retry limit {retries}."
        )._for_display() from None


async def _run_with_upload[OutputT](  # noqa: PLR0913 - the run's parts and its PDF
    *,
    agent: Agent[None, OutputT],
    agent_name: str,
    attachment: PdfAttachment,
    pdf: PdfInfo | PdfRange,
    prompts: PromptPair,
    step: "SurveyStep",
) -> tuple[AgentRunResult[OutputT], PdfAttachment]:
    """Run an agent once, and again after a new upload if the provider lost the PDF.

    Parameters
    ----------
    agent
        The survey agent or the verifier.
    agent_name
        `SURVEYOR` or `VERIFIER`, for the error message.
    attachment
        How the requests carry the PDF.
    pdf
        The PDF the requests carry: the whole PDF or a range's.
    prompts
        The agent's messages.
    step
        The survey's settings and model.

    Returns
    -------
    tuple[AgentRunResult[OutputT], PdfAttachment]
        The run's result, and how its last request carried the PDF.

    Raises
    ------
    ProviderError
        If the provider rejects the new upload for an invalid API key or as too
        large, or a request fails after the provider retries.
    SurveyError
        If the model refuses, runs out of output tokens, or never gives an answer that
        matches the agent's answer format.
    """

    try:
        result = await _run_agent(
            agent=agent,
            agent_name=agent_name,
            attachment=attachment,
            config=step.config,
            prompts=prompts,
        )
    except ProviderError as error:
        if not is_missing_file(error, attachment):
            raise
        attachment = await replace_missing_upload(
            attachment=attachment,
            choice=step.config.survey_model,
            config=step.config,
            model=step.model,
            output_folder=step.config.output_folder,
            pdf=pdf,
            request_timeout_seconds=step.config.advanced.survey.request_timeout_seconds,
        )
        step.on_attached(attachment.transport)
        with _fallback(
            condition=_PDF_TRANSPORT,
            reason="Survey after replacing the PDF upload",
            typical=TYPICAL_SURVEY_VERDICT_OUTPUT_TOKENS
            if agent_name == VERIFIER
            else TYPICAL_OUTPUT_TOKENS,
        ):
            result = await _run_agent(
                agent=agent,
                agent_name=agent_name,
                attachment=attachment,
                config=step.config,
                prompts=prompts,
            )
    return result, attachment


@dataclass(frozen=True)
class ModelSurvey:
    """The model's accepted survey answer and how it was obtained.

    Attributes
    ----------
    answer
        The accepted answer.
    attachment
        How the last request carried the PDF.
    attempts
        How many answers the model gave: 1 plus the retries used.
    exhausted_strict
        One digest for each strict failure kept on the last allowed attempt.
    failures
        The original marked failures before review or clipping.
    """

    answer: SurveyAnswer
    attachment: PdfAttachment
    attempts: int
    exhausted_strict: list[str]
    failures: dict[SurveyCheckName, list[CheckFailure]]


@dataclass(frozen=True)
class ModelVerdict:
    """The verifier's verdict on the survey, and how it was obtained.

    Attributes
    ----------
    attachment
        How the verifier's last request carried the PDF.
    attempts
        How many verdicts the verifier gave: 1 plus the retries used.
    correction_failures
        Each check's failures on the verdict's correction, C1 to C8 in order, each
        with its ``left_because``, or ``None`` when it has no correction.
    verdict
        The verdict as the verifier gave it.
    """

    attachment: PdfAttachment
    attempts: int
    correction_failures: dict[SurveyCheckName, list[CheckFailure]] | None
    verdict: SurveyVerdict


@dataclass(frozen=True)
class SurveyRequest:
    """What one survey request is about: the whole PDF or a range of its pages.

    Attributes
    ----------
    checks
        Runs checks C1 to C8 on an answer or a correction, bounded to the range for a
        range request.
    hints
        Compares an answer with the hints on the request's pages.
    pages
        The range's pages, cut from the PDF, or ``None`` for the whole PDF.
    prompts
        The survey's messages for the request.
    """

    checks: SurveyChecks
    hints: Callable[[SurveyAnswer], dict[SurveyHintName, list[CheckFailure]]]
    pages: PdfRange | None
    prompts: PromptPair

    def _matches(
        self,
        *,
        answer: SurveyAnswer | None,
        bounds: tuple[int, int] | None,
        inputs: SurveyInputs,
        record: _Review | None,
    ) -> bool:
        """Rebuild the original invocation using only proven PDF evidence."""

        if record is None or not record.evidence.streamed:
            return False
        evidence = record.evidence
        if evidence.transport is None or evidence.pdf_sha256 is None:
            return False
        if record.proposal_sha256 != (prompt_hash(answer) if answer else None):
            return False
        choice = parse_model(inputs.model)
        target = (
            None if bounds is None else PdfRange._label(first=bounds[0], last=bounds[1])
        )
        request = _RequestInputs(
            agent=SURVEYOR if answer is None else VERIFIER,
            bounds=bounds,
            check_retries=inputs.settings.check_retries,
            model=inputs.model,
            page_index=None,
            pdf_sha256=inputs.pdf_sha256,
            recover_obscured=None,
            step="survey",
            target=target,
        )
        prompts = (
            self.prompts
            if answer is None
            else self._review(answer=answer, instructions=inputs.instructions)
        )
        settings, message, parameters = _prepared(
            answer=_AnswerFormat(
                check_retries=request.check_retries,
                instructions=prompts.system_message,
                output_type=SurveyAnswer if answer is None else SurveyVerdict,
                strict=None,
            ),
            choice=choice,
            content=[prompts.user_message, CachePoint()],
            settings=choice._settings(
                effort=inputs.settings.effort,
                max_output_tokens=inputs.settings.max_output_tokens,
                step="survey",
            ),
        )
        return record.prompt_sha256 == _document_prompt(
            attachment=_pdf_evidence(
                bounds=bounds,
                pdf_sha256=evidence.pdf_sha256,
                source_sha256=inputs.pdf_sha256,
                transport=evidence.transport,
            ).compatibility,
            inputs=request,
            message=message,
            parameters=parameters,
            settings=settings,
        )

    def _review(self, *, answer: SurveyAnswer, instructions: str | None) -> PromptPair:
        """Show the verifier the submitted proposal and its current checks."""

        return verify_survey(
            answer=answer,
            differences=self.hints(answer),
            failures=self.checks(answer),
            instructions=instructions,
            survey_message=self.prompts.user_message,
        )

    def ledger(self, model: LedgerModel, *, agent: str) -> LedgerModel:
        """Wrap the step's model for one agent's requests about these pages.

        Parameters
        ----------
        model
            The step's model.
        agent
            `SURVEYOR` or `VERIFIER`.

        Returns
        -------
        LedgerModel
            The wrapper, whose requests carry the range's PDF and name its pages as
            their target for a range request.
        """

        if self.pages is None:
            return model.for_agent(agent=agent)
        return model.for_range(agent=agent, pages=self.pages)

    def pdf(self, step: "SurveyStep") -> PdfInfo | PdfRange:
        """Return the PDF the request carries.

        Parameters
        ----------
        step
            The survey's step, for the whole PDF.

        Returns
        -------
        PdfInfo | PdfRange
            The original PDF or a range with its verified bytes.
        """

        return step.pdf if self.pages is None else self.pages


@dataclass(frozen=True)
class SurveyStep:
    """What every request of one survey needs: the settings, facts, model and PDF.

    Attributes
    ----------
    config
        The run's settings.
    facts
        The measured facts, whose summary and repeated lines the requests are sent and
        which the checks use.
    model
        The step's model; each agent's requests go through its own ledger wrapper of
        it.
    on_attached
        Called with how requests will carry the PDF, each time the PDF is attached,
        before any request with it is sent, so a failed survey can still say how it
        sent the PDF.
    pdf
        The PDF.
    worker
        The run's PDF worker, which cuts page ranges from the PDF.
    """

    config: Config
    facts: PdfFacts
    model: LedgerModel
    on_attached: Callable[[PdfTransport], None]
    pdf: PdfInfo
    worker: PdfWorker


async def ask_model(step: SurveyStep, *, request: SurveyRequest) -> ModelSurvey:
    """Attach the request's PDF and ask the model to survey it.

    The PDF's upload is reused or made, or the PDF goes inside each request when the
    upload fails. If the provider answers that it no longer has the uploaded file, the
    PDF is uploaded again once and the survey starts over.

    Parameters
    ----------
    step
        The survey's settings, facts, model and PDF; requests are recorded for the
        surveyor.
    request
        The whole PDF or a range of its pages, with the survey's messages and checks.

    Returns
    -------
    ModelSurvey
        The accepted answer, the attachment and the number of answers.

    Raises
    ------
    ProviderError
        If the provider rejects the upload for an invalid API key or as too large, or
        a request fails after the provider retries. ``context_window_exceeded`` is
        true when the request is longer than the model's context window.
    SurveyError
        If the model refuses, runs out of output tokens, or never gives an answer that
        matches the survey's answer format.
    """

    config = step.config
    retry_rule: RetryRule[SurveyCheckName] = RetryRule()
    agent = create_survey_agent(
        check_retries=config.advanced.survey.check_retries,
        checks=request.checks,
        instructions=request.prompts.system_message,
        model=request.ledger(step.model, agent=SURVEYOR),
        retry_rule=retry_rule,
    )
    pdf = request.pdf(step)
    attachment = await attach(pdf=pdf, step=step)
    result, attachment = await _run_with_upload(
        agent=agent,
        agent_name=SURVEYOR,
        attachment=attachment,
        pdf=pdf,
        prompts=request.prompts,
        step=step,
    )
    return ModelSurvey(
        answer=result.output,
        attachment=attachment,
        attempts=result.usage.requests,
        exhausted_strict=retry_rule._exhausted_strict(
            check_retries=config.advanced.survey.check_retries, result=result
        ),
        failures=retry_rule.kept,
    )


async def ask_verifier(
    step: SurveyStep,
    *,
    answer: SurveyAnswer,
    attachment: PdfAttachment,
    request: SurveyRequest,
) -> ModelVerdict:
    """Ask the verifier to review a survey answer, with the checks enforced.

    The requests carry the request's PDF as ``attachment`` does, so no new upload is
    made. If the provider answers that it no longer has the uploaded file, the PDF is
    uploaded again once and the review starts over.

    Parameters
    ----------
    step
        The survey's settings, facts, model and PDF; requests are recorded for the
        verifier.
    answer
        The survey answer to review.
    attachment
        How the requests carry the request's PDF, such as the survey's last request
        did.
    request
        The whole PDF or a range of its pages, with the survey's messages, whose user
        message the verifier's repeats, and the checks and hints.

    Returns
    -------
    ModelVerdict
        The verdict, the attachment, the number of verdicts and the checks its
        correction fails.

    Raises
    ------
    ProviderError
        If the provider rejects a new upload for an invalid API key or as too large,
        or a request fails after the provider retries. ``context_window_exceeded`` is
        true when the request is longer than the model's context window.
    SurveyError
        If the verifier refuses, runs out of output tokens, or never gives a verdict
        that matches the verdict format.
    """

    prompts = request._review(
        answer=answer, instructions=step.config.advanced.survey.instructions
    )
    retry_rule: RetryRule[SurveyCheckName] = RetryRule()
    agent = create_verifier_agent(
        check_retries=step.config.advanced.survey.check_retries,
        checks=request.checks,
        instructions=prompts.system_message,
        model=request.ledger(step.model, agent=VERIFIER)._reviewing(answer),
        retry_rule=retry_rule,
    )
    pdf = request.pdf(step)
    if attachment._expired():
        attachment = await attach(pdf=pdf, step=step)
    result, attachment = await _run_with_upload(
        agent=agent,
        agent_name=VERIFIER,
        attachment=attachment,
        pdf=pdf,
        prompts=prompts,
        step=step,
    )
    verdict = result.output
    return ModelVerdict(
        attachment=attachment,
        attempts=result.usage.requests,
        correction_failures=None if verdict.corrected is None else retry_rule.kept,
        verdict=verdict,
    )


async def attach(step: SurveyStep, *, pdf: PdfInfo | PdfRange) -> PdfAttachment:
    """Reuse the PDF's upload, upload it, or fall back to sending it in each request.

    Parameters
    ----------
    step
        The survey's settings and model; ``on_attached`` is told how the requests
        will carry the PDF.
    pdf
        The whole PDF or a range's own PDF.

    Returns
    -------
    PdfAttachment
        What to put in the requests.

    Raises
    ------
    ProviderError
        If the provider rejects the upload for an invalid API key or as too large.
    """

    config = step.config
    attachment = await attach_pdf(
        choice=config.survey_model,
        config=config,
        model=step.model,
        output_folder=config.output_folder,
        pdf=pdf,
        request_timeout_seconds=config.advanced.survey.request_timeout_seconds,
    )
    step.on_attached(attachment.transport)
    return attachment
