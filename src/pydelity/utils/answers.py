"""Answer files: one model answer per file, in a step's own folder.

A step that saves its model answers one by one, such as assembly in ``assembly/``,
names each file by what the answer is about and the first 16 hex digits of its
fingerprint, such as ``chain-3f2a9c41d07b8e65.json``. A file is written atomically as
soon as its answer is accepted. Reuse requires evidence for the original request
and any review, followed by current checks on the saved answers.
"""

# Standard Library
from collections.abc import Mapping, Sequence
from dataclasses import InitVar, dataclass, field, replace
from pathlib import Path
from typing import TYPE_CHECKING, Any, Final, Literal, Protocol, Self

# Third Party Library
from loguru import logger
from pydantic import BaseModel, TypeAdapter

# Package Library
from pydelity.assembling.schemas import (
    PdfAnswerVerification,
    PlainAnswer,
    PlainVerifierVerdict,
    RejectedCorrection,
)
from pydelity.extracting.schemas import PageOriginal, VerifierVerdict
from pydelity.pipeline import current as publication
from pydelity.projecting import decoding
from pydelity.projecting.schemas import WindowAnswer, WindowVerifierVerdict
from pydelity.review import CheckFailure
from pydelity.surveying.schemas import SurveyOriginal
from pydelity.translating.schemas import TranslationAnswer, TranslationVerifierVerdict
from pydelity.utils.check_retries import (
    _check_results,
    _covered,
    _RecordedCheck,
    _valid_exhaustion,
    mark_kept,
)
from pydelity.utils.files import remove_stale_temp_files, write_model_atomic
from pydelity.utils.fingerprints import (
    _batch_target,
    _Completed,
    _Evidence,
    _Producer,
    _RequestInputs,
    _Review,
    _Target,
    fingerprint,
    prompt_hash,
)
from pydelity.utils.pdf import PdfRange, _pdf_evidence, _snapshot_sha256

if TYPE_CHECKING:
    # Package Library
    from pydelity.assembling.llm import _OutlineRequest
    from pydelity.proposing.llm import _SchemaRequest

# How many hex digits of an answer's fingerprint its file name carries.
_NAME_DIGITS = 16

# The fields every answer file has besides its answer, which these helpers read.
_SHARED_FIELDS = {"fingerprint", "schema_version"}


_AGENTS = {
    "chain": "joiner",
    "decision": "arbiter",
    "mapping": "mapper",
    "outline": "outliner",
    "plain": "simplifier",
    "proposal": "proposer",
    "translation": "translator",
    "window": "projector",
}


type _Job = Literal["producer", "reviewer"]


class _Checks[AnswerT](Protocol):
    """Run every live check on one complete answer before normalization."""

    def __call__(
        self, *, answer: AnswerT, attempts: int, correction: bool
    ) -> Sequence[_RecordedCheck]:
        """Check a submission or a correction in its current context."""


@dataclass(frozen=True, kw_only=True)
class _DecoderProof:
    """Keep the checks observed on one accepted answer or review.

    The request fingerprint already includes the source, target, model and
    effective output schema. The outcome excludes the decision to apply a
    correction and any checks that can be run again.
    """

    agent: str
    attempts: int
    compatibility: str = field(init=False)
    decoder_sha256: str
    fingerprint: str
    outcome: InitVar[object]
    rejected: bool
    streamed: bool

    def __post_init__(self, outcome: object) -> None:
        """Keep only the digest once the adapter has checked the typed output."""

        object.__setattr__(self, "compatibility", self._digest(outcome))

    def _digest(self, outcome: object) -> str:
        """Compare the same safe rejection fields before and after publication."""

        if isinstance(outcome, RejectedCorrection):
            outcome = {
                "problem": outcome.rejected_correction,
                "problems": outcome.problems,
            }
        return prompt_hash(
            self.fingerprint,
            self.agent,
            self.attempts,
            self.streamed,
            self.decoder_sha256,
            self.rejected,
            outcome,
        )

    def _matches(self, *, attempts: int, decoder_sha256: str, outcome: object) -> bool:
        """Require the original attempt, decoding rules and immutable output."""

        return (
            type(attempts) is int
            and self.attempts == attempts
            and self.decoder_sha256 == decoder_sha256
            and self.compatibility == self._digest(outcome)
        )


@dataclass(frozen=True, kw_only=True)
class _Origin:
    """Identify the source and the result that owns these requests."""

    fingerprint: str
    name: str
    pdf_sha256: str
    recover_obscured: bool


class _Original[AnswerT](Protocol):
    """The saved producer fields used to select a single answer."""

    @property
    def answer(self) -> AnswerT:
        """The submission before review."""

    @property
    def attempts(self) -> int:
        """How many attempts the producer used."""

    @property
    def checks(self) -> Sequence[_RecordedCheck]:
        """The producer's own checks and retry decisions."""


@dataclass(frozen=True, kw_only=True)
class _Outcome:
    """Describe one original, independent judgment or review in a typed file."""

    agent: str
    answer: dict[str, Any]
    attempts: int
    first: int | None
    last: int | None
    proposal: str | None
    step: str

    def _decoder(self, *, model: str, streamed: bool) -> str | None:
        """Compare only historical checks that apply to this output."""

        if self.step == "projection":
            return decoding._window_decoder(
                model, streamed=streamed, verifier=self._review
            )
        if self.step == "extraction":
            page = self.answer.get("corrected") if self._review else self.answer
            if page and any(
                (item.get("figure") or {}).get("cell") is not None
                for item in page["items"]
            ):
                # The agent owns this version and imports the request wrapper.
                # Package Library
                from pydelity.extracting.agents import _coordinate_sha256  # noqa: PLC0415 - the agent uses this module

                return _coordinate_sha256()
        return None

    def _inputs(
        self, *, label: str | None, origin: _Origin, value: dict[str, Any]
    ) -> _RequestInputs:
        """Rebuild the binding used by the spend guard for this job."""

        inputs = value["inputs"]
        survey = self.step == "survey"
        bounds = None
        if (
            survey
            and self.first is not None
            and self.last is not None
            and (self.first or self.last != inputs["page_count"] - 1)
        ):
            bounds = (self.first, self.last)
            label = PdfRange._label(first=self.first, last=self.last)
        return _RequestInputs(
            agent=self.agent,
            bounds=bounds,
            check_retries=inputs["settings"]["check_retries"],
            model=inputs["model"],
            page_index=None if survey else self.first,
            pdf_sha256=origin.pdf_sha256,
            recover_obscured=None if survey else origin.recover_obscured,
            step=self.step,
            target=label,
        )

    @property
    def _review(self) -> bool:
        """Treat the second break judgment as an independent producer."""

        return self.agent == "verifier" and self.step != "page_breaks"

    def _valid(self, *, inputs: _RequestInputs, record: _Producer | _Review) -> bool:
        """Check role, range, final attempt and the required proof shape."""

        if record.agent != self.agent or self._review != (
            record.proposal_sha256 is not None
        ):
            return False
        if record.target != _Target(
            first_page_index=self.first, last_page_index=self.last, name=inputs.target
        ):
            return False
        if self._review:
            return (
                not isinstance(record, _Producer)
                and type(self.attempts) is int
                and 1 <= self.attempts <= inputs.check_retries + 1
                and (
                    "problem" not in self.answer
                    or self.attempts == inputs.check_retries + 1
                )
            )
        return isinstance(record, _Producer) and _valid_exhaustion(
            attempts=self.attempts,
            check_retries=inputs.check_retries,
            exhausted_strict=record.exhausted_strict,
        )

    def _with_review(self, review: dict[str, Any]) -> "_Outcome":
        """Bind the verdict to the submitted answer before any correction."""

        independent = self.step == "page_breaks"
        answer = review.get("verdict")
        if answer is None:
            answer = {
                "problem": review["rejected_correction"],
                "problems": review["problems"],
            }
        return _Outcome(
            agent="verifier",
            answer=answer,
            attempts=review["attempts"],
            first=self.first,
            last=self.last,
            proposal=None if independent else fingerprint(self.answer),
            step=self.step,
        )


class _PdfFile[ReviewT](_Original[BaseModel], Protocol):
    """An outline, proposal or mapping with an independently recorded review."""

    @property
    def fingerprint(self) -> str:
        """The producer's request in its actual form."""

    @property
    def inputs(self) -> BaseModel:
        """The inputs for that request."""

    @property
    def verification(self) -> ReviewT | None:
        """The review saved with this submission, if present."""


@dataclass(frozen=True, kw_only=True)
class _PdfSubmission[FileT: _PdfFile]:
    """An owned answer with checked records for its producer and any review."""

    file: Final[FileT]
    records: list[_Review | None]

    def holds(self, *, file: _PdfFile, review_key: str | None) -> bool:
        """Check that this file holds the selected answer and all its proofs."""

        return (
            self.file == file
            and all(self.records)
            and review_key in (None, file.fingerprint)
        )

    def producer(self, *, inputs: BaseModel, key: str) -> _Producer | None:
        """Return the producer's retry record for matching inputs and request."""

        record = self.records[0]
        if (
            self.file.inputs != inputs
            or not isinstance(record, _Producer)
            or record.prompt_sha256 != key
        ):
            return None
        return record


class _ReviewText(Protocol):
    """Render the submission and its ordered findings for a reviewer."""

    def __call__(
        self, answer: BaseModel, *, failures: Mapping[str, Sequence[CheckFailure]]
    ) -> str:
        """Return the part of the request that describes the submitted answer."""


@dataclass(frozen=True, kw_only=True)
class _Selection[AnswerT]:
    """The retained answer and review, or the jobs that block their use.

    Jobs are per producer target. Resolve a producer first, then match any
    review again against the actual new submission before requesting it.
    A pending choice carries no diagnostics from the withdrawn answer.
    """

    answer: AnswerT | None = field(default=None, repr=False)
    attempts: int | None = None
    checks: Sequence[_RecordedCheck] = field(default=(), repr=False)
    jobs: tuple[_Job, ...] = ()
    verification: "_Verification[AnswerT] | RejectedCorrection | None" = field(
        default=None, repr=False
    )


class _Verdict[AnswerT](Protocol):
    """A verifier can propose a complete replacement."""

    @property
    def corrected(self) -> AnswerT | None:
        """The proposed answer when present."""


class _Verification[AnswerT](Protocol):
    """The recorded review, including its own retry decisions."""

    @property
    def attempts(self) -> int:
        """How many attempts the reviewer used."""

    @property
    def correction_applied(self) -> bool:
        """Whether the selected result uses the correction."""

    @property
    def correction_failures(self) -> Sequence[_RecordedCheck]:
        """The checks that failed on the correction."""

    @property
    def verdict(self) -> _Verdict[AnswerT]:
        """The verdict that belongs to the reviewed proposal."""

    def model_copy(self, *, update: dict[str, object]) -> Self:
        """Keep the verdict while updating its local disposition."""


def _chain_outcomes(value: dict[str, Any]) -> list[_Outcome]:
    """Check the chain windows against the ordered input pages."""

    pages = [page["page_index"] for page in value["inputs"]["pages"]]
    windows = value["windows"]
    if not windows:
        return _unit_outcomes(
            agent="joiner", bounds=(pages[0], pages[-1]), item=value, step="assembly"
        )
    if value["verification"] is not None:
        raise ValueError("A windowed chain has no aggregate review.")
    results = []
    for window in windows:
        first, last = window["first_page_index"], window["last_page_index"]
        if not pages or pages[0] != first or last <= first:
            raise ValueError("Unexpected chain window.")
        # The next join needs the previous window's last page.
        pages = pages[pages.index(last) :]
        results.extend(
            _unit_outcomes(
                agent="joiner", bounds=(first, last), item=window, step="assembly"
            )
        )
    if (
        len(pages) > 1
        and value["answer"]["joined"]
        and all(check["passed"] for check in windows[-1]["checks"])
    ):
        raise ValueError("Incomplete chain windows.")
    return results


def _compatibility(
    *,
    inputs: _RequestInputs,
    origin: _Origin,
    outcome: _Outcome,
    record: _Producer | _Review,
    value: dict[str, Any],
) -> str:
    """Bind the immutable output independently of later review and publication."""

    evidence = record.evidence
    schema = None
    if inputs.step == "projection":
        schema = (
            WindowVerifierVerdict if outcome._review else WindowAnswer
        ).model_json_schema()
    # The saved hint comparison and crop settings belong to the page file.
    # Each model sees only the sections and views in its own request.
    context = value["inputs"]
    key = origin.fingerprint
    name = origin.name
    if inputs.step == "survey":
        key = None
        context = context["facts_fingerprint"]
    elif inputs._chain:
        # A later page can change the parent request. Each proven window
        # stays bound to its PDF, permission, unit, pages and actual prompt.
        name = "assembly/chain"
        key = None
        context = context["prompt_version"]
    elif inputs.step == "projection":
        # Keep the actual retry history with the role that incurred it.
        # A replacement can still give the reviewer an identical submission.
        retries = [item for item in value["sent_back"] if item["agent"] == inputs.agent]
        context = [context["prompt_version"], retries]
        if outcome._review:
            name = "projection/window"
            key = None
    elif (inputs._outline or inputs.step == "schema") and outcome._review:
        # The same proposal may survive a new producer request. The reviewer
        # sees its own form of the document and the current findings.
        name = "assembly/outline" if inputs._outline else f"schema/{value['kind']}"
        key = None
        context = context["prompt_version"]
    elif inputs._decision:
        # The filename binds the prepared arbiter request. The page and
        # break links can change without changing either model's input.
        context = context["prompt_version"]
    elif inputs.step == "page_breaks":
        # A page rewrite changes the published links. Each judgment still
        # has its own prepared prompt, ordered views and retry decision.
        key = None
        context = context["prompt_version"]
    elif inputs.step == "extraction":
        key = None
        page = context["context"]
        context = [context["prompt_version"], page["rotation"], context["neighbors"]]
    return prompt_hash(
        name,
        key,
        inputs,
        context,
        record.model_dump(exclude={"compatibility"}, mode="json"),
        outcome.answer,
        outcome.attempts,
        None if inputs.step == "survey" else outcome.proposal,
        schema,
        outcome._decoder(model=inputs.model, streamed=evidence.streamed),
        _snapshot_sha256(inputs.pdf_sha256),
        _transport(evidence=evidence, inputs=inputs),
        publication._visibility(inputs),
    )


def _evidence_matches(
    *, evidence: _Evidence, inputs: _RequestInputs, value: dict[str, Any]
) -> bool:
    """Reject evidence for a different transport, batch, or kind of request."""

    if (evidence.transport is None) != (evidence.pdf_sha256 is None):
        return False
    if inputs.step == "survey":
        return (
            evidence.transport is not None
            and not evidence.parts
            and evidence.number is None
            and evidence.total is None
        )
    if inputs._outline or inputs.step == "schema":
        supplied = (
            value["verification"] if inputs.agent == "verifier" else value["inputs"]
        )
        return (
            value["kind"]
            in (("outline",) if inputs._outline else ("proposal", "mapping"))
            and evidence.streamed
            and evidence.pdf_sha256 == supplied["pdf_sha256"]
            and evidence.pdf_sha256 in (None, inputs.pdf_sha256)
            and not evidence.parts
            and evidence.number is None
            and evidence.total is None
        )
    if evidence.transport is not None:
        return False
    if value.get("kind") in ("plain", "translation"):
        return (
            evidence.number is not None
            and evidence.total is not None
            and evidence.number <= evidence.total
            and evidence.streamed
            and inputs.target
            == _batch_target(
                number=evidence.number,
                texts=value["inputs"]["texts"],
                total=evidence.total,
            )
            and not evidence.parts
        )
    return (
        evidence.number is None
        and evidence.total is None
        and _parts_match(evidence=evidence, inputs=inputs, value=value)
    )


def _file_outcomes(*, name: str, value: dict[str, Any]) -> list[_Outcome]:
    """Enumerate the actual invocation order, excluding local summaries."""

    if name == "pdf_survey.json":
        return _survey_outcomes(value)
    if name.startswith("pages/"):
        index = value["page_index"]
        if (
            name != f"pages/{index:04d}.json"
            or index != value["inputs"]["context"]["page_index"]
        ):
            raise ValueError("Page target changed.")
        return _unit_outcomes(
            agent="extractor",
            bounds=(index, index),
            item=value["original"] | {"verification": value["verification"]},
            step="extraction",
        )
    if name.startswith("page_breaks/"):
        first, last = value["earlier_page_index"], value["later_page_index"]
        if last != first + 1 or name != f"page_breaks/{first:04d}-{last:04d}.json":
            raise ValueError("Break target changed.")
        if value["judgment"] == "no_content":
            if value["verification"] is not None:
                raise ValueError("Unexpected second judgment.")
            return []
        item = value | {
            "answer": value["verdict"],
            "attempts": value["checks"][0]["attempts"],
        }
        return _unit_outcomes(
            agent="judge", bounds=(first, last), item=item, step="page_breaks"
        )
    return _model_outcomes(name=name, value=value)


def _live_record(
    *,
    completed: _Completed,
    origin: _Origin,
    outcome: _Outcome,
    value: dict[str, Any],
) -> _Review:
    """Require evidence from the completed adapter before issuing a record."""

    inputs = completed.inputs
    evidence = completed.evidence
    observed = (
        completed.attempts,
        completed.outcome,
        completed.decoder_sha256,
        completed.snapshot_sha256,
        completed.transport_sha256,
        completed.visibility_sha256,
    )
    expected = (
        outcome.attempts,
        prompt_hash(outcome.answer),
        outcome._decoder(model=inputs.model, streamed=evidence.streamed),
        _snapshot_sha256(inputs.pdf_sha256),
        _transport(evidence=evidence, inputs=inputs),
        publication._visibility(inputs),
    )
    if observed != expected:
        raise ValueError("The completed request and saved outcome differ.")
    details: dict[str, Any] = {
        "agent": inputs.agent,
        "evidence": evidence,
        "fingerprint": completed.fingerprint,
        "prompt_sha256": completed.prompt_sha256,
        "proposal_sha256": completed.proposal_sha256,
        "target": _Target(
            first_page_index=outcome.first,
            last_page_index=outcome.last,
            name=inputs.target,
        ),
    }
    # The digest omits itself. Validate the complete record before returning it.
    if completed.exhausted_strict is None:
        draft = _Review.model_construct(**details)
    else:
        draft = _Producer.model_construct(
            **details, exhausted_strict=completed.exhausted_strict
        )
    digest = _compatibility(
        inputs=inputs, origin=origin, outcome=outcome, record=draft, value=value
    )
    return type(draft).model_validate(draft.model_dump() | {"compatibility": digest})


def _marked_checks(
    *,
    check_retries: int,
    checks: Sequence[_RecordedCheck],
    original: bool,
    saved: Sequence[_RecordedCheck],
) -> list[_RecordedCheck]:
    """Label only selected work after accounting for every strict occurrence."""

    attempts = checks[0].attempts
    failures = mark_kept(
        failures={check.name: check.failures for check in checks},
        saved=[check for check in saved if check.attempts == attempts],
    )
    results = []
    for check in checks:
        listed = failures[check.name]
        for failure in listed:
            if original and failure.strict:
                # Every strict occurrence on this producer matched its live record.
                failure.left_because = "retries_ran_out"
            elif failure.left_because == "retries_ran_out":
                if attempts <= check_retries:
                    failure.left_because = "rechecked"
            elif failure.left_because == "model_kept" and attempts == 1:
                failure.left_because = "rechecked"
        results.append(check.model_copy(update={"failures": listed}))
    return results


def _matching_pdf_review[ReviewT: PdfAnswerVerification](
    *,
    original: _PdfFile[ReviewT],
    render: _ReviewText,
    request: "_OutlineRequest | _SchemaRequest",
    sources: Mapping[str, _PdfSubmission[_PdfFile[ReviewT]]],
) -> tuple[str | None, ReviewT | None]:
    """Match the submitted answer and findings in the form the reviewer saw.

    Prefer the review saved with this answer. A producer that falls back to
    text can repeat a submission whose reviewer saw the PDF, or vice versa.
    """

    proposal = prompt_hash(original.answer)
    prompts: dict[bool, str] = {}
    shown = None
    for key in sorted(sources, key=lambda key: key != original.fingerprint):
        source = sources[key]
        review = source.file.verification
        if review is None:
            continue
        record = source.records[1]
        if record is None or record.proposal_sha256 != proposal:
            continue

        as_text = review.pdf_sha256 is None
        if shown is None:
            shown = render(
                original.answer, failures={c.name: c.failures for c in original.checks}
            )
        if as_text not in prompts:
            prompts[as_text] = request._prompt(as_text=as_text, review=shown)
        if record.prompt_sha256 == prompts[as_text]:
            return key, review
    return None, None


def _matching_review[AnswerT](
    *,
    check_retries: int,
    review: _Verification[AnswerT] | RejectedCorrection | None,
    review_matches: bool,
) -> _Verification[AnswerT] | RejectedCorrection | None:
    """Require matching evidence and a final attempt for an unsafe correction."""

    if not review_matches or review is None:
        return None
    if (
        type(review.attempts) is not int
        or not 1 <= review.attempts <= check_retries + 1
    ):
        return None
    if isinstance(review, RejectedCorrection) and review.attempts != check_retries + 1:
        return None
    return review


def _model_outcomes(*, name: str, value: dict[str, Any]) -> list[_Outcome]:
    """Use the producer file key even when only a verifier changes."""

    step, _, filename = name.partition("/")
    kind = value["kind"]
    if filename != answer_file_name(fingerprint=value["fingerprint"], kind=kind):
        raise ValueError("Unexpected answer key.")
    if kind == "chain":
        return _chain_outcomes(value)
    bounds = (None, None)
    if kind == "decision":
        inputs = value["inputs"]
        bounds = (inputs["earlier"]["page_index"], inputs["later"]["page_index"])
    return _unit_outcomes(agent=_AGENTS[kind], bounds=bounds, item=value, step=step)


def _ordered_records(
    *, outcomes: Sequence[_Outcome], previous: Sequence[_Review], writing: bool
) -> Sequence[_Review | None]:
    """Leave a gap for missing proof without shifting another role or range.

    Require the surviving roles and targets in order on read. A rewrite
    may drop a review or split a range after the source was checked.
    """

    if not writing and len(previous) == len(outcomes):
        return previous
    retained = {
        (
            record.agent,
            record.target.first_page_index,
            record.target.last_page_index,
        ): record
        for record in previous
    }
    records = [retained.get((part.agent, part.first, part.last)) for part in outcomes]
    if not writing and [item for item in records if item is not None] != list(previous):
        raise ValueError("Unexpected request order.")
    return records


def _outcome_hash(output: object) -> str:
    """Include null style fields where the saved type restores them."""

    for schema in (
        PlainAnswer,
        PlainVerifierVerdict,
        TranslationAnswer,
        TranslationVerifierVerdict,
        VerifierVerdict,
    ):
        if isinstance(output, schema):
            return prompt_hash(TypeAdapter(schema).dump_python(output, mode="json"))
    return prompt_hash(output)


def _parts_match(
    *, evidence: _Evidence, inputs: _RequestInputs, value: dict[str, Any]
) -> bool:
    """Check the kinds of sections that the agent can receive."""

    kinds = [part.kind for part in evidence.parts]
    if inputs.step == "extraction":
        count = len(value["inputs"]["neighbors"]) + 1
        if (
            kinds.count("visible") != count
            or kinds.count("supplement") > int(bool(inputs.recover_obscured))
            or kinds.count("guide") > 1
        ):
            return False
        if inputs.agent == "verifier":
            return kinds.count("legend") == kinds.count("differences") == 1 and set(
                kinds
            ) <= {
                "differences",
                "visible",
                "supplement",
                "guide",
                "legend",
                "sheet",
            }
        return set(kinds) <= {"visible", "supplement", "guide"}
    if inputs._chain or inputs.step == "page_breaks" or inputs._decision:
        expected = ["visible"] * len(kinds) if inputs._chain else ["visible", "visible"]
        return (
            bool(kinds[1:])
            and evidence.streamed == (inputs.step == "assembly")
            and kinds == expected
        )
    if inputs.page_index is not None:
        return "visible" in kinds and set(kinds) <= {"visible", "guide", "differences"}
    return not kinds and (
        inputs.step != "projection" or (evidence.streamed and inputs.target is not None)
    )


def _records(
    *,
    completed: dict[_RequestInputs, _Completed] | None,
    label: str | None,
    origin: _Origin,
    previous: Sequence[_Review],
    value: dict[str, Any],
) -> list[_Review | None]:
    """Check each position independently. Only a completed call can supply new proof."""

    outcomes = _file_outcomes(name=origin.name, value=value)
    if completed is None and len(previous) > len(outcomes):
        raise ValueError("Unexpected request count.")
    aligned: Sequence[_Review | None] = previous
    if origin.name == "pdf_survey.json" or origin.name.startswith(
        (
            "pages/",
            "page_breaks/",
            "assembly/decision-",
            "assembly/chain-",
            "assembly/outline-",
            "assembly/plain-",
            "projection/",
            "schema/",
            "translation/",
        )
    ):
        aligned = _ordered_records(
            outcomes=outcomes, previous=previous, writing=completed is not None
        )
    saved = []
    for position, outcome in enumerate(outcomes):
        prior = aligned[position] if position < len(aligned) else None
        target = _target_label(label=label, outcome=outcome, prior=prior, value=value)
        inputs = outcome._inputs(label=target, origin=origin, value=value)
        live = completed.get(inputs) if completed is not None else None
        if live is not None:
            prior = _live_record(
                completed=live, origin=origin, outcome=outcome, value=value
            )
        if prior is None or not outcome._valid(inputs=inputs, record=prior):
            saved.append(None)
            continue
        matches = _evidence_matches(evidence=prior.evidence, inputs=inputs, value=value)
        expected = _compatibility(
            inputs=inputs, origin=origin, outcome=outcome, record=prior, value=value
        )
        saved.append(prior if matches and expected == prior.compatibility else None)
    return saved


def _reviewed_answer[AnswerT](
    *,
    check: _Checks[AnswerT],
    check_retries: int,
    eligible: bool,
    names: tuple[str, ...],
    review: _Verification[AnswerT],
) -> tuple[_Verification[AnswerT], _Selection[AnswerT] | None]:
    """Recheck the complete correction and keep findings only on retained work."""

    correction = review.verdict.corrected
    if correction is None:
        return review, None

    checks = check(answer=correction, attempts=review.attempts, correction=True)
    _check_results(attempts=review.attempts, checks=checks, names=names)
    failed = [result for result in checks if not result.passed]
    if not failed:
        applied = review.model_copy(
            update={"correction_applied": True, "correction_failures": []}
        )
        return applied, _Selection(
            answer=correction,
            attempts=review.attempts,
            checks=checks,
            verification=applied,
        )
    if not eligible:
        return review, None

    rejected = _marked_checks(
        check_retries=check_retries,
        checks=failed,
        original=False,
        saved=review.correction_failures,
    )
    return review.model_copy(
        update={"correction_applied": False, "correction_failures": rejected}
    ), None


def _select_answer[AnswerT](  # noqa: PLR0913 - one producer and its review
    *,
    check: _Checks[AnswerT],
    check_retries: int,
    exhausted_strict: list[str] | None,
    original: _Original[AnswerT],
    require_review: bool,
    review: _Verification[AnswerT] | RejectedCorrection | None,
    review_matches: bool,
) -> _Selection[AnswerT]:
    """Select a checked answer before building any dependent result.

    Parameters
    ----------
    check
        Run the producer or correction checks on the complete typed answer.
    check_retries
        The retry allowance for each matching request.
    exhausted_strict
        Strict digests bound to the live producer. Supply ``None`` if the
        producer or its record could not be matched.
    original
        The producer's unmodified submission, attempts and checks.
    require_review
        Whether the selected work must have a current review.
    review
        The recorded review, including a rejected correction, if any.
    review_matches
        Whether the review request, proposal, verdict and proof match.

    Returns
    -------
    _Selection
        The checked correction or original with current diagnostics, or the
        outstanding jobs. No model requests or attempts are made here.
    """

    replace = _Selection[AnswerT](
        jobs=("producer", "reviewer") if require_review else ("producer",)
    )
    if exhausted_strict is None or not _valid_exhaustion(
        attempts=original.attempts,
        check_retries=check_retries,
        exhausted_strict=exhausted_strict,
    ):
        return replace

    checks = check(answer=original.answer, attempts=original.attempts, correction=False)
    names = tuple(dict.fromkeys(result.name for result in checks))
    if not names:
        raise ValueError("A producer needs its complete set of checks.")
    _check_results(attempts=original.attempts, checks=checks, names=names)
    eligible = _covered(
        exhausted_strict=exhausted_strict,
        failures={result.name: result.failures for result in checks},
    )
    current = _matching_review(
        check_retries=check_retries, review=review, review_matches=review_matches
    )
    if current is not None and not isinstance(current, RejectedCorrection):
        current, selected = _reviewed_answer(
            check=check,
            check_retries=check_retries,
            eligible=eligible,
            names=names,
            review=current,
        )
        if selected is not None:
            return selected

    if not eligible:
        return replace
    if require_review and current is None:
        if review is None and isinstance(original, (PageOriginal, SurveyOriginal)):
            return replace
        return _Selection(jobs=("reviewer",))
    return _Selection(
        answer=original.answer,
        attempts=original.attempts,
        checks=_marked_checks(
            check_retries=check_retries,
            checks=checks,
            original=True,
            saved=original.checks,
        ),
        verification=current,
    )


def _shared(answer_file: BaseModel) -> tuple[str, str]:
    """Read an answer file's fingerprint and schema version.

    Parameters
    ----------
    answer_file
        The answer file.

    Returns
    -------
    tuple[str, str]
        Its ``fingerprint`` and ``schema_version``.
    """

    fields = answer_file.model_dump(include=_SHARED_FIELDS)
    return fields["fingerprint"], fields["schema_version"]


def _survey_outcomes(value: dict[str, Any]) -> list[_Outcome]:
    """Associate every clipped review with the original that supplied it."""

    results = []
    ranges = iter(value["ranges"])
    _survey_shape(value)
    count = value["inputs"]["page_count"]
    start = 0
    for original in value["originals"]:
        first, last = original["first_page_index"], original["last_page_index"]
        if first != start or not first <= last < count:
            raise ValueError("Unexpected survey range.")
        result = _Outcome(
            agent="surveyor",
            answer=original["answer"],
            attempts=original["attempts"],
            first=first,
            last=last,
            proposal=None,
            step="survey",
        )
        results.append(result)
        if not value["ranges"]:
            if value["verification"] is not None:
                results.append(result._with_review(value["verification"]))
            start = last + 1
            continue
        while start <= last:
            part = next(ranges, None)
            if (
                part is None
                or part["first_page_index"] != start
                or not start <= part["last_page_index"] <= last
            ):
                raise ValueError("Unexpected survey review range.")
            start = part["last_page_index"] + 1
            if part["verification"] is not None:
                review = result._with_review(part["verification"])
                results.append(
                    replace(review, first=part["first_page_index"], last=start - 1)
                )
    if start != count or next(ranges, None) is not None:
        raise ValueError("Incomplete survey.")
    return results


def _survey_shape(value: dict[str, Any]) -> None:
    """Keep the whole-document and ranged review forms mutually exclusive."""

    if value["ranges"]:
        if value["verification"] is not None or len(value["ranges"]) == 1:
            raise ValueError("A split survey needs separate ranges.")
    elif len(value["originals"]) != 1:
        raise ValueError("Expected one whole survey.")


def _target_label(
    *,
    label: str | None,
    outcome: _Outcome,
    prior: _Review | None,
    value: dict[str, Any],
) -> str | None:
    """Recover a target only under the compatibility digest of its own record."""

    kind = value.get("kind")
    if kind not in ("window", "chain", "plain", "translation"):
        return None
    if label is None:
        return None if prior is None else prior.target.name
    if value.get("windows"):
        return f"{label}, page indexes {outcome.first} to {outcome.last}"
    return label


def _transport(*, evidence: _Evidence, inputs: _RequestInputs) -> str | None:
    """Compare the actual attachment, including its cut boundaries."""

    if evidence.transport is None or evidence.pdf_sha256 is None:
        return None
    return _pdf_evidence(
        bounds=inputs.bounds,
        pdf_sha256=evidence.pdf_sha256,
        source_sha256=inputs.pdf_sha256,
        transport=evidence.transport,
    ).compatibility


def _unit_outcomes(
    *,
    agent: str,
    bounds: tuple[int | None, int | None],
    item: dict[str, Any],
    step: str,
) -> list[_Outcome]:
    """Keep the original ahead of its review."""

    result = _Outcome(
        agent=agent,
        answer=item["answer"],
        attempts=item["attempts"],
        first=bounds[0],
        last=bounds[1],
        proposal=None,
        step=step,
    )
    review = item["verification"]
    return [result] if review is None else [result, result._with_review(review)]


def answer_file_name(*, fingerprint: str, kind: str) -> str:
    """Name an answer's file by its kind and fingerprint.

    Parameters
    ----------
    fingerprint
        The answer's ``sha256:`` fingerprint.
    kind
        What the answer is about, such as ``chain``.

    Returns
    -------
    str
        The file name, such as ``chain-3f2a9c41d07b8e65.json``.

    Examples
    --------
    >>> answer_file_name(fingerprint="sha256:3f2a9c41d07b8e65aa", kind="chain")
    'chain-3f2a9c41d07b8e65.json'
    """

    digits = fingerprint.removeprefix("sha256:")[:_NAME_DIGITS]
    return f"{kind}-{digits}.json"


def clear_answers(folder: Path) -> list[Path]:
    """Remove only owned, unchanged answers for ``overwrite``.

    Parameters
    ----------
    folder
        The step's folder. A folder that does not exist has nothing to delete.

    Returns
    -------
    list[Path]
        The files deleted, sorted by path.
    """

    for leftover in remove_stale_temp_files(folder):
        logger.debug("Removed {path}, left by an interrupted write", path=leftover)
    answers = {
        path: entry.sha256
        for path, entry in publication._answers(folder).items()
        if path.name
        == answer_file_name(
            fingerprint=entry.fingerprint, kind=path.name.partition("-")[0]
        )
    }
    publication.invalidate(*(f"{folder.name}/{path.name}" for path in answers))
    removed = []
    for path, digest in sorted(answers.items()):
        publication._check_destination(path)
        if publication._owns_file(digest=digest, path=path):
            publication._unlink(path)
            removed.append(path)
    return removed


def save_answer(answer_file: BaseModel, *, folder: Path, kind: str) -> str:
    """Write an answer file atomically, creating the step's folder if needed.

    Parameters
    ----------
    answer_file
        The answer file, which has a ``fingerprint`` field.
    folder
        The step's folder, such as ``<output folder>/assembly``.
    kind
        What the answer is about, such as ``chain``.

    Returns
    -------
    str
        The file's path relative to the output folder, such as
        ``assembly/chain-3f2a9c41d07b8e65.json``.
    """

    name = answer_file_name(fingerprint=_shared(answer_file)[0], kind=kind)
    publication._make_folder(folder)
    write_model_atomic(model=answer_file, path=folder / name)
    return f"{folder.name}/{name}"
