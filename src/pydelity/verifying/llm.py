"""Asking the models about one break: the requests, the runs and their errors.

Each request carries the two pages of the break and no PDF: a text part about the
page before the break, its upright image, a text part about the page after it, its
upright image, and a cache point after them, so retries and the verifier's request
read all of it from the provider's prompt cache. The judge and the verifier send the
same request, so the verifier judges the break without seeing the judge's verdict.
Anthropic requests also cache the instructions, which are the same for every break
of a run. Google and OpenAI cache such prefixes themselves.
"""

# Standard Library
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
from pydelity.config.schemas import PageBreaksConfig
from pydelity.costs.schemas import PageTarget
from pydelity.errors import PageBreakError, for_display
from pydelity.extracting.rendering import UprightImage
from pydelity.extracting.schemas import PageFile
from pydelity.providers.factory import run_model
from pydelity.providers.ledger_model import LedgerModel, Picture, page_prompt
from pydelity.providers.profiles import AnswerFormat, ModelChoice, parse_model
from pydelity.review import BreakCheckName, CheckFailure
from pydelity.utils.check_retries import RetryRule
from pydelity.utils.fingerprints import PromptImage, RequestInputs
from pydelity.verifying.agents import create_break_agent
from pydelity.verifying.prompts import BreakPrompts, judge_break
from pydelity.verifying.schemas import BreakContext, BreakInputs, BreakVerdict

# The name of each of page-break verification's agents, in the ledger and in errors.
JUDGE = "judge"
VERIFIER = "verifier"


def _content[ImageT](
    *, earlier: ImageT, later: ImageT, prompts: BreakPrompts
) -> list[str | ImageT | CachePoint]:
    """Interleave the same text and image order on dispatch and replay."""

    return [prompts.earlier_text, earlier, prompts.later_text, later, CachePoint()]


async def _run(
    agent: Agent[None, BreakVerdict],
    *,
    agent_name: str,
    content: list[UserContent],
    model: "StepModel",
    request: "BreakInput",
) -> AgentRunResult[BreakVerdict]:
    """Run an agent once, turning a failed answer into a `PageBreakError`.

    Parameters
    ----------
    agent
        The judge's or the verifier's agent.
    agent_name
        `JUDGE` or `VERIFIER`, for the error message.
    content
        The request's content.
    model
        The step's model and settings.
    request
        The break, for the error message.

    Returns
    -------
    AgentRunResult[BreakVerdict]
        The run's result, whose output is the accepted verdict.

    Raises
    ------
    PageBreakError
        If the model refuses, runs out of output tokens, or never gives an answer
        that matches the answer format. The message names the break and the agent.
    ProviderError
        If a request fails after the provider retries.
    """

    number = request.earlier.page_index + 1
    where = f"Break after page {number} (pages {number} and {number + 1}), {agent_name}"
    try:
        return await run_model(agent=agent, content=content, streamed=False)
    except ContentFilterError:
        raise for_display(PageBreakError(f"{where}: the model refused.")) from None
    except OutputTokenLimitExceeded:
        raise for_display(
            PageBreakError(
                f"{where}: the model used all {model.settings.max_output_tokens:,} "
                "output tokens before finishing its answer. Raise "
                "advanced.page_breaks.max_output_tokens, or lower "
                "advanced.page_breaks.effort."
            )
        ) from None
    except UnexpectedModelBehavior:
        raise for_display(
            PageBreakError(f"{where}: the model gave no usable answer.")
        ) from None


@dataclass(frozen=True)
class BreakAnswer:
    """A model's accepted verdict on a break, as the judge or the verifier.

    Attributes
    ----------
    attempts
        How many verdicts the model gave: 1 plus the retries used.
    exhausted_strict
        One digest for each strict failure kept on the last allowed attempt.
    failures
        Each check's failures on the accepted verdict, in the order the checks run,
        each with its ``left_because``.
    verdict
        The accepted verdict.
    """

    attempts: int
    exhausted_strict: list[str]
    failures: dict[BreakCheckName, list[CheckFailure]]
    verdict: BreakVerdict


@dataclass(frozen=True)
class BreakInput:
    """What the models are given about one break.

    Attributes
    ----------
    context
        The break's context.
    earlier
        The page file of the page before the break.
    earlier_image
        The upright image of the page before the break.
    later
        The page file of the page after the break.
    later_image
        The upright image of the page after the break.
    """

    context: BreakContext
    earlier: PageFile
    earlier_image: UprightImage
    later: PageFile
    later_image: UprightImage


@dataclass(frozen=True)
class StepModel:
    """Page-break verification's model and settings, shared by every break of a run.

    Attributes
    ----------
    choice
        The model setting, split into its provider and model ID.
    model
        The model from `pydelity.providers.factory.build_model`. Each break and
        agent gets its own ledger wrapper of it.
    settings
        Page-break verification's settings.
    """

    choice: ModelChoice
    model: LedgerModel
    settings: PageBreaksConfig


async def ask_model(
    *, agent: str, model: StepModel, request: BreakInput
) -> BreakAnswer:
    """Ask the model for a verdict on a break, as one agent, with the checks enforced.

    The judge and the verifier send the same request, built from the break alone, so
    the verifier never sees the judge's verdict.

    Parameters
    ----------
    agent
        `JUDGE` or `VERIFIER`. Requests are recorded for the break's earlier page
        and this agent, and errors name it.
    model
        The step's model and settings.
    request
        The break.

    Returns
    -------
    BreakAnswer
        The accepted verdict, the number of verdicts and the checks it still fails.

    Raises
    ------
    PageBreakError
        If the model refuses, runs out of output tokens, or never gives a verdict
        that matches the verdict format.
    ProviderError
        If a request fails after the provider retries.
    """

    earlier, later = request.earlier, request.later
    prompts = judge_break(request.context, earlier=earlier, later=later)
    retry_rule: RetryRule[BreakCheckName] = RetryRule()
    created = create_break_agent(
        agent=agent,
        check_retries=model.settings.check_retries,
        earlier=earlier,
        instructions=prompts.system_message,
        later=later,
        model=model.model.for_agent(agent=agent, target=PageTarget(earlier.page_index)),
        retry_rule=retry_rule,
    )
    result = await _run(
        created,
        agent_name=agent,
        content=[
            *_content(
                earlier=Picture(
                    choice=model.choice,
                    image=request.earlier_image,
                    target=(earlier.page_index, earlier.rotation),
                ),
                later=Picture(
                    choice=model.choice,
                    image=request.later_image,
                    target=(later.page_index, later.rotation),
                ),
                prompts=prompts,
            )
        ],
        model=model,
        request=request,
    )
    return BreakAnswer(
        attempts=result.usage.requests,
        exhausted_strict=retry_rule.exhausted_strict(
            check_retries=model.settings.check_retries, result=result
        ),
        failures=retry_rule.kept,
        verdict=result.output,
    )


def break_prompt(
    *,
    agent: str,
    images: tuple[PromptImage, PromptImage],
    inputs: BreakInputs,
    prompts: BreakPrompts,
    recover_obscured: bool,
) -> str:
    """Hash the request about a page break that would be sent today.

    Parameters
    ----------
    agent
        Which judgment or review the request is for.
    images
        The images of the earlier and the later page, as the saved record describes
        them.
    inputs
        What the verdict depends on.
    prompts
        Today's prompts for the break.
    recover_obscured
        Whether the run recovers covered content.

    Returns
    -------
    str
        The hash that a saved record of the same request holds.
    """

    choice = parse_model(inputs.model)
    settings = inputs.settings
    request = RequestInputs(
        agent=agent,
        bounds=None,
        check_retries=settings.check_retries,
        model=inputs.model,
        page_index=inputs.earlier.page_index,
        pdf_sha256=inputs.pdf_sha256,
        recover_obscured=recover_obscured,
        step="page_breaks",
        target=None,
    )
    return page_prompt(
        answer=AnswerFormat(
            check_retries=settings.check_retries,
            instructions=prompts.system_message,
            output_type=BreakVerdict,
            strict=None,
        ),
        choice=choice,
        content=_content(earlier=images[0], later=images[1], prompts=prompts),
        inputs=request,
        settings=choice.settings(
            effort=settings.effort,
            max_output_tokens=settings.max_output_tokens,
            step=request.step,
        ),
        streamed=False,
    )
