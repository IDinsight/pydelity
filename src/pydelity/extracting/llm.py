"""Asking the models about one page: the requests, the runs and their errors.

Each request carries page images and no PDF, in page order: the pages before, each
with a short label, where the PDF has them; one text part about the page and its
upright image; the pages after, each with a short label, where the PDF has them; and
a cache point after them all. A review adds the proposal legend and marked copies
after the cache point.
``advanced.extraction.neighbor_pages`` sets how many pages before and after the page
a request shows, and the neighboring pages are for context only. Anthropic requests
also cache the instructions, which are the same for every page of a run that sends a
spelling guide, and for every page that sends none. Google and OpenAI cache such
prefixes themselves. Every request streams, since an answer may hold up to
``advanced.extraction.max_output_tokens`` tokens.
"""

# Standard Library
from collections.abc import Mapping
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
from pydelity.config.schemas import ExtractionConfig
from pydelity.errors import ExtractionError
from pydelity.extracting.agents import (
    _coordinate_sha256,
    _has_coordinates,
    create_extraction_agent,
    create_verifier_agent,
)
from pydelity.extracting.overlays import SHEET_LABEL, Overlays
from pydelity.extracting.prompts import (
    SUPPLEMENT,
    VISIBLE_TARGET,
    extract_page,
    neighbor_label,
    verify_page,
)
from pydelity.extracting.rendering import UprightImage
from pydelity.extracting.schemas import (
    Neighbor,
    PageAnswer,
    PageContext,
    VerifierVerdict,
)
from pydelity.extracting.text_layer import PageText, guide_lines
from pydelity.providers.factory import _decoder_proof, _run_model
from pydelity.providers.ledger_model import LedgerModel, _Picture
from pydelity.providers.profiles import ModelChoice
from pydelity.review import CheckFailure, ExtractionCheckName, ExtractionHintName
from pydelity.utils.answers import _DecoderProof
from pydelity.utils.check_retries import RetryRule

# The name of each of page extraction's agents, in the ledger and in errors.
EXTRACTOR = "extractor"
VERIFIER = "verifier"


def _content(*, choice: ModelChoice, page: "PageInput", text: str) -> list[UserContent]:
    """Put together a request's content, in page order, then a cache point.

    Parameters
    ----------
    choice
        The step's model, whose provider decides the images' detail value.
    page
        The page, for its upright image and its neighbors' images.
    text
        The text about the page.

    Returns
    -------
    list[UserContent]
        Each page before's label and image, in page order; the text and the page's
        image; each page after's label and image, in page order; and a cache point.
    """

    before: list[UserContent] = []
    after: list[UserContent] = []
    for shown in page.neighbors:
        parts = [
            neighbor_label(shown.neighbor, context=page.context),
            _Picture(
                choice=choice,
                image=shown.image,
                target=(shown.neighbor.page_index, shown.neighbor.rotation),
            ),
        ]
        if shown.neighbor.page_index < page.context.page_index:
            before += parts
        else:
            after += parts
    extra: list[UserContent] = []
    target = (page.context.page_index, page.context.rotation)
    if page.supplement is not None:
        text += "\n" + VISIBLE_TARGET
        extra = [
            SUPPLEMENT,
            _Picture(
                choice=choice, image=page.supplement, kind="supplement", target=target
            ),
        ]
    return [
        *before,
        text,
        _Picture(choice=choice, image=page.image, target=target),
        *extra,
        *after,
        CachePoint(),
    ]


def _figure_proof[OutputT](
    *, agent: Agent[None, OutputT], result: AgentRunResult[OutputT]
) -> _DecoderProof | None:
    """Withhold a figure placement if the raw coordinate check is missing."""

    if not _has_coordinates(result.output):
        return None
    proof = _decoder_proof(agent=agent, result=result)
    if proof is None or proof.decoder_sha256 != _coordinate_sha256():
        raise ExtractionError("Cannot verify the figure coordinates.")._for_display()
    return proof


async def _run[OutputT](
    agent: Agent[None, OutputT],
    *,
    agent_name: str,
    content: list[UserContent],
    model: "StepModel",
    page: "PageInput",
) -> AgentRunResult[OutputT]:
    """Run an agent once, turning a failed answer into an `ExtractionError`.

    Parameters
    ----------
    agent
        The extraction agent or the verifier.
    agent_name
        `EXTRACTOR` or `VERIFIER`, for the error message.
    content
        The request's content.
    model
        The step's model and settings.
    page
        The page, for the error message.

    Returns
    -------
    AgentRunResult[OutputT]
        The run's result, whose output is the accepted answer.

    Raises
    ------
    ExtractionError
        If the model refuses, runs out of output tokens, or never gives an answer
        that matches the answer format. The message names the page and the agent.
    ProviderError
        If a request fails after the provider retries.
    """

    index = page.context.page_index
    where = f"Page {index + 1} (index {index}), {agent_name}"
    try:
        return await _run_model(agent=agent, content=content, streamed=True)
    except ContentFilterError:
        raise ExtractionError(f"{where}: the model refused.")._for_display() from None
    except OutputTokenLimitExceeded:
        raise ExtractionError(
            f"{where}: the model used all {model.settings.max_output_tokens:,} output "
            "tokens before finishing its answer. Raise "
            "advanced.extraction.max_output_tokens, or lower "
            "advanced.extraction.effort."
        )._for_display() from None
    except UnexpectedModelBehavior:
        raise ExtractionError(
            f"{where}: the model gave no usable answer."
        )._for_display() from None


@dataclass(frozen=True)
class ModelPage:
    """The extraction model's kept answer for a page, and how it was obtained.

    Attributes
    ----------
    answer
        The kept answer.
    attempts
        How many answers the model gave: 1 plus the retries used.
    decoder
        The decoding checks on the accepted answer, when applicable.
    exhausted_strict
        One digest for each strict failure kept on the last allowed attempt.
    failures
        Each check's failures on the kept answer, in the order the checks run, each
        with its ``left_because``.
    """

    answer: PageAnswer
    attempts: int
    decoder: _DecoderProof | None
    exhausted_strict: list[str]
    failures: dict[ExtractionCheckName, list[CheckFailure]]


@dataclass(frozen=True)
class ModelVerdict:
    """The verifier's verdict on a page's extraction, and how it was obtained.

    Attributes
    ----------
    attempts
        How many verdicts the verifier gave: 1 plus the retries used.
    correction_failures
        Each check's failures on the verdict's correction, each with its
        ``left_because``, or ``None`` when it has no correction.
    decoder
        The coordinate check for the correction, when it has a figure link.
    verdict
        The verdict as the verifier gave it.
    """

    attempts: int
    correction_failures: dict[ExtractionCheckName, list[CheckFailure]] | None
    decoder: _DecoderProof | None
    verdict: VerifierVerdict


@dataclass(frozen=True)
class NeighborImage:
    """The upright image of a page next to the page to extract.

    Attributes
    ----------
    image
        The neighboring page's upright image.
    neighbor
        Which page it is and how it was turned.
    """

    image: UprightImage
    neighbor: Neighbor


@dataclass(frozen=True)
class PageInput:
    """What the models are given about one page.

    Attributes
    ----------
    context
        The page's context.
    image
        The upright page image.
    neighbors
        The images of the pages before and after the page that its requests show,
        in page order. They are for context only.
    page_text
        The page's text layer.
    """

    context: PageContext
    image: UprightImage
    neighbors: list[NeighborImage]
    page_text: PageText
    supplement: UprightImage | None


@dataclass(frozen=True)
class StepModel:
    """Page extraction's model and settings, shared by every page of a run.

    Attributes
    ----------
    choice
        The model setting, split into its provider and model ID.
    model
        The model from `pydelity.providers.factory.build_model`; each page and agent
        gets its own ledger wrapper of it.
    settings
        Page extraction's settings.
    verify
        Whether the verifier reviews each page's extraction.
    """

    choice: ModelChoice
    model: LedgerModel
    settings: ExtractionConfig
    verify: bool


async def ask_extractor(*, model: StepModel, page: PageInput) -> ModelPage:
    """Ask the extraction model to read a page, with the checks enforced.

    Parameters
    ----------
    model
        The step's model and settings; requests are recorded for this page and the
        extractor.
    page
        The page.

    Returns
    -------
    ModelPage
        The kept answer, the number of answers and the checks it still fails.

    Raises
    ------
    ExtractionError
        If the model refuses, runs out of output tokens, or never gives an answer
        that matches the answer format.
    ProviderError
        If a request fails after the provider retries.
    """

    context, page_text = page.context, page.page_text
    prompts = extract_page(context, guide=guide_lines(page_text, context=context))
    retry_rule: RetryRule[ExtractionCheckName] = RetryRule()
    agent = create_extraction_agent(
        check_retries=model.settings.check_retries,
        context=context,
        instructions=prompts.system_message,
        model=model.model.for_page(agent=EXTRACTOR, page_index=context.page_index),
        page_text=page_text,
        retry_rule=retry_rule,
    )
    result = await _run(
        agent,
        agent_name=EXTRACTOR,
        content=_content(choice=model.choice, page=page, text=prompts.user_message),
        model=model,
        page=page,
    )
    return ModelPage(
        answer=result.output,
        attempts=result.usage.requests,
        decoder=_figure_proof(agent=agent, result=result),
        exhausted_strict=retry_rule._exhausted_strict(
            check_retries=model.settings.check_retries, result=result
        ),
        failures=retry_rule.kept,
    )


async def ask_verifier(  # noqa: PLR0913 - page, model and the submitted evidence
    *,
    answer: PageAnswer,
    differences: Mapping[ExtractionHintName, list[CheckFailure]],
    failures: Mapping[ExtractionCheckName, list[CheckFailure]],
    model: StepModel,
    overlays: Overlays,
    page: PageInput,
) -> ModelVerdict:
    """Ask the verifier to review a page's extraction, with the checks enforced.

    The verifier's correction is checked, and the run's retry rule decides whether it
    goes back. Its hint differences never send it back.

    Parameters
    ----------
    answer
        The extraction model's kept answer.
    differences
        The answer's differences from the hints.
    failures
        The checks the answer still fails.
    model
        The step's model and settings; requests are recorded for this page and the
        verifier.
    overlays
        The legend and labeled sheets for the original extraction.
    page
        The page.

    Returns
    -------
    ModelVerdict
        The verdict, the number of verdicts and the checks its correction fails.

    Raises
    ------
    ExtractionError
        If the verifier refuses, runs out of output tokens, or never gives a verdict
        that matches the verdict format.
    ProviderError
        If a request fails after the provider retries.
    """

    context, page_text = page.context, page.page_text
    prompts = verify_page(
        context,
        answer=answer,
        differences=differences,
        failures=failures,
        guide=guide_lines(page_text, context=context),
    )
    retry_rule: RetryRule[ExtractionCheckName] = RetryRule()
    agent = create_verifier_agent(
        check_retries=model.settings.check_retries,
        context=context,
        instructions=prompts.system_message,
        model=model.model.for_page(
            agent=VERIFIER, page_index=context.page_index
        )._reviewing(answer),
        page_text=page_text,
        retry_rule=retry_rule,
    )
    content = _content(choice=model.choice, page=page, text=prompts.user_message)
    content.append(overlays.legend)
    for number, sheet in enumerate(overlays.sheets, start=1):
        content.append(f"{SHEET_LABEL} {number} of {len(overlays.sheets)}.")
        content.append(
            _Picture(
                choice=model.choice,
                image=sheet,
                kind="sheet",
                target=(context.page_index, context.rotation),
            )
        )
    result = await _run(
        agent,
        agent_name=VERIFIER,
        content=content,
        model=model,
        page=page,
    )
    verdict = result.output
    return ModelVerdict(
        attempts=result.usage.requests,
        correction_failures=None if verdict.corrected is None else retry_rule.kept,
        decoder=_figure_proof(agent=agent, result=result),
        verdict=verdict,
    )
