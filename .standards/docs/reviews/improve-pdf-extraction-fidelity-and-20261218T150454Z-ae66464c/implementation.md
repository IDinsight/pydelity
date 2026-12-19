<!-- STANDARDS
Artifact: REVIEW
Cycle: improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c
ReviewKind: IMPLEMENTATION
-->

# Review Report

`Cycle`: `improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c` `ReviewKind`: `IMPLEMENTATION`
`Status`: `BLOCKED` `User Style`: `tony`

## Assessed Inputs and Scope

- `STANDARD`, `FULL_DELIVERABLE`, AC-001 through AC-035. At entry
  `.standards/STATE.md` records a forward handoff from full testing, no
  recovery, obligations, pending changes or blockers. No previous review.
- The comparison starts at `66d4bf6` (installation immediately before this
  cycle's audit) and ends at `24617c7c54c74b95712f97f633c9adc5cc6af5ac` on
  `tz6/evals`. The last source change is `6777a44`, tests and generated
  reference pages end at `fe43b67`, and the badge at `70ff076`. Only the
  verification report and state changed since then. No staged, unstaged,
  deleted or untracked project changes at entry.
- In `.standards/docs/`, the cycle's `scope`, `specs`, `development` and
  `verification` Markdown files have SHA-256 prefixes `3b46a2b06efc5746`,
  `f147feb7a3ce38f1`, `815a7605a8fb7821` and `fbfda0dc7fc58347`.
  `.standards/CONTEXT.md` is `3ca8d32462a98cf7`. The same revision identifies
  `src/pydelity/`, `tests/`, `examples/`, `docs/`, `justfile`, CI, `pyproject.toml`
  and `uv.lock`. Local `graveyard/decisions_and_backlog.md` is `3ad365ffa85105a0`.
  Paths to Python package modules below are relative to `src/pydelity/`.
- Project references loaded — `NONE`. Neither upstream record lists any.
  The visible conversation contains no authoring work. Earlier client
  history and author models are unavailable, so independence beyond this
  view and a different model of equal or higher capability cannot be certified.
  No live calls or new recovery of private documents.

## Contract and Evidence Assessment

The 18 Developer steps are DONE with no increment. Tester completed FULL
REVERIFY with no target. The assessed revisions match. Earlier red suites in
the plan involved previous fixture shapes and assertions. The final test
tree and its rerun supersede those counts. Tester's F-1 through F-5 cover
equal contributions, visibility, projection and clipped replay. I checked
the resulting paths and passing regressions. The cases below are separate.

The middle column refers to the named design sections, current source and
Tester's AC entries and execution evidence unless identified as Developer
self-checks (DEV) or my checks (A–F). “Supported” applies to the indicated
criterion and evidence, subject to the limits below.

| Condition | Design and assessed evidence | Disposition |
| --- | --- | --- |
| AC-001 | From source to request, all nine Open entries, Auditor traces and four baseline identities (E) | Supported. Traced the missing views, relationships, context, support and rates to the first affected request or computation. The layout and quote examples separate model choices from deterministic omissions. |
| AC-002 | Alternatives, Risks and follow-up, plan decisions and approved names | Supported. Paired views, fragment ranges, shared evidence, attribution and upstream prices address distinct losses. Alternatives account for disclosure, tokens, reuse and regressions. No Postponed dependency or new private fixture needed. |
| AC-003 | Permission and saved results, CLI, configuration, sync and async entry points, `current.bind`, CLI and API tests | Supported. Defaults, short forms, digest checks, explicit denial and the separate spend decision agree. A grant for another PDF is rejected. |
| AC-004 | Same section, ordinary run notice, log and report assertions in `test_cli.py` | Supported. The notice covers intentional concealment without identifying values, detecting redactions or promising sanitization. |
| AC-005 | Same section, directory selection, index and asset checks, API recovery isolation | Supported for cross-mode reuse and guarded reads. Recovered answers and edits stay separate from ordinary results. Both modes count root spend. |
| AC-005 | What reaches a page request, `visibility.py`, probe, spelling guide and corrections, `test_visibility.py`, D | **F-004**. Tests cover hidden modes, later paint and blank backgrounds. Unrelated earlier contrast can still admit invisible text. |
| AC-006 | Authorized view, extraction content ordering and supplement hash tests, Tester's authorized index 0 comparison and saved run E | Supported. Both agents received the paired evidence. Tester confirmed six numbers and email characters were legible and 14 cited strings survived. I checked the indexed files without viewing private contacts. |
| AC-007 | Authorized view, `replay.py`, six replay tests, Tester's redaction and clip controls | Supported. Placed scans, turns, clips, annotations, cropped and absent detail exercise isolation and visible-only fallback. |
| AC-008 | Page verifier overlays, `mark_proposals`, extraction request checks, Tester pixel and correction comparisons | Supported. Both sheets and clean page are available. The scan's low heading and short table were identified and corrected on indexes 2 and 7. |
| AC-009 | Same design, `test_overlays.py`, turned-page and extraction image pricing cases | Supported. Reference, invalid bounds, collision and overlap cases, grid alignment and no sheet or charge when disabled. |
| AC-010 | A reading that crosses cells, `resolve_readings`, styled and text-only answers, `test_readings.py` | Supported. Ordered slices can revisit a cell. Missing, single-cell or overlapping sequences cannot replace the grid. Ordinary adjacent answers stay independent. |
| AC-011 | Same section, `chains._readings`, `checked_reading`, `_reading_string`, chain and quote tests, DEV-012 and E | Supported. The baseline join is row 12. The new join is row 13, still page 1 item `p0001-002` row 7. Five pieces retain cells 1,2,1,2,2. Tester observed one ordered quote excluding the unchecked option, with both states. |
| AC-012 | Shared evidence, `assembling/evidence.py`, pack, window and reviewer inputs, joined-table test and E | Supported. Five page 59 cells have 2,3,3,2,2 linked figures. Tester traced independent records, pages and citations. All 69 figure supports and 12 associations remain distinct. |
| AC-013 | Window ownership and citations, `local_places`, merge and retry validation, exclusion, conflict and span tests | Supported. Linked pictures follow placed tables once. Broken, conflicting and excluded edges are distinguished. Unseen places cannot be credited. |
| AC-014 | Shared evidence, outline decisions, pack and window serializers, Tester's saved window reconstruction | Supported. `u-p0056-001` keeps its omission reason. A title can still use the heading without implying section membership. |
| AC-015 | Same section, container parents, pack and projection checks, reconstructed pages 55–56 | Supported. `u-p0056-002` retains direct box `c-p0055-c01` and section heading `u-p0055-017` in child `c-p0055-c03`. |
| AC-016 | Same section, field serialization, equal-label radio and checkbox test, saved `get_photo_p7` | Supported. The five types survive into both request families and reviews. Tester confirmed both signatures on index 6 without widgets. |
| AC-017 | Shared evidence, printed-text, enum, place and ordering checks, supplied and edited schema tests | Supported for metadata separation and preserving explicit schemas and edits on the same PDF. |
| AC-017 | Reuse and publication, proposal selection across documents, A | **F-001**. An untouched generated schema can become a spurious edit. |
| AC-018 | Support and coverage, direct vs inherited sources, merge contributors and explicit fragments, Tester replay and DEV-017 | Supported for the 17 mark states in the three affected rows and individual removal, including false values. **F-003** limits scalar record attribution. |
| AC-019 | Same section, per-component inventory, figure, link, checked and blank cases in replay and DEV-017 | Supported. All 60 cited description-only pictures get independent support. Removing support exposes the omission, as does an unrepresented state. Empty cells carry no obligation. |
| AC-020 | Same section, leaf traversal, parent and partial quotes, equal-value and split contributor cases, C | **F-003**. Partial quotes, mark gaps, deliberate exclusions and placement reasons survive. A shorter number can be hidden by a longer one. |
| AC-021 | Same section, `coverage_sections`, issue construction, load, CLI, escaped HTML tests and DEV-017 | Supported for consistent presentation and no coverage retry. F-003 occurs before all these consumers, so they agree on an incomplete result. |
| AC-022 | Providers and prices, `pyproject.toml`, lock, installed packages and Tester's lock check | Supported. Both minimums resolve exactly. Model profiles and default prices come from upstream. |
| AC-023 | Same section, ledger model and upload tests, projection output and streaming cases, DEV-018 mixed matrix | Supported offline. Seven steps, step overrides and verifiers across Claude, Astra and Gemini, native vs prompted formats, free-form strictness, upload and fallback, effort, streaming and cache boundaries. |
| AC-024 | Same section, pricing implementation and tier tests, Astra response assertions, E | Supported. Requested estimates and returned-model spend use distinct inputs. The whole-request switch at 272000/272001, cache deductions, source and absence of unknown warnings agree. |
| AC-025 | Same section, ledger, budget, retry, CLI and report tests, DEV-005 closed stream, E | Supported. Explicit zero, unknown subtotal, partial cumulative usage and one ledger line per response are distinct. Saved step, run and folder reconciliation is consistent with per-line rounding. |
| AC-026 | Same section, Tester's independent calculation, E | Supported. Exact per-request agreement across 14 rows, step subtotals and total. Historical prices unchanged. |
| AC-027 | Planning and spending, estimate and concurrency tests, DEV-006 and DEV-018, B and F | Supported for cost controls. Early allowances, actual request evidence, marked views, cold writes, shared reads, pending reviewers, retries, prior spend, holds, CLI refusal and Python allowance are addressed. F-001 can change which schema work is planned. |
| AC-028 | Reuse and publication, API load tests, run and verifier switches, DEV-018, A and B | **F-001, F-002**. Warm reuse, changed page checks, standalone calls and saved answers have positive evidence. Cross-PDF proposal identity and current results after an early translation stop fail. |
| AC-029 | Decisions and corrections, measurement, strict failure, retry, retained-answer and correction tests | Supported for decision rules. Hints alone do not demand a retry. Unusable results, repeated failures and rejected corrections preserve the specified outcomes. F-004 affects which hints may be seen. |
| AC-030 | Same section, chain, heading, caption, styled and unstyled, translation and citation tests, four saved values | Supported for joins, ordering, both title conventions, styles, fills and whole-text variants. F-002 concerns publication when changing a variant. |
| AC-031 | Same section, change comparison including version declarations, API and language tests | Supported. PDF-only use and model decisions remain. No compatibility shim or migration for replaced forms found. Version values and comments retained. |
| AC-032 | Technical criteria, Tester's four replays, hint retention, DEV-018, E and F | Supported offline. Same saved answers distinguish deterministic changes. Cost and cache comparisons are estimates with verification toggled. No controlled claim about improved model accuracy. |
| AC-033 | Technical criteria, tests and CI configuration, Tester's platform, lint, build and smoke evidence, local rerun | Supported for the exercised paths. 3.13 and 3.14 suites, async and sync APIs, CLI and Windows installation have recorded results. The four new cases need reassessment. |
| AC-034 | Technical criteria, approval record Q1–Q5, selected and complete runs, reports, E | Supported. Tester checked source pages, requested and actual verification, outstanding issues and costs. The full `imnci` run reused a verified survey and page 60 with verification then off. All other providers stayed offline for acceptance. |
| AC-035 | Acceptance coverage, no architecture change | **Pending Documenter**. See later dependency below. |

## Checks and Results

At repository root, `node .standards/bin/check.mjs` passed (exit 0) before
review. Git history, status and the comparison above establish the inputs.

The following diagnostics ran at the repository root on the same checkout,
macOS, Python 3.13.9 in `.venv`, PyMuPDF 2.1, pydantic-ai-slim 2.82.0 and
genai-prices 0.4.0. These checks supplement Tester's formal evidence.

- `.venv/bin/python -B -m pytest -q -n 4 -p no:cacheprovider -m 'not costs-money' --tb=short --disable-warnings tests` passed 689 tests, 34 warnings, exit 0. The autouse fixture
  isolates outputs, keys and provider endpoints. This establishes regression
  results for exercised cases, including the corrections after initial testing.
- Check A used only the local stand-ins. Exit 0, `proposed` then `edited`,
  schema equality true. A preliminary run with an invalid mock item kind
  `body` instead of `text` stopped at extraction (exit 1) and supplied no
  schema evidence.

```sh
.venv/bin/python -B -c 'import socket, pytest, pydelity
from contextlib import ExitStack, contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from tests import conftest as b
from tests.pydelity import conftest as d
with ExitStack() as s:
    temp=Path(s.enter_context(TemporaryDirectory()))
    p=s.enter_context(pytest.MonkeyPatch.context())
    original=socket.socket.connect
    def local(sock,addr):
        if not isinstance(addr,tuple) or addr[0] not in ("127.0.0.1","::1"):
            raise RuntimeError("No external network")
        return original(sock,addr)
    p.setattr(socket.socket,"connect",local)
    s.enter_context(contextmanager(b._no_provider_access.__wrapped__)(p,temp))
    start=s.enter_context(contextmanager(b.mock_providers.__wrapped__)(p))
    name="irs_form_1040a_1965_scan.pdf"
    scan=b.pdf_path.__wrapped__()(name)
    canned=b.canned_answers.__wrapped__()(name)
    mock=start(**canned)
    first=pydelity.run(scan,output_dir="out",pause=False)
    print("first",first.schema_notes.schema_source)
    second=b.blank_pdf.__wrapped__()(1)
    body=d.page_item.__wrapped__()("text",text="Different document")
    new=start(answers=[b.survey_answer.__wrapped__()()],page_answers={0:{"extractor":d.page_answer.__wrapped__()(body)}})
    result=pydelity.run(second,output_dir="out",pause=False,schema_only=True)
    print("new",result.schema_notes.schema_source,result.schema_notes.domain_schema==first.schema_notes.domain_schema,[e.agent for e in result.ledger if e.run_id==result.record.run_id])'
```

Check B used the same command and temporary stand-ins as check A through
`first=pydelity.run(...)` inclusive, replacing all subsequent Python lines with
the following. Exit 0. The budget guard warned that $0.24 was already spent.
The printed result was `stopped es fr True True`.

```python
    fr=pydelity.run(scan,output_dir="out",pause=False,translate_to="fr")
    try:
        pydelity.run(scan,output_dir="out",pause=False,translate_to="es",max_cost="0.01")
    except pydelity.BudgetExceededError:
        saved=pydelity.load("out")
        print(saved.record.status,saved.record.settings["translate_to"],saved.document.translation.inputs.translate_to,saved.domain==fr.domain,saved.domain_coverage==fr.domain_coverage)
```

A second run with the same prefix replaced the suffix with the following.
Exit 0. A $0.25 cap above the $0.24 already spent stopped at translation.
It printed the same first line, then `completed translation fr True`
and `completed es` after resuming. This isolates the stale interval.

```python
    fr=pydelity.run(scan,output_dir="out",pause=False,translate_to="fr")
    try:
        pydelity.run(scan,output_dir="out",pause=False,translate_to="es",max_cost="0.25")
    except pydelity.BudgetExceededError:
        saved=pydelity.load("out")
        print(saved.record.status,saved.record.settings["translate_to"],saved.document.translation.inputs.translate_to,saved.domain==fr.domain,saved.domain_coverage==fr.domain_coverage)
        print(fr.record.status,saved.record.steps[-1].name,saved.domain.translation_language,saved.domain_coverage is not None)
        es=pydelity.run(scan,output_dir="out",pause=False,translate_to="es")
        print(es.record.status,pydelity.load("out").domain.translation_language)
```

Check C isolated an ordinary leaf in a projection window. All three inputs
passed projection checks. Exit 0. For `10 100`, the support for `/amount`
spanned [0,6) with no gap. For `20 100` it spanned [3,6) with [0,2)
missing. For `100` it spanned [0,3) with no gap.

```sh
.venv/bin/python -B -c 'from pydelity.projecting.places import Place,Window
from pydelity.assembling.schemas import Text
from pydelity.projecting.merging import merge_answers
from pydelity.projecting.validators import run_projection_checks
from pydelity.projecting.support import unsupported
schema={"type":"object","properties":{"amount":{"type":"integer"}},"required":["amount"],"additionalProperties":False}
for text in ("10 100","20 100","100"):
    t=Text(language=None,text=text,styles=[],plain=None,plain_styles=[],translation=None,translation_styles=[],translation_plain=None,translation_plain_styles=[])
    p=Place(furniture=False,holders=(),id="u/r0/c0",lines=(t.text,),pages=(0,),position=(0,1,0,0),texts=(t,),within=("u","u/r0"))
    w=Window(chars=len(text),chunk=1,chunks=1,context=(),id="w",nodes={},shared_headings=(),units=("u",))
    kw=dict(markers=(),places={p.id:p},schema=schema)
    value={"$cites":[p.id],"amount":100}
    checks=run_projection_checks(value,window=w,**kw)
    m=merge_answers([(w,value)],styles=False,**kw)
    print(text,{k:v for k,v in checks.items() if v},m.value,[(s.pointer,s.start,s.end) for s in m.support],[(g.start,g.end) for g in unsupported(p,support=m.support)])'
```

Check D used a synthetic one-page PDF and the ordinary page context with
the measured quality. Exit 0. Identical rasters at 1×, 2× and 4×, quality
`good`, spelling guide `["00000"]`. Both the extractor and verifier user
messages included it. The initial filter-only and guide-only versions also
exited 0 and agreed. No requests sent.

```sh
.venv/bin/python -B -c 'import pymupdf as m
from tests.pydelity.extracting.conftest import page_context
from pydelity.surveying.probe import _page
from pydelity.extracting.text_layer import guide_lines,read_page_text
from pydelity.extracting.prompts import extract_page,verify_page
from pydelity.extracting.schemas import PageAnswer
doc=m.open()
p=doc.new_page(width=200,height=160)
for i in range(5):
    p.draw_circle((30+(i+.5)*m.get_text_length("0",fontsize=24),71.5),1,color=(0,0,0),fill=(0,0,0))
render=lambda:[p.get_pixmap(matrix=m.Matrix(z,z)).samples for z in (1,2,4)]
before=render()
p.insert_text((30,80),"00000",fontsize=24,color=(1,1,1))
doc=m.open(stream=doc.tobytes(),filetype="pdf")
p=doc[0]
facts,_=_page(index=0,label_style=None,page=p)
ctx=page_context.__wrapped__()(width_pt=200,height_pt=160,text_quality=facts.text.quality)
guide=guide_lines(read_page_text(doc,context=ctx),context=ctx)
answer=PageAnswer(column_order=None,containers=[],items=[])
a=extract_page(ctx,guide=guide)
b=verify_page(ctx,answer=answer,differences={},failures={},guide=guide)
print(before==render(),facts.text.quality,guide,["00000" in q.user_message for q in (a,b)])'
```

Check E read the four saved comparisons and the completed acceptance
indexes. Exit 0. Amounts use the design's USD Standard short tier with
30-minute writes. All 14 Astra rows matched independently in both pricing
paths. The historical ledger `7ecec2d0e234e915` still has null prices.
Survey 0.183210, extraction 0.758501, breaks 0.422102, assembly 0.403858,
schema 0.232280 and projection 0.189250 total **2.189201** after line
rounding. An initial check of acceptance totals converted a binary float
directly to Decimal and failed (exit 1). Converting the recorded decimal
representation reproduced both sums exactly.

| Baseline folder | PDF digest | run.json | domain.json |
| --- | --- | --- | --- |
| handwritten | 3ccebc38365d | 2d5fcc58e246 | e62ae2ae99d4 |
| handwritten_indic_astra | a518eea1cb7e | 9229678a8310 | 0cb3f2205d68 |
| imnci | 5e02f4480c74 | a005818234cc | 78835eb30084 |
| get_photo | f1ec425e569a | 8d5f4371e038 | 782b154b2d93 |

All indexed hashes matched. All ledger entries named Claude Opus 5.5 and had
prices. The difference between run and folder includes the earlier selected
page runs. Each current coverage file listed zero gaps. F-003 limits the
conclusion one can draw from that count.

| Acceptance folder | current.json | root cost.jsonl | Rows | Run / folder USD | Verify setting | Issues |
| --- | --- | --- | ---: | --- | --- | ---: |
| handwritten_ro | a3795df7bd419eeb | cf288e2df1bb5d71 | 59 | 10.902039 / 10.902039 | on | 23 |
| imnci_p60 | 6bff5525d1f08e3a | c3164c53bf6adf07 | 237 | 37.618836 / 40.795791 | off | 374 |
| get_photo_p7 | a330a7820a17df51 | 1dfcbe93bee3397c | 57 | 6.622497 / 7.368099 | on | 5 |

```sh
.venv/bin/python -B -c 'from pathlib import Path
from decimal import Decimal
from collections import Counter
import json,hashlib
from pydelity.costs.pricing import price_usage,price_response
from pydantic_ai.messages import ModelResponse
from pydantic_ai.usage import RequestUsage
root=Path("pydelity-output")
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ledger=root/"handwritten_indic_astra/cost.jsonl"
totals=Counter()
for x in map(json.loads,ledger.read_text().splitlines()):
    u={k:x[k] for k in ("input_tokens","output_tokens","cache_read_tokens","cache_write_tokens")}
    model="openai:"+x["model"]
    a,b,c,d=(u[k] for k in u)
    assert a<=272000 and x["cost_usd"] is None
    amount=((a-c-d)*8+c*Decimal("0.40")+d*10+b*40)/1000000
    r=ModelResponse(parts=[],usage=RequestUsage(**u),model_name=x["response_model"],provider_name="openai")
    assert price_response(model=model,overrides={},response=r)[0]==price_usage(model=model,overrides={},**u)==amount
    totals[x["step"]]+=amount.quantize(Decimal("0.000001"))
print("astra",len(ledger.read_text().splitlines()),totals,totals.total(),sha(ledger)[:16])
for n in ("handwritten","handwritten_indic_astra","imnci","get_photo"):
    p=root/n
    f=Path("data")/(n.removesuffix("_astra")+".pdf")
    assert sha(f)==json.loads((p/"run.json").read_text())["pdf"]["sha256"]
    print(n,sha(f)[:12],sha(p/"run.json")[:12],sha(p/"domain.json")[:12])
for name in ("handwritten_ro","imnci_p60","get_photo_p7"):
    folder=root/"acceptance"/name
    p=folder if not name.endswith("_ro") else next((folder/"recovered").iterdir())
    read=lambda file:json.loads((p/file).read_text())
    r=read("run.json")
    l=list(map(json.loads,(folder/"cost.jsonl").read_text().splitlines()))
    index=read("current.json")
    assert all("sha256:"+sha(p/path)==entry["sha256"] for path,entry in index["outputs"].items())
    assert set(x["model"] for x in l)=={"claude-opus-5-5"}
    assert all(x["cost_usd"] is not None for x in l)
    total=sum(Decimal(str(x["cost_usd"])) for x in l)
    cost=sum(Decimal(str(x["cost_usd"])) for x in l if x["run_id"]==r["run_id"])
    assert Decimal(str(r["cost"]["run_usd"]))==cost and Decimal(str(r["cost"]["output_folder_usd"]))==total
    print(name,sha(p/"current.json")[:16],sha(folder/"cost.jsonl")[:16],len(l),cost,total,r["status"],r["settings"]["verify"],len(r["review"]))
    c=read("domain_coverage.json")
    print("support",Counter(x["component"] for x in c["support"]),"gaps",sum(len(s["places"]) for s in c["sections"]))
    if name=="handwritten_ro":
        unit=next(u for u in read("document.json")["units"] if u["id"]=="u-p0000-011")
        parts=unit["table"]["readings"][0]["pieces"]
        print([(t["row"],t["cell"],t["source"]["page_index"],t["source"]["item"],t["source"]["row"]) for t in parts])
    if name=="imnci_p60":
        print(Counter(x["cell"] for x in c["support"] if x["component"]=="figure_link"))'
```

Check F compared fresh estimates for all four PDFs with one model and
recovery off, sockets blocked. Exit 0, no outputs written. Input, cache
writes and output are extraction tokens for one expected attempt. There
are no assumed extraction reads. The amount and request limit cover the
whole run including later agents. Only the limit counts retries. These
are projections, independent of historical provider choice or actual
cache hits.

| PDF | Verification off → on, inputs | Writes | Outputs | Total USD | Request limit |
| --- | ---: | ---: | ---: | ---: | ---: |
| handwritten | 400750 → 978330 | 400750 → 852730 | 41040 → 71040 | 14.11 → 29.59 | 114 → 282 |
| handwritten_indic | 145948 → 362829 | 145948 → 312589 | 16617 → 28617 | 6.00 → 12.66 | 51 → 120 |
| imnci | 4006931 → 9751068 | 4006931 → 8570428 | 460780 → 742780 | 157.68 → 326.50 | 1089 → 2736 |
| get_photo | 358248 → 875607 | 358248 → 762567 | 36900 → 63900 | 12.72 → 26.67 | 102 → 252 |

The old unverified extraction ledgers, in the same order, include 59144,
5736, 903090 and 87057 read tokens. They are observations with differing
inputs, models and retries. The paired forecasts isolate the setting.

```sh
.venv/bin/python -B -c 'from pathlib import Path
import json,socket,sys,pydelity
from pydelity.costs import budget
def blocked(*args,**kw):
    raise RuntimeError("No network")
socket.socket.connect=blocked
original=budget.price_usage
def price(**kw):
    if sys._getframe(2).f_code.co_name=="estimate_extraction":
        rows.append(kw)
    return original(**kw)
budget.price_usage=price
out=Path("pydelity-output/reviewer-estimate-ae66464c")
assert not out.exists()
keys=["input_tokens","cache_read_tokens","cache_write_tokens","output_tokens"]
for n in ("handwritten","handwritten_indic_astra","imnci","get_photo"):
    p=Path("pydelity-output")/n
    pdf=Path("data")/(n.removesuffix("_astra")+".pdf")
    r=json.loads((p/"run.json").read_text())
    saved=[x for x in map(json.loads,(p/"cost.jsonl").read_text().splitlines()) if x["run_id"]==r["run_id"] and x["step"]=="extraction"]
    counts=lambda lines:[sum(x[k] for x in lines) for k in keys]
    print(n,"prior",len(saved),counts(saved))
    for verify in (False,True):
        rows=[]
        e=pydelity.estimate(pdf,output_dir=out,model="openai:gpt-6.3-astra",recover_obscured=False,verify=verify,pause=False)
        print(verify,len(rows),counts(rows),e.expected_usd,sum(s.requests_max for s in e.steps))
assert not out.exists()'
```

## Findings

### F-001 — A changed PDF inherits the previous PDF's generated schema

`Severity`: `P1` `Status`: `OPEN` `Owner`: `Developer` `FailureType`: `IMPLEMENTATION`

- AC-017, AC-028, design § Reuse and publication. At `24617c7`,
  `pipeline/current.py:494–499,678–684` drops the prior index on a PDF
  change. `proposing/domain_schema.py:803–818,1521–1537` still reads
  `schema_proposed.json` but can no longer see the saved proposal for comparison.
  `pipeline/runner.py:4597` makes this decision before the new run.
- In check A the first run proposed a schema for a two-page form. With no
  edits, a different one-page PDF in the same folder received that identical
  schema as `edited`. Its ledger showed a mapper and no proposer. The warning
  said the previous results would be replaced.
- Replacing a PDF at the same path or reusing an explicit folder can force the
  new document into an unrelated structure and send the previous schema to
  the new run's provider. The existing other-PDF warning test stops before
  schema selection can demonstrate this.
- Preserve enough provenance to recognize unchanged machine proposals across
  a digest change, including an intervening pause or standalone call. Propose
  afresh for the new PDF while preserving genuine user edits and explicit
  schemas. Keep permission boundaries intact.

### F-002 — A stopped language change still publishes the old translation

`Severity`: `P1` `Status`: `OPEN` `Owner`: `Developer` `FailureType`: `IMPLEMENTATION`

- AC-028, design § Reuse and publication. At `24617c7`,
  `src/pydelity/pipeline/runner.py:3970–3994` clears the in-memory document
  for a new translation. Lines 1086–1109 wait until after model setup and
  permission to spend to withdraw the saved one. Lines 2295–2300 load it and
  its dependents from the still-current index.
- Check B completed French, then selected Spanish and stopped on the cost
  limit. The loaded record identified a stopped Spanish run. Its public
  document and domain still specified French, with unchanged coverage.
  A caller can unknowingly consume the earlier language.
  Keeping previous files for resume is valid. The defect is their exposure
  through the current result.
- Withdraw the affected published document and dependent outputs as soon as
  a different translation is required, before setup, confirmation or budget
  checks can end the step. Preserve independently reusable answers. Check a
  stop, a failure and a subsequent successful resume.

### F-003 — A single number can count for two different amounts in a cell

`Severity`: `P1` `Status`: `OPEN` `Owner`: `Developer` `FailureType`: `IMPLEMENTATION`

- AC-018, AC-020, design § Support and coverage. At `24617c7`,
  `src/pydelity/projecting/support.py:467–487,513–538` counts substring matches
  independently for each word against one normalized scalar. The same digits
  can satisfy different words. `merging.py:1922–1941` uses those ranges to
  decide whether a gap exists.
- In check C the only emitted amount was 100. A cited cell containing
  `10 100` received support for *both* values. Changing only the first
  amount to 20 correctly exposed the missing range. The projection checks
  accepted both. Users get no indication in coverage or review that 10 is
  missing. Existing quote and equal-contributor cases exercise different paths.
- Keep source word boundaries and require independent evidence for each
  credited range. Do not spend the same occurrence twice or credit ambiguous
  ranges. Retain valid normalized matches, explicit attributions and split
  quotes. The first cell must remain partly cited.

### F-004 — Invisible text enters both ordinary page prompts with recovery off

`Severity`: `P1` `Status`: `OPEN` `Owner`: `Developer` `FailureType`: `IMPLEMENTATION`

- AC-005, design § What reaches a page request. At `24617c7`,
  `src/pydelity/utils/visibility.py:178–184,255–281,299–312` accepts any
  contrast in a glyph's bounding box. Earlier unrelated ink in the box
  qualifies even if the glyph itself leaves the displayed page unchanged.
  `extracting/text_layer.py:816–819,849–858` emits the stored line and
  `extracting/llm.py:340,414` includes it in both requests.
- Check D put five white digits on white paper with a small black dot in
  each opening. The visible samples were identical before and after. Both
  ordinary user messages contained the digits. Blank-background and later
  cover tests do not detect this. No recovered view, PDF upload or provider
  access was involved.
- An extractor can receive concealed characters via a generated hint even
  where only a page image should have shown the dots. The separate whole-PDF
  disclosure does not cover this path. No real disclosure was observed.
- Require evidence of the glyph's own visible paint. Drop uncertain spans
  from hints, comparisons and corrections consistently. Keep genuine visible
  text, including the existing multilingual and rotation cases. Recheck
  reuse of facts and pages made with the old filter.

## Questions, Limitations, and Later Dependencies

- No blocking user question or separate recovery obligation. I found no
  contradictory scope or design decision. The four failures oppose explicit
  requirements. Tester's positive cases remain useful for their inputs but
  cannot establish the broader claims on AC-005, AC-017, AC-018, AC-020 and
  AC-028. Tester owns formal verification of the corrected behavior.
- The current Python 3.13 rerun, matching inputs and Tester's recorded CI at
  `70ff076` support the assessed platforms. I did not repeat Windows, 3.14,
  the build, the generated reference check or CI. I used the existing
  authorized evidence for legibility and model decisions. No new disclosure
  or paid reproduction was needed to establish these failures.
- Lower-impact limits from testing remain. Conservative filtering can drop
  overlapping and faint text or change small-caps hints. Extra paint checks
  take time and supplemental views can include rule crossings. These do
  not establish missing final content. The badge moved from 95% to 94%
  with no coverage threshold in this contract. The 374 recorded issues on
  `imnci` warrant inspection. Different runs do not isolate a causal effect
  of disabling review. Prices are estimates or recorded spend as indicated,
  with no claim about invoices or actual cache hits on a future run.
- **AC-035, Documenter.** After implementation review passes, provide checked
  clean-install instructions, examples and reference for CLI, configuration
  and Python. Cover ordinary PDF upload, authorized recovery and downstream
  disclosures, stored results, citations and gaps, estimates, resume, refresh
  and loss of edited schemas on deliberate overwrite. The generated reference
  updates do not establish this later outcome.

## Progress and Conclusion

**Blocked before documentation.** All 35 conditions and linked technical
criteria were assessed. Rechecked HEAD, the working tree and input hashes
before handoff. The only new file was this report. The four open findings
are implementation defects. A new PDF can inherit the wrong schema, a
stopped translation can expose the prior language, an omitted value can
appear covered and invisible text can reach ordinary model requests.

Developer owns F-001 through F-004. Preserve the regression cases above,
including the successful resume and visible-text controls. On return, check
current full implementation and testing evidence, reconcile changed inputs,
repeat A–D on the fixes and reassess all affected results before closing
any finding. No application code, tests or documentation were edited here.
