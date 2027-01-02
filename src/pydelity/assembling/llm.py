"""Asking the model about breaks, chains, the outline and plain versions.

A decision request carries the break's two pages, each a text part and its upright
image, then a text part with both judgments and the survey's hints. A chain request
carries, for each of the chain's pages, a text part about it and its upright image,
then a text part with what the verdicts say about the chain. When that request is
longer than the model's context window, the chain is joined in windows of pages that
share a page, in reading order, one request each, and a window whose request is still
too long is cut in two the same way. A window after the first carries, before the
text about the verdicts, the units of the earlier windows that it continues, and its
answer is checked with the earlier units. The outline request
carries the whole PDF, attached as the survey attaches it, then a text part with the
heading and contents-page units, the bookmarks and the survey's profile. When the
provider rejects it as longer than the model's context window, its text form goes
instead, one text part with every unit of the document too and no PDF. A
plain-version request carries one text part with a batch of texts. Translation sends
its plain-version requests through `ask_simplifier` and `verify_plain` too, with its
own model and settings in `StepModel`, so their errors are translation's. The domain
schema sends its requests through `ask_document` with its own model and
settings, so their errors are the domain schema's, and projection sends its requests
through `run_agent` with its own model and settings, so their errors are
projection's. A verifier request carries the
request of the answer it reviews, then a text part with that answer and the checks it
still fails. Every request ends with a cache point, so retries read all of it from the
provider's prompt cache. Anthropic requests also cache the instructions, which are the
same for every request of one kind in a run. Google and OpenAI cache such prefixes
themselves. Every request streams, since an answer may hold up to the step's
``max_output_tokens`` tokens.
"""

# Standard Library
from abc import ABC, abstractmethod
from collections.abc import Awaitable, Callable, Mapping, MutableMapping, Sequence
from dataclasses import dataclass, field, replace
from datetime import UTC, datetime
from functools import partial
from importlib.metadata import version
from typing import Any, ClassVar, Literal, Protocol

# Third Party Library
from loguru import logger
from pydantic import BaseModel
from pydantic_ai import Agent, AgentRunResult
from pydantic_ai.exceptions import (
    ContentFilterError,
    OutputTokenLimitExceeded,
    UnexpectedModelBehavior,
)
from pydantic_ai.messages import CachePoint, UserContent

# Package Library
from pydelity.assembling.agents import (
    OUTLINE_LABEL,
    chain_label,
    create_chain_agent,
    create_outline_agent,
    create_plain_agent,
    create_verifier_agent,
    plain_label,
    window_label,
)
from pydelity.assembling.chains import (
    ChainContext,
    OutlineContext,
    WindowContext,
)
from pydelity.assembling.prompts import (
    PROMPT_VERSION,
    ChainPrompts,
    DecisionPrompts,
    PlainBatch,
    SavedAnswerFile,
    arbiter_instructions,
    join_chain,
    join_window,
    joiner_instructions,
    outliner_instructions,
    plain_request,
    review_text,
    submitted_text,
    verifier_instructions,
)
from pydelity.assembling.schemas import (
    AnswerVerification,
    AssemblyCheckResult,
    AssemblyInputs,
    ChainAnswer,
    ChainAnswerFile,
    ChainInputs,
    ChainVerifierVerdict,
    DecisionAnswerFile,
    DecisionInputs,
    DecisionVerifierVerdict,
    OutlineAnswer,
    OutlineAnswerFile,
    OutlineInputs,
    OutlineVerifierVerdict,
    PdfAnswerVerification,
    PlainAnswer,
    PlainAnswerFile,
    PlainVerifierVerdict,
    ProjectionCheckResult,
    SchemaCheckResult,
    TextOnlyPlainVerifierVerdict,
    TranslationCheckResult,
)
from pydelity.assembling.validators import (
    check_results,
    run_checks,
    run_outline_checks,
    run_plain_checks,
    run_window_checks,
)
from pydelity.config.schemas import (
    AssemblyConfig,
    Config,
    ProjectionConfig,
    SchemaConfig,
    TranslationConfig,
)
from pydelity.costs.budget import (
    TYPICAL_OUTLINE_OUTPUT_TOKENS,
    AssemblyRequestSize,
)
from pydelity.costs.schemas import (
    ChainTarget,
    Growth,
    Job,
    JobTarget,
    PageTarget,
)
from pydelity.errors import (
    AssemblyError,
    ProjectionError,
    ProviderError,
    SchemaError,
    TranslationError,
    display_message,
    for_display,
)
from pydelity.extracting.extraction import page_file_name
from pydelity.extracting.rendering import UprightImage, page_visibility_sha256
from pydelity.extracting.schemas import PageFile
from pydelity.pipeline.current import Basis, OutputFolder
from pydelity.projecting.schemas import WindowAnswerFile
from pydelity.proposing.schemas import (
    MappingAnswerFile,
    MappingInputs,
    MappingVerifierVerdict,
    ProposalAnswerFile,
    ProposalInputs,
    ProposalVerifierVerdict,
)
from pydelity.providers.factory import run_model
from pydelity.providers.ledger_model import (
    LedgerModel,
    Picture,
    adapted_request,
    document_prompt,
    fallback_request,
    page_prompt,
)
from pydelity.providers.profiles import (
    AnswerFormat,
    ModelChoice,
    PdfTransport,
    parse_model,
)
from pydelity.providers.uploads import (
    attach_pdf,
    is_missing_file,
    replace_missing_upload,
    with_upload_error,
)
from pydelity.review import AssemblyCheckName, BreakCheckName, CheckFailure
from pydelity.schema_versions import ASSEMBLY_ANSWER_SCHEMA_VERSION
from pydelity.translating.prompts import translation_request
from pydelity.translating.schemas import (
    TranslationAnswerFile,
    TranslationVerifierVerdict,
)
from pydelity.utils.answers import issue_requests
from pydelity.utils.check_retries import RetryRule
from pydelity.utils.files import answer_file_name
from pydelity.utils.fingerprints import (
    CompletedRequest,
    PromptImage,
    RequestInputs,
    ReviewRecord,
)
from pydelity.utils.pdf import PdfInfo
from pydelity.utils.prompts import PromptPair
from pydelity.verifying.agents import create_break_agent
from pydelity.verifying.schemas import BreakCheckResult, BreakVerdict
from pydelity.verifying.validators import check_results as break_check_results
from pydelity.verifying.validators import run_checks as run_break_checks
from pydelity.verifying.verification import break_file_name

# An answer file that one request fills and one review completes.
type _AnswerFile = (
    DecisionAnswerFile
    | MappingAnswerFile
    | OutlineAnswerFile
    | PlainAnswerFile
    | ProposalAnswerFile
    | TranslationAnswerFile
    | WindowAnswerFile
)

# Records each check's result on an answer, in the order its step runs the checks.
type _Results = Callable[
    ...,
    Sequence[
        AssemblyCheckResult
        | BreakCheckResult
        | ProjectionCheckResult
        | SchemaCheckResult
        | TranslationCheckResult
    ],
]

# A verdict that can carry a correction of the whole answer.
type _Verdict = (
    ChainVerifierVerdict
    | DecisionVerifierVerdict
    | MappingVerifierVerdict
    | OutlineVerifierVerdict
    | PlainVerifierVerdict
    | ProposalVerifierVerdict
    | TranslationVerifierVerdict
)

# The error each step raises when it gets no usable answer, by `StepModel.step`.
ERROR_TYPES: dict[
    str, type[AssemblyError | ProjectionError | SchemaError | TranslationError]
] = {
    "assembly": AssemblyError,
    "projection": ProjectionError,
    "schema": SchemaError,
    "translation": TranslationError,
}

# The fewest pages a window of a chain's pages holds: a window shares its first page
# with the window before it, so it is never cut smaller.
WINDOW_PAGES = 2

# The names of assembly's agents that decide a break, join a chain, make the outline,
# write plain versions and review an answer, in the ledger and in errors.
ARBITER = "arbiter"
JOINER = "joiner"
OUTLINER = "outliner"
SIMPLIFIER = "simplifier"
VERIFIER = "verifier"


class _Creates[AnswerT, NameT: str](Protocol):
    """Make the agent of one request from the parts every request shares."""

    def __call__(
        self, *, check_retries: int, model: LedgerModel, retry_rule: RetryRule[NameT]
    ) -> Agent[None, AnswerT]:
        """Return an agent to be run once."""


class _CreatesForm[AnswerT, NameT: str](Protocol):
    """Make the agent of one form of a request about the whole document."""

    def __call__(
        self,
        *,
        check_retries: int,
        instructions: str,
        model: LedgerModel,
        retry_rule: RetryRule[NameT],
    ) -> Agent[None, AnswerT]:
        """Return an agent to be run once."""


def _accepted[AnswerT, NameT: str](
    result: AgentRunResult[AnswerT],
    *,
    as_text: bool = False,
    model: "StepModel",
    retry_rule: RetryRule[NameT],
) -> "Accepted[AnswerT, NameT]":
    """Keep a finished request's answer with the findings its retry rule kept."""

    return Accepted(
        answer=result.output,
        as_text=as_text,
        attempts=result.usage.requests,
        exhausted_strict=retry_rule.exhausted_strict(
            check_retries=model.settings.check_retries, result=result
        ),
        failures=retry_rule.kept,
    )


def _cannot_cut(error: ProviderError, *, step: str) -> ProviderError:
    """Say what to do when a window of two pages of a chain is still too long.

    Parameters
    ----------
    error
        The provider's rejection of the window's request.
    step
        The step whose model rejected it, such as ``assembly``.

    Returns
    -------
    ProviderError
        A copy of ``error`` whose message ends with what to do.
    """

    return for_display(
        ProviderError(
            f"{display_message(error)} Two pages are the smallest window of a chain's "
            f"pages. Set advanced.{step}.model to a model with a larger context "
            "window.",
            context_window_exceeded=True,
            model=error.model,
            provider=error.provider,
            provider_message=error.provider_message,
            status_code=error.status_code,
            temporary=error.temporary,
            upload_error=error.upload_error,
        )
    )


def _chain_content[ImageT](
    *, images: Sequence[ImageT], prompts: ChainPrompts, review: str | None
) -> list[str | ImageT | CachePoint]:
    """Interleave the ordered views with their text for both dispatch and replay."""

    content: list[str | ImageT | CachePoint] = []
    for text, image in zip(prompts.page_texts, images, strict=True):
        content.extend((text, image))
    if prompts.continued_text is not None:
        content.append(prompts.continued_text)
    content.append(prompts.links_text)
    if review is not None:
        content.append(review)
    content.append(CachePoint())
    return content


def _chain_review_instructions(instructions: str | None) -> str:
    """Use the same review instructions for saved and new joins."""

    return verifier_instructions(
        joiner_instructions(None), instructions=instructions, subject="assembly"
    )


def _decision_review_instructions(instructions: str | None) -> str:
    """Give the reviewer the arbitration rules and user instructions once."""

    return verifier_instructions(
        arbiter_instructions(None), instructions=instructions, subject="assembly"
    )


@dataclass(frozen=True, kw_only=True)
class Accepted[AnswerT, NameT: str]:
    """An agent's accepted answer to one request.

    Attributes
    ----------
    answer
        The accepted answer.
    as_text
        Whether the request carried the document's text in place of the PDF.
    attempts
        How many answers the model gave: 1 plus the retries used.
    exhausted_strict
        One digest for each strict failure kept on the last allowed attempt.
    failures
        Each check's failures on the accepted answer, in the order the checks run,
        each with its ``left_because``.
    """

    answer: AnswerT
    as_text: bool = False
    attempts: int
    exhausted_strict: list[str]
    failures: dict[NameT, list[CheckFailure]]

    def file[FileT: BaseModel](  # noqa: PLR0913 - what the file adds to the answer
        self,
        model_type: type[FileT],
        *,
        fingerprint: str,
        inputs: BaseModel,
        kind: str,
        results: "_Results",
        schema_version: str,
        **others: object,
    ) -> FileT:
        """Build the answer's file, with no review yet.

        Parameters
        ----------
        model_type
            The file's model.
        fingerprint
            The request's fingerprint.
        inputs
            What the answer depends on.
        kind
            What the answer is about, the start of the file's name.
        results
            Records each check's result on the answer.
        schema_version
            The version of the file's schema.
        others
            The file's other fields.

        Returns
        -------
        FileT
            The contents of the file.
        """

        return model_type.model_validate(
            {
                "answer": self.answer,
                "answered_at": datetime.now(UTC),
                "attempts": self.attempts,
                "checks": results(self.failures, attempts=self.attempts),
                "fingerprint": fingerprint,
                "inputs": inputs,
                "kind": kind,
                "pydelity_version": version("pydelity"),
                "schema_version": schema_version,
                "verification": None,
                **others,
            }
        )


@dataclass(frozen=True, kw_only=True)
class AnswerReview[NameT: str, VerdictT: _Verdict]:
    """One review of an accepted answer, whose correction gets the answer's checks.

    Attributes
    ----------
    about
        What the answer is about, for the log and errors.
    answer
        The accepted answer.
    checks
        Each check's failures on a correction. The request's retry rule decides
        whether the correction goes back.
    model
        The step's model and settings.
    results
        Records each check's result on the correction.
    shown
        What the verifier is shown, such as ``the pages``.
    target
        What the requests are recorded for, or ``None`` for the whole document.
    verdict_type
        The verdict's model in the request's answer format.
    verification_type
        The review's model for the kind of answer reviewed.
    """

    about: str
    answer: BaseModel
    checks: Callable[..., dict[NameT, list[CheckFailure]]]
    model: "StepModel"
    results: "_Results"
    shown: str
    target: JobTarget | None = None
    verdict_type: type[VerdictT]
    verification_type: type[AnswerVerification[VerdictT]]
    _retry_rule: RetryRule[NameT] = field(default_factory=RetryRule)

    def _agent(self, instructions: str) -> Agent[None, VerdictT]:
        """Make the verifier's agent for one form of the request."""

        return create_verifier_agent(
            check_retries=self.model.settings.check_retries,
            correction_failures=self._correction_failures,
            instructions=instructions,
            label=self._where,
            model=self.model.model.for_agent(
                agent=VERIFIER, target=self.target
            ).reviewing(self.answer),
            retry_rule=self._retry_rule,
            shown=self.shown,
            verdict_type=self.verdict_type,
        )

    def _correction_failures(
        self, verdict: VerdictT
    ) -> dict[NameT, list[CheckFailure]]:
        """Run the checks on the verdict's correction, if it has one."""

        corrected = verdict.corrected
        return {} if corrected is None else self.checks(corrected)

    def _record(
        self, result: AgentRunResult[VerdictT], **form: str | None
    ) -> AnswerVerification[VerdictT]:
        """Use the correction if it passes every check, else list its failures.

        ``form`` adds what a review about the whole document also records.
        """

        verdict, attempts = result.output, result.usage.requests
        given = verdict.corrected is not None
        checks = self.results(self._retry_rule.kept if given else {}, attempts=attempts)
        failed = [check for check in checks if not check.passed]
        return self.verification_type(
            attempts=attempts,
            correction_applied=given and not failed,
            correction_failures=failed,
            verdict=verdict,
            **form,
        )

    @property
    def _where(self) -> str:
        """Name the request and its agent for the log and errors."""

        return f"{self.about}, {VERIFIER}"

    async def run(
        self, content: list[UserContent], *, instructions: str
    ) -> AnswerVerification[VerdictT]:
        """Ask for the review and record whether its correction is used."""

        result = await run_agent(
            self._agent(instructions),
            content=content,
            model=self.model,
            where=self._where,
        )
        return self._record(result)


@dataclass(frozen=True)
class ChainRequest:
    """One request about a chain, or about one window of its pages.

    Attributes
    ----------
    about
        What the request is about, for the log and errors, such as ``Chain
        u-p0003-007 across pages 4 to 6``.
    checks
        Each check's failures on an answer, from `run_checks` for a whole chain or
        `run_window_checks` for a window.
    prompts
        The request's prompts.
    recover_obscured
        Whether the chain's pages were read with their covered content.
    target
        The chain, or the window of its pages.
    """

    about: str
    checks: Callable[[ChainAnswer], dict[AssemblyCheckName, list[CheckFailure]]]
    prompts: ChainPrompts
    recover_obscured: bool
    target: ChainTarget


@dataclass(frozen=True)
class DecisionRequest:
    """Keep a break's pages and prompts for planning, dispatch and inspection."""

    earlier: PageFile
    images: tuple[PromptImage, PromptImage]
    inputs: DecisionInputs
    later: PageFile
    prompts: DecisionPrompts

    def _content[ImageT](
        self, images: tuple[ImageT, ImageT], *, review: str | None
    ) -> list[str | ImageT | CachePoint]:
        """Keep both judgments and ordered views identical on dispatch and replay."""

        return [
            self.prompts.earlier_text,
            images[0],
            self.prompts.later_text,
            images[1],
            self.prompts.judgments_text,
            *([review] if review is not None else []),
            CachePoint(),
        ]

    def _pictures(
        self, images: Sequence[UprightImage], *, choice: ModelChoice
    ) -> tuple[Picture, Picture]:
        """Require the correct upright page in each position."""

        earlier, later = (
            Picture(choice=choice, image=image, target=(page.page_index, page.rotation))
            for image, page in zip(images, (self.earlier, self.later), strict=True)
        )
        return earlier, later

    @property
    def about(self) -> str:
        """Name the break, such as ``Break after page 3 (pages 3 and 4)``."""

        number = self.earlier.page_index + 1
        return f"Break after page {number} (pages {number} and {number + 1})"

    def checks(self, answer: BreakVerdict) -> dict[BreakCheckName, list[CheckFailure]]:
        """Check a decision against the break's two pages."""

        return run_break_checks(earlier=self.earlier, later=self.later, verdict=answer)

    def prompt(self, review: str | None) -> str:
        """Use the same ordered message parts as the live request."""

        inputs = self.inputs
        choice = parse_model(inputs.model)
        settings = inputs.settings
        identity = RequestInputs(
            agent=ARBITER if review is None else VERIFIER,
            bounds=None,
            check_retries=settings.check_retries,
            model=inputs.model,
            page_index=inputs.earlier.page_index,
            pdf_sha256=inputs.pdf_sha256,
            recover_obscured=self.earlier.inputs.recover_obscured,
            step="assembly",
            target=None,
        )
        return page_prompt(
            answer=AnswerFormat(
                check_retries=settings.check_retries,
                instructions=self.prompts.system_message
                if review is None
                else _decision_review_instructions(inputs.instructions),
                output_type=BreakVerdict if review is None else DecisionVerifierVerdict,
                strict=None,
            ),
            choice=choice,
            content=self._content(self.images, review=review),
            inputs=identity,
            settings=choice.settings(
                effort=settings.effort,
                max_output_tokens=settings.max_output_tokens,
                step=identity.step,
            ),
            streamed=True,
        )

    @property
    def target(self) -> PageTarget:
        """The page before the break, which the break's requests are recorded for."""

        return PageTarget(self.earlier.page_index)


@dataclass(frozen=True)
class DocumentRequest(ABC):
    """A request about the whole document, sent with the PDF or with its text instead.

    Planning, sending, review and inspection read the same request, so a saved answer
    is matched with what would be sent today.

    Attributes
    ----------
    about
        What the request is about, for the log and errors.
    agent
        The agent that answers it.
    answer_type
        The answer's model.
    file_type
        The answer file's model.
    kind
        The answer's kind, the start of its file's name.
    noun
        What the answer is called in errors.
    recover_obscured
        Whether the document was read with its covered content.
    schema_version
        The version of the answer file's schema.
    step
        The step that sends it.
    typical
        The expected output tokens of its answer, and of a review.
    verdict_type
        The model of the verifier's verdict.
    verification_type
        The model of a review.
    """

    about: ClassVar[str]
    agent: ClassVar[str]
    answer_type: ClassVar[type[BaseModel]]
    file_type: ClassVar[type[Any]]
    kind: ClassVar[str]
    noun: ClassVar[str]
    recover_obscured: bool
    schema_version: ClassVar[str]
    step: ClassVar[str]
    typical: ClassVar[int]
    verdict_type: ClassVar[type[_Verdict]]
    verification_type: ClassVar[type[PdfAnswerVerification[Any]]]

    @abstractmethod
    def checks(
        self,
        answer: Any,  # noqa: ANN401 - each request has its own answer's model
        *,
        correction: bool = False,
    ) -> dict[Any, list[CheckFailure]]:
        """Run every check on an answer, or on the verifier's correction of one."""

    @abstractmethod
    def messages(self, *, as_text: bool, review: str | None) -> tuple[str, list[str]]:
        """Pair an agent's instructions with the text parts it reads.

        The verifier reads the submitted answer in ``review`` after the text that the
        answer's own agent read.
        """

    @property
    @abstractmethod
    def page_count(self) -> int:
        """How many pages the PDF has."""

    @property
    @abstractmethod
    def pdf_sha256(self) -> str:
        """The PDF's digest, which both forms of the request belong to."""

    def prompt(self, *, as_text: bool, review: str | None) -> str:
        """Hash the request that would be sent today, without attaching the PDF."""

        inputs = self.request_inputs(as_text=as_text)
        choice = parse_model(inputs.model)
        settings = inputs.settings
        identity = RequestInputs(
            agent=self.agent if review is None else VERIFIER,
            bounds=None,
            check_retries=settings.check_retries,
            model=inputs.model,
            page_index=None,
            pdf_sha256=self.pdf_sha256,
            recover_obscured=self.recover_obscured,
            step=self.step,
            target=None,
        )
        instructions, texts = self.messages(as_text=as_text, review=review)
        effective, message, parameters = adapted_request(
            answer=AnswerFormat(
                check_retries=settings.check_retries,
                instructions=instructions,
                output_type=self.answer_type if review is None else self.verdict_type,
                strict=None,
            ),
            choice=choice,
            content=[*texts, CachePoint()],
            settings=choice.settings(
                effort=settings.effort,
                max_output_tokens=settings.max_output_tokens,
                step=self.step,
            ),
        )
        return document_prompt(
            attachment=inputs.pdf_sha256,
            inputs=identity,
            message=message,
            parameters=parameters,
            settings=effective,
        )

    @abstractmethod
    def request_inputs(
        self, *, as_text: bool
    ) -> MappingInputs | OutlineInputs | ProposalInputs:
        """Describe what the answer depends on for one form of the request."""

    @abstractmethod
    def results(
        self, failures: Mapping[Any, list[CheckFailure]], *, attempts: int
    ) -> Sequence[AssemblyCheckResult | SchemaCheckResult]:
        """Record each check's result as the step's answer files hold it."""

    async def review(
        self,
        file: "SavedAnswerFile",
        *,
        config: Config,
        model: "StepModel",
        on_attached: Callable[[PdfTransport], None],
        pdf: PdfInfo,
    ) -> AnswerVerification[Any]:
        """Ask the verifier to review an answer, with its correction's checks.

        The review's text form goes instead when the review with the PDF is too long
        for the model's context window, whichever form the answer came from.

        Parameters
        ----------
        file
            The answer, with its current checks.
        config
            The run's settings, for the upload and the output folder.
        model
            The step's model and settings. Requests are recorded for the verifier,
            with no page and no target.
        on_attached
            Called with how the request carries the PDF, each time the PDF is
            attached, before the request is sent.
        pdf
            The PDF.

        Returns
        -------
        AnswerVerification
            The review, with whether its correction is used and the PDF its request
            carried.

        Raises
        ------
        AssemblyError
            If the verifier refuses, runs out of output tokens, or never gives a
            verdict that matches the verdict format, or the text form is too long
            for the model's context window too. Each step raises its own error.
        ProviderError
            If the provider rejects the upload for an invalid API key or as too
            large, or a request fails after the provider retries.
        """

        review = AnswerReview(
            about=self.about,
            answer=file.answer,
            checks=partial(self.checks, correction=True),
            model=model,
            results=self.results,
            shown="the document",
            verdict_type=self.verdict_type,
            verification_type=self.verification_type,
        )
        shown = submitted_text(file)

        def form(as_text: bool) -> tuple[Agent[None, Any], list[str]]:
            """Make the verifier's agent and text parts for one form of the review."""

            instructions, texts = self.messages(as_text=as_text, review=shown)
            return review._agent(instructions), texts

        sent = await run_with_pdf_or_text(
            form,
            config=config,
            model=model,
            on_attached=on_attached,
            pdf=pdf,
            typical=self.typical,
            where=review._where,
        )
        return review._record(
            sent.result, pdf_sha256=None if sent.as_text else pdf.sha256
        )


@dataclass(frozen=True)
class OutlineRequest(DocumentRequest):
    """The outline's request, with both of its forms already written.

    Attributes
    ----------
    assembly
        What assembly depends on.
    context
        What the request shows and its answer is checked against.
    pdf
        The prompts sent with the PDF.
    recover_obscured
        Whether the document was read with its covered content.
    text
        The prompts sent without it, with every unit of the document.
    """

    about = OUTLINE_LABEL
    agent = OUTLINER
    answer_type = OutlineAnswer
    file_type = OutlineAnswerFile
    kind = "outline"
    noun = "outline"
    schema_version = ASSEMBLY_ANSWER_SCHEMA_VERSION
    step = "assembly"
    typical = TYPICAL_OUTLINE_OUTPUT_TOKENS
    verdict_type = OutlineVerifierVerdict
    verification_type = PdfAnswerVerification[OutlineVerifierVerdict]

    assembly: AssemblyInputs
    context: OutlineContext
    pdf: PromptPair
    recover_obscured: bool
    text: PromptPair

    def checks(
        self, answer: OutlineAnswer, *, correction: bool = False
    ) -> dict[AssemblyCheckName, list[CheckFailure]]:
        """Check an outline against the same headings and references."""

        return run_outline_checks(answer, self.context)

    def messages(self, *, as_text: bool, review: str | None) -> tuple[str, list[str]]:
        """Give the verifier the rules of the form that it reads."""

        pair = self.text if as_text else self.pdf
        if review is None:
            return pair.system_message, [pair.user_message]
        instructions = verifier_instructions(
            outliner_instructions(None, as_text=as_text),
            instructions=self.assembly.instructions,
            subject="assembly",
        )
        return instructions, [pair.user_message, review]

    @property
    def page_count(self) -> int:
        """How many pages the PDF has."""

        return len(self.context.pages)

    @property
    def pdf_sha256(self) -> str:
        """The PDF's digest."""

        return self.assembly.pdf_sha256

    def request_inputs(self, *, as_text: bool) -> OutlineInputs:
        """Describe the form actually sent to the outliner."""

        return OutlineInputs(
            instructions=self.assembly.instructions,
            model=self.assembly.model,
            pdf_sha256=None if as_text else self.assembly.pdf_sha256,
            prompt_version=PROMPT_VERSION,
            settings=self.assembly.settings,
            text=(self.text if as_text else self.pdf).user_message,
        )

    def results(
        self, failures: Mapping[AssemblyCheckName, list[CheckFailure]], *, attempts: int
    ) -> list[AssemblyCheckResult]:
        """Record each check's result on the outline."""

        return check_results(failures, attempts=attempts)


@dataclass(frozen=True)
class PdfOrText[OutputT]:
    """An agent's run, with the PDF or with the document's text in its place.

    Attributes
    ----------
    as_text
        Whether the request carried the document's text in place of the PDF,
        because the request with the PDF was too long for the model's context
        window.
    result
        The run's result, whose output is the accepted answer.
    """

    as_text: bool
    result: AgentRunResult[OutputT]


@dataclass(frozen=True)
class StepModel:
    """A step's model and settings, shared by every request of a run.

    Assembly's requests use assembly's. Translation's plain-version requests use
    translation's, so their settings, instructions and errors are translation's. The
    domain schema's requests use the domain schema's, and projection's use
    projection's.

    Attributes
    ----------
    choice
        The model setting, split into its provider and model ID.
    model
        The model from `pydelity.providers.factory.build_model`. Each request gets
        its own ledger wrapper of it.
    settings
        The step's settings.
    """

    choice: ModelChoice
    model: LedgerModel
    settings: AssemblyConfig | ProjectionConfig | SchemaConfig | TranslationConfig

    @property
    def concurrent_requests(self) -> int:
        """How many of the step's requests may run at once, from its settings.

        The domain schema has no such setting and sends one request at a time.
        """

        if isinstance(self.settings, SchemaConfig):
            return 1
        return self.settings.concurrent_requests

    @property
    def step(self) -> Literal["assembly", "projection", "schema", "translation"]:
        """The step the requests belong to, from its settings."""

        if isinstance(self.settings, TranslationConfig):
            return "translation"
        if isinstance(self.settings, SchemaConfig):
            return "schema"
        if isinstance(self.settings, ProjectionConfig):
            return "projection"
        return "assembly"


def answer_basis(file: _AnswerFile | ChainAnswerFile) -> Basis:
    """Describe what a saved answer depends on besides its own request.

    Parameters
    ----------
    file
        The answer file.

    Returns
    -------
    Basis
        The request's fingerprint, and the pages and page break whose images the
        request carried.
    """

    links = {}
    if isinstance(file, ChainAnswerFile):
        links = {
            page_file_name(page.page_index): page.page_file_sha256
            for page in file.inputs.pages
        }
    elif isinstance(file, DecisionAnswerFile):
        inputs = file.inputs
        links = {
            break_file_name(inputs.earlier.page_index): inputs.break_file_sha256
        } | {
            page_file_name(page.page_index): page.page_file_sha256
            for page in (inputs.earlier, inputs.later)
        }
    return Basis(key=file.fingerprint, links=links)


def answer_name(file: _AnswerFile | ChainAnswerFile, *, step: str) -> str:
    """Name an answer's file in the output folder.

    Parameters
    ----------
    file
        The answer file.
    step
        The step, which names the answers' folder.

    Returns
    -------
    str
        The name, such as ``assembly/chain-3f2a9c41d07b8e65.json``.
    """

    name = answer_file_name(fingerprint=file.fingerprint, kind=file.kind)
    return f"{step}/{name}"


async def ask[AnswerT, NameT: str](  # noqa: PLR0913 - the request and its agent
    create: _Creates[AnswerT, NameT],
    *,
    agent: str,
    content: list[UserContent],
    model: StepModel,
    target: JobTarget,
    where: str,
) -> Accepted[AnswerT, NameT]:
    """Ask an agent once, with the checks enforced by the request's own retry rule.

    Parameters
    ----------
    create
        Makes the agent.
    agent
        The agent's name, which its requests are recorded for.
    content
        The request's content.
    model
        The step's model and settings.
    target
        What the requests are recorded for.
    where
        What the request is about and the agent, for the error message.

    Returns
    -------
    Accepted[AnswerT, NameT]
        The accepted answer, the number of answers and the checks it still fails.

    Raises
    ------
    AssemblyError
        If the model refuses, runs out of output tokens, or never gives an answer
        that matches the answer format. Each step raises its own error.
    ProviderError
        If a request fails after the provider retries.
    """

    retry_rule: RetryRule[NameT] = RetryRule()
    created = create(
        check_retries=model.settings.check_retries,
        model=model.model.for_agent(agent=agent, target=target),
        retry_rule=retry_rule,
    )
    result = await run_agent(created, content=content, model=model, where=where)
    return _accepted(result, model=model, retry_rule=retry_rule)


async def ask_arbiter(
    request: DecisionRequest, *, images: Sequence[UprightImage], model: StepModel
) -> Accepted[BreakVerdict, BreakCheckName]:
    """Ask the model to decide a break whose two judgments differ, with the checks.

    The decision is checked with page-break verification's checks, and the request's
    retry rule decides whether it goes back.

    Parameters
    ----------
    request
        The break's two pages and the prompts, with both judgments.
    images
        The upright images of the page before the break and the page after it.
    model
        The step's model and settings. Requests are recorded for the page before the
        break and the arbiter.

    Returns
    -------
    Accepted[BreakVerdict, BreakCheckName]
        The accepted decision, the number of answers and the checks it still fails.

    Raises
    ------
    AssemblyError
        If the model refuses, runs out of output tokens, or never gives a decision
        that matches the verdict format.
    ProviderError
        If a request fails after the provider retries.
    """

    return await ask(
        partial(
            create_break_agent,
            agent=ARBITER,
            earlier=request.earlier,
            instructions=request.prompts.system_message,
            later=request.later,
        ),
        agent=ARBITER,
        content=[
            *request._content(
                request._pictures(images, choice=model.choice), review=None
            )
        ],
        model=model,
        target=request.target,
        where=f"{request.about}, {ARBITER}",
    )


async def ask_chain(
    request: ChainRequest, *, images: Sequence[UprightImage], model: "StepModel"
) -> "Accepted[ChainAnswer, AssemblyCheckName]":
    """Ask the joiner about a chain or a window of its pages, with the checks enforced.

    Parameters
    ----------
    request
        The request.
    images
        The ordered views of the requested pages.
    model
        The step's model and settings. Requests are recorded for the joiner and the
        request's target.

    Returns
    -------
    Accepted[ChainAnswer, AssemblyCheckName]
        The accepted answer, the number of answers and the checks it still fails.

    Raises
    ------
    AssemblyError
        If the model refuses, runs out of output tokens, or never gives an answer
        that matches the answer format.
    ProviderError
        If a request fails after the provider retries.
    """

    label = f"{request.about}, {JOINER}"
    return await ask(
        partial(
            create_chain_agent,
            checks=request.checks,
            instructions=request.prompts.system_message,
            label=label,
        ),
        agent=JOINER,
        content=[
            *_chain_content(
                images=[Picture(choice=model.choice, image=image) for image in images],
                prompts=request.prompts,
                review=None,
            )
        ],
        model=model,
        target=request.target,
        where=label,
    )


async def ask_document[AnswerT: BaseModel, NameT: str](  # noqa: PLR0913 - the request, its agent and the PDF
    request: "DocumentRequest",
    *,
    config: Config,
    create: _CreatesForm[AnswerT, NameT],
    model: StepModel,
    on_attached: Callable[[PdfTransport], None],
    pdf: PdfInfo,
) -> Accepted[AnswerT, NameT]:
    """Attach the PDF and ask an agent about the whole document, with the checks.

    The PDF's upload on the step's provider is reused or made, or the PDF goes inside
    the request when the upload fails. If the provider answers that it no longer has
    the uploaded file, the PDF is uploaded again once and the request starts over.
    When the request with the PDF is too long for the model's context window, its
    text form goes instead, with no PDF.

    Parameters
    ----------
    request
        The request.
    config
        The run's settings, for the upload and the output folder.
    create
        Makes the agent for one form of the request.
    model
        The step's model and settings. Requests are recorded for the request's agent,
        with no page and no target.
    on_attached
        Called with how the request carries the PDF, each time the PDF is attached,
        before the request is sent.
    pdf
        The PDF.

    Returns
    -------
    Accepted[AnswerT, NameT]
        The accepted answer, whether it came from the text form, the number of
        answers and the checks it still fails.

    Raises
    ------
    AssemblyError
        If the model refuses, runs out of output tokens, or never gives an answer
        that matches the answer format, or the text form is too long for the
        model's context window too. Each step raises its own error.
    ProviderError
        If the provider rejects the upload for an invalid API key or as too large,
        or a request fails after the provider retries.
    """

    retry_rule: RetryRule[NameT] = RetryRule()

    def form(as_text: bool) -> tuple[Agent[None, AnswerT], list[str]]:
        """Make the agent and text parts for one form of the request."""

        if as_text:
            # The answer to this form has a name of its own.
            key = request.prompt(as_text=True, review=None)
            name = answer_file_name(fingerprint=key, kind=request.kind)
            model.model.folder.plan_write(f"{request.step}/{name}")
        instructions, texts = request.messages(as_text=as_text, review=None)
        created = create(
            check_retries=model.settings.check_retries,
            instructions=instructions,
            model=model.model.for_agent(agent=request.agent),
            retry_rule=retry_rule,
        )
        return created, texts

    sent = await run_with_pdf_or_text(
        form,
        config=config,
        model=model,
        on_attached=on_attached,
        pdf=pdf,
        typical=request.typical,
        where=f"{request.about}, {request.agent}",
    )
    return _accepted(
        sent.result, as_text=sent.as_text, model=model, retry_rule=retry_rule
    )


async def ask_outliner(
    request: "OutlineRequest",
    *,
    config: Config,
    model: StepModel,
    on_attached: Callable[[PdfTransport], None],
    pdf: PdfInfo,
) -> Accepted[OutlineAnswer, AssemblyCheckName]:
    """Ask the model for the outline, as `ask_document` asks about a document."""

    return await ask_document(
        request,
        config=config,
        create=partial(create_outline_agent, context=request.context),
        model=model,
        on_attached=on_attached,
        pdf=pdf,
    )


async def ask_simplifier(
    batch: PlainBatch, *, model: StepModel
) -> Accepted[PlainAnswer, AssemblyCheckName]:
    """Ask the model for a batch's plain versions, with the check enforced.

    Parameters
    ----------
    batch
        The texts to send.
    model
        The step's model and settings. Requests are recorded for the simplifier with
        no page and the target ``batch <n>``.

    Returns
    -------
    Accepted[PlainAnswer, AssemblyCheckName]
        The accepted answer, the number of answers and the check's failures on it.

    Raises
    ------
    AssemblyError
        If the model refuses, runs out of output tokens, or never gives an answer
        that matches the answer format, for assembly's model.
    ProviderError
        If a request fails after the provider retries.
    TranslationError
        Instead of `AssemblyError`, for translation's model.
    """

    instructions, content = batch_messages(
        batch=batch,
        instructions=model.settings.instructions,
        review=None,
        step=model.step,
        translate_to=None,
    )
    return await ask(
        partial(create_plain_agent, batch=batch, instructions=instructions),
        agent=SIMPLIFIER,
        content=content,
        model=model,
        target=batch.target,
        where=f"{plain_label(batch)}, {SIMPLIFIER}",
    )


def batch_messages(
    batch: PlainBatch,
    *,
    instructions: str | None,
    review: str | None,
    step: str,
    translate_to: str | None,
) -> tuple[str, list[UserContent]]:
    """Render the original numbered request and any proposal shown for review."""

    given = instructions if review is None else None
    prompts = (
        plain_request(batch=batch, instructions=given, subject=step)
        if translate_to is None
        else translation_request(
            batch=batch, instructions=given, translate_to=translate_to
        )
    )
    if review is None:
        return prompts.system_message, [prompts.user_message, CachePoint()]
    return verifier_instructions(
        instructions=instructions, rules=prompts.system_message, subject=step
    ), [prompts.user_message, review, CachePoint()]


def chain_prompt(
    request: ChainRequest,
    *,
    images: Sequence[PromptImage],
    inputs: ChainInputs,
    review: str | None,
) -> str:
    """Hash the request that the joiner or its verifier would get today.

    Parameters
    ----------
    request
        The chain, or one window of it, with its prompts.
    images
        The pages' images, in page order, as the saved record describes them.
    inputs
        What the chain's answer depends on.
    review
        The answer that the verifier reads, or ``None`` for the joiner's request.

    Returns
    -------
    str
        The hash that a saved record of the same request holds.
    """

    choice = parse_model(inputs.model)
    settings = inputs.settings
    identity = RequestInputs(
        agent=JOINER if review is None else VERIFIER,
        bounds=None,
        check_retries=settings.check_retries,
        model=inputs.model,
        page_index=request.target.page_index,
        pdf_sha256=inputs.pdf_sha256,
        recover_obscured=request.recover_obscured,
        step="assembly",
        target=request.target.name,
    )
    return page_prompt(
        answer=AnswerFormat(
            check_retries=settings.check_retries,
            instructions=request.prompts.system_message
            if review is None
            else _chain_review_instructions(inputs.instructions),
            output_type=ChainAnswer if review is None else ChainVerifierVerdict,
            strict=None,
        ),
        choice=choice,
        content=_chain_content(images=images, prompts=request.prompts, review=review),
        inputs=identity,
        settings=choice.settings(
            effort=settings.effort,
            max_output_tokens=settings.max_output_tokens,
            step=identity.step,
        ),
        streamed=True,
    )


def chain_size(
    prompts: ChainPrompts, *, answer_format: int, job: Job, review: int | None
) -> AssemblyRequestSize:
    """Measure one join request, including units carried from an earlier window.

    Parameters
    ----------
    prompts
        The request's prompts.
    answer_format
        Characters in the answer format sent with the request.
    job
        The request that the size is for.
    review
        Characters in the saved answer that the verifier reads, or ``None`` when the
        answer is not saved.

    Returns
    -------
    AssemblyRequestSize
        The request's size, for assembly's estimate.
    """

    return AssemblyRequestSize(
        answered=review is not None,
        chars=len(prompts.system_message)
        + sum(map(len, prompts.page_texts))
        + len(prompts.continued_text or "")
        + len(prompts.links_text)
        + answer_format,
        images=len(prompts.page_texts),
        job=job,
        pdf_pages=0,
        review_chars=review,
    )


def chain_window_request(
    window: WindowContext, *, instructions: str | None
) -> ChainRequest:
    """Make the request about one window of a chain's pages.

    Parameters
    ----------
    window
        The window.
    instructions
        The user's assembly instructions, or ``None``.

    Returns
    -------
    ChainRequest
        The request, checked with `run_window_checks`, and recorded for the window's
        first page and a target that names the chain and the window's pages.
    """

    return ChainRequest(
        about=window_label(window),
        checks=partial(run_window_checks, window=window),
        prompts=join_window(window, instructions=instructions),
        recover_obscured=window.context.pages[0].inputs.recover_obscured,
        target=ChainTarget(
            first=window.first_page_index,
            last=window.last_page_index,
            unit=window.context.chain.unit_id,
        ),
    )


def cut_in_two(
    error: ProviderError, *, about: str, model: "StepModel", pages: int
) -> None:
    """Raise a chain request's error unless it was too long and can be cut in two.

    Parameters
    ----------
    error
        The request's error.
    about
        What the request is about, for the log.
    model
        The step's model and settings.
    pages
        How many pages the request carried.

    Raises
    ------
    ProviderError
        ``error``, unless the request was longer than the model's context window,
        and then for a request about two pages, `_cannot_cut`'s.
    """

    if not error.context_window_exceeded:
        raise error
    if pages <= WINDOW_PAGES:
        raise _cannot_cut(error, step=model.step) from error
    logger.info(
        "{about}, {agent}: the request is too long for the {step} model, {setting}, "
        "so its pages are cut into two windows that share a page",
        about=about,
        agent=JOINER,
        setting=model.choice.setting,
        step=model.step,
    )


async def review_chain(
    request: ChainRequest,
    *,
    answer: ChainAnswer,
    images: Sequence[UprightImage],
    model: "StepModel",
) -> AnswerVerification[ChainVerifierVerdict]:
    """Ask the verifier to review an answer about a chain or a window of its pages.

    The verifier's correction is checked with the request's checks, and the
    request's retry rule decides whether it goes back.

    Parameters
    ----------
    request
        The request the answer was given for.
    answer
        The joiner's accepted answer.
    images
        The ordered views of the requested pages.
    model
        The step's model and settings. Requests are recorded for the request's first
        page, the verifier and the request's target.

    Returns
    -------
    AnswerVerification[ChainVerifierVerdict]
        The review, with whether its correction is used.

    Raises
    ------
    AssemblyError
        If the verifier refuses, runs out of output tokens, or never gives a verdict
        that matches the verdict format.
    ProviderError
        If a request fails after the provider retries.
    """

    return await AnswerReview(
        about=request.about,
        answer=answer,
        checks=request.checks,
        model=model,
        results=check_results,
        shown="the pages",
        target=request.target,
        verdict_type=ChainVerifierVerdict,
        verification_type=AnswerVerification[ChainVerifierVerdict],
    ).run(
        [
            *_chain_content(
                images=[Picture(choice=model.choice, image=image) for image in images],
                prompts=request.prompts,
                review=review_text(answer, failures=request.checks(answer)),
            )
        ],
        instructions=_chain_review_instructions(model.settings.instructions),
    )


async def run_agent[OutputT](
    agent: Agent[None, OutputT],
    *,
    content: list[UserContent],
    model: StepModel,
    upload_error: str | None = None,
    where: str,
) -> AgentRunResult[OutputT]:
    """Run an agent once, turning a failed answer into the step's error.

    Every request streams, since its answer may be long.

    Parameters
    ----------
    agent
        The arbiter's, the joiner's, the outliner's, the simplifier's, one of the
        domain schema's, the projector's, or the verifier's agent.
    content
        The request's content.
    model
        The step's model and settings.
    upload_error
        Why the PDF's upload failed, when the request carries the PDF inside it.
    where
        What the request is about and the agent, for the error message, such as
        ``Chain u-p0003-007 across pages 4 to 6, joiner``.

    Returns
    -------
    AgentRunResult[OutputT]
        The run's result, whose output is the accepted answer.

    Raises
    ------
    AssemblyError
        If the model refuses, runs out of output tokens, or never gives an answer
        that matches the answer format, for assembly's model. The message starts
        with ``where``.
    ProjectionError
        Instead of `AssemblyError`, for projection's model.
    ProviderError
        If a request fails after the provider retries. With ``upload_error`` set,
        the error also gives the upload error.
    SchemaError
        Instead of `AssemblyError`, for the domain schema's model.
    TranslationError
        Instead of `AssemblyError`, for translation's model.
    """

    error_type = ERROR_TYPES[model.step]
    try:
        return await run_model(agent=agent, content=content, streamed=True)
    except ProviderError as error:
        if upload_error is None:
            raise
        raise with_upload_error(error, upload_error) from None
    except ContentFilterError:
        raise for_display(error_type(f"{where}: the model refused.")) from None
    except OutputTokenLimitExceeded:
        raise for_display(
            error_type(
                f"{where}: the model used all {model.settings.max_output_tokens:,} "
                f"output tokens before finishing its answer. Raise "
                f"advanced.{model.step}.max_output_tokens, or lower "
                f"advanced.{model.step}.effort."
            )
        ) from None
    except UnexpectedModelBehavior:
        raise for_display(
            error_type(f"{where}: the model gave no usable answer.")
        ) from None


async def run_with_pdf[OutputT](  # noqa: PLR0913 - the request's parts and the PDF
    agent: Agent[None, OutputT],
    *,
    config: Config,
    model: StepModel,
    on_attached: Callable[[PdfTransport], None],
    pdf: PdfInfo,
    texts: Sequence[str],
    typical: int,
    where: str,
) -> AgentRunResult[OutputT]:
    """Attach the PDF and run an agent once, with the PDF, the texts and a cache point.

    The PDF's upload on the step's provider is reused or made, or the PDF goes inside
    the request when the upload fails. If the provider answers that it no longer has
    the uploaded file, the PDF is uploaded again once and the request starts over.

    Parameters
    ----------
    agent
        The agent: the outliner's, one of the domain schema's, or a verifier's for
        one of their answers.
    config
        The run's settings, for the upload and the output folder.
    model
        The step's model and settings.
    on_attached
        Called with how the request carries the PDF, each time the PDF is attached,
        before the request is sent.
    pdf
        The PDF.
    texts
        The text parts sent after the PDF.
    typical
        Expected output tokens for a replacement request.
    where
        What the request is about and the agent, for the error message.

    Returns
    -------
    AgentRunResult[OutputT]
        The run's result, whose output is the accepted answer.

    Raises
    ------
    AssemblyError
        If the model refuses, runs out of output tokens, or never gives an answer
        that matches the answer format, for assembly's model.
    ProviderError
        If the provider rejects the upload for an invalid API key or as too large,
        or a request fails after the provider retries.
    SchemaError
        Instead of `AssemblyError`, for the domain schema's model.
    """

    attachment = await attach_pdf(
        choice=model.choice,
        config=config,
        model=model.model,
        pdf=pdf,
        request_timeout_seconds=model.settings.request_timeout_seconds,
    )
    on_attached(attachment.transport)
    try:
        return await run_agent(
            agent,
            content=[attachment.content, *texts, CachePoint()],
            model=model,
            upload_error=attachment.upload_error,
            where=where,
        )
    except ProviderError as error:
        if not is_missing_file(error, attachment):
            raise
    attachment = await replace_missing_upload(
        attachment=attachment,
        choice=model.choice,
        config=config,
        model=model.model,
        pdf=pdf,
        request_timeout_seconds=model.settings.request_timeout_seconds,
    )
    on_attached(attachment.transport)
    with fallback_request(
        growth=Growth.PDF_TRANSPORT,
        reason=f"{where} after replacing the PDF upload",
        typical=typical,
    ):
        return await run_agent(
            agent,
            content=[attachment.content, *texts, CachePoint()],
            model=model,
            upload_error=attachment.upload_error,
            where=where,
        )


async def run_with_pdf_or_text[OutputT](  # noqa: PLR0913 - the request's forms and the PDF
    request: Callable[[bool], tuple[Agent[None, OutputT], list[str]]],
    *,
    config: Config,
    model: StepModel,
    on_attached: Callable[[PdfTransport], None],
    pdf: PdfInfo,
    typical: int,
    where: str,
) -> PdfOrText[OutputT]:
    """Run an agent with the PDF, or with the document's text when that is too long.

    The request goes first with the PDF, as `run_with_pdf` sends it. When the
    provider rejects it as longer than the model's context window, its text form goes
    instead, with the text parts and a cache point and no PDF.

    Parameters
    ----------
    request
        Makes the agent and the text parts of the request with the PDF when given
        ``False``, and of its text form when given ``True``.
    config
        The run's settings, for the upload and the output folder.
    model
        The step's model and settings.
    on_attached
        Called with how the request carries the PDF, each time the PDF is attached,
        before the request is sent.
    pdf
        The PDF.
    typical
        Expected output tokens for a replacement request.
    where
        What the request is about and the agent, for the log and error messages.

    Returns
    -------
    PdfOrText[OutputT]
        The run's result, and whether it came from the text form.

    Raises
    ------
    AssemblyError
        If the model refuses, runs out of output tokens, or never gives an answer
        that matches the answer format, or the text form is too long for the
        model's context window too, for assembly's model.
    ProviderError
        If the provider rejects the upload for an invalid API key or as too large,
        or a request fails after the provider retries for another reason than its
        length.
    SchemaError
        Instead of `AssemblyError`, for the domain schema's model.
    """

    created, texts = request(False)
    try:
        result = await run_with_pdf(
            created,
            config=config,
            model=model,
            on_attached=on_attached,
            pdf=pdf,
            texts=texts,
            typical=typical,
            where=where,
        )
    except ProviderError as error:
        if not error.context_window_exceeded:
            raise
    else:
        return PdfOrText(as_text=False, result=result)
    setting = model.choice.setting
    logger.info(
        "{where}: the request with the PDF is too long for the {step} model, "
        "{setting}, so it goes again with the document's text in place of the PDF",
        setting=setting,
        step=model.step,
        where=where,
    )
    created, texts = request(True)
    try:
        with fallback_request(
            growth=Growth.TEXT_FALLBACK,
            reason=f"{where} with text after the PDF exceeded the context window",
            typical=typical,
        ):
            result = await run_agent(
                created, content=[*texts, CachePoint()], model=model, where=where
            )
    except ProviderError as error:
        if not error.context_window_exceeded:
            raise
        raise for_display(
            ERROR_TYPES[model.step](
                f"{where}: the document's text is too long for one request to the "
                f"{model.step} model, {setting}, even with no PDF. Set "
                f"advanced.{model.step}.model to a model with a larger context window."
            )
        ) from error
    return PdfOrText(as_text=True, result=result)


def save_answer(  # noqa: PLR0913 - the answer, what proves it and where it goes
    file: _AnswerFile | ChainAnswerFile,
    *,
    completed: MutableMapping[RequestInputs, CompletedRequest],
    folder: OutputFolder,
    hold: bool = False,
    label: str | None = None,
    previous: Sequence[ReviewRecord] | None = None,
    step: str,
) -> str:
    """Save an answer file with the requests that prove its answers.

    Parameters
    ----------
    file
        The answer file.
    completed
        The answers that the step received and has not saved yet.
    folder
        The output folder.
    hold
        Whether the answer still waits for its review.
    label
        What the step calls the unit that it asked about.
    previous
        The recorded requests of the answers that the file keeps, or ``None`` for
        those of the file that it replaces.
    step
        The step, which names the answers' folder.

    Returns
    -------
    str
        The file's name in the output folder, such as
        ``assembly/chain-3f2a9c41d07b8e65.json``.
    """

    name = answer_name(file, step=step)
    basis = answer_basis(file)
    if previous is None:
        record = folder.record(name)
        previous = [] if record is None else record.requests
    requests = issue_requests(
        file,
        completed=completed,
        label=label,
        origin=folder.origin(name, key=file.fingerprint),
        previous=previous,
        # Only the answers made from page images depend on what a page shows.
        visibility_sha256=page_visibility_sha256() if basis.links else None,
    )
    folder.save(name, replace(basis, requests=requests), data=file, hold=hold)
    return name


async def save_reviewed[FileT: _AnswerFile](  # noqa: PLR0913 - the answer and its review
    file: FileT,
    *,
    fresh: bool,
    label: str | None = None,
    model: StepModel,
    previous: Sequence[ReviewRecord] | None = None,
    review: Callable[[FileT], Awaitable[FileT]],
    target: JobTarget,
    verify: bool,
) -> FileT:
    """Save an answer once it has the review its step requires.

    Parameters
    ----------
    file
        The answer, with any saved review that matches it.
    fresh
        Whether the answer is new. A new answer is saved out of sight until it has
        its review, so a run that stops keeps it.
    label
        What the step calls the unit that it asked about.
    model
        The step's model and settings.
    previous
        The recorded requests of the answer and review that the file keeps, or
        ``None`` for those of the file that it replaces.
    review
        Asks the verifier to review the answer, and returns the file with the review.
    target
        What the answer's requests are recorded for.
    verify
        Whether the step's verifier is on.

    Returns
    -------
    FileT
        The saved answer, with its review.
    """

    save = partial(
        save_answer,
        completed=model.model.completed,
        folder=model.model.folder,
        label=label,
        step=model.step,
    )
    if verify and file.verification is None:
        if fresh:
            save(file, hold=True)
        file = await review(file)
        save(file)
        return file
    save(file, previous=previous)
    if verify:
        await model.model.reuse_review(target)
    return file


async def verify_decision(
    request: DecisionRequest,
    *,
    answer: BreakVerdict,
    images: Sequence[UprightImage],
    model: StepModel,
) -> AnswerVerification[DecisionVerifierVerdict]:
    """Ask the verifier to review a decision on a break, with the checks enforced.

    The verifier's correction is checked with page-break verification's checks, and
    the request's retry rule decides whether it goes back.

    Parameters
    ----------
    request
        The request the decision was given for.
    answer
        The arbiter's accepted decision.
    images
        The upright images of the page before the break and the page after it.
    model
        The step's model and settings. Requests are recorded for the page before the
        break and the verifier.

    Returns
    -------
    AnswerVerification[DecisionVerifierVerdict]
        The review, with whether its correction is used.

    Raises
    ------
    AssemblyError
        If the verifier refuses, runs out of output tokens, or never gives a verdict
        that matches the verdict format.
    ProviderError
        If a request fails after the provider retries.
    """

    return await AnswerReview(
        about=request.about,
        answer=answer,
        checks=request.checks,
        model=model,
        results=break_check_results,
        shown="the two pages",
        target=request.target,
        verdict_type=DecisionVerifierVerdict,
        verification_type=AnswerVerification[DecisionVerifierVerdict],
    ).run(
        [
            *request._content(
                request._pictures(images, choice=model.choice),
                review=review_text(answer, failures=request.checks(answer)),
            )
        ],
        instructions=_decision_review_instructions(model.settings.instructions),
    )


async def verify_plain(
    batch: PlainBatch, *, answer: PlainAnswer, model: StepModel, shown: str
) -> AnswerVerification[PlainVerifierVerdict]:
    """Ask the verifier to review a batch's plain versions, with the check enforced.

    Parameters
    ----------
    batch
        The texts sent. With its ``styles`` off, the verifier is shown the answer
        without its style fields and answers with `TextOnlyPlainVerifierVerdict`.
    answer
        The simplifier's accepted answer.
    model
        The step's model and settings. Requests are recorded for the verifier with
        no page and the target ``batch <n>``.
    shown
        The submitted answer with its current failures.

    Returns
    -------
    AnswerVerification[PlainVerifierVerdict]
        The review, with whether its correction is used.

    Raises
    ------
    AssemblyError
        If the verifier refuses, runs out of output tokens, or never gives a verdict
        that matches the verdict format, for assembly's model.
    ProviderError
        If a request fails after the provider retries.
    TranslationError
        Instead of `AssemblyError`, for translation's model.
    """

    instructions, content = batch_messages(
        batch=batch,
        instructions=model.settings.instructions,
        review=shown,
        step=model.step,
        translate_to=None,
    )
    return await AnswerReview(
        about=plain_label(batch),
        answer=answer,
        checks=lambda corrected: run_plain_checks(
            answer=corrected, original=answer, texts=batch.texts
        ),
        model=model,
        results=check_results,
        shown="the texts",
        target=batch.target,
        verdict_type=PlainVerifierVerdict
        if batch.styles
        else TextOnlyPlainVerifierVerdict,
        verification_type=AnswerVerification[PlainVerifierVerdict],
    ).run(content, instructions=instructions)


def whole_chain_request(
    context: ChainContext, *, instructions: str | None
) -> ChainRequest:
    """Make the request about a chain with every page.

    Parameters
    ----------
    context
        The chain's context.
    instructions
        The user's assembly instructions, or ``None``.

    Returns
    -------
    ChainRequest
        The request, checked with every check against the chain, and recorded for
        the chain's first page and unit ID.
    """

    chain = context.chain
    return ChainRequest(
        about=chain_label(context),
        checks=partial(run_checks, context=context),
        prompts=join_chain(context, instructions=instructions),
        recover_obscured=context.pages[0].inputs.recover_obscured,
        target=ChainTarget(first=chain.pages[0], unit=chain.unit_id),
    )
