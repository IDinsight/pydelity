# Refactoring to revisit after testing

These three candidates came from the review of the ten implementation groups at
`65659db` on `tz6/evals`. Revisit them with the independent test results for the
PDF fidelity work. They are maintenance proposals. No behavior defect was
established by the code comparison alone.

During full verification, record the evidence or gaps for each area in the
verification report. Keep the existing scenario allocations. Route any
demonstrated defect to its owner during testing. Carry the proposals forward
separately for the user and Developer to consider after testing.

## Match each estimated price to its job

- **Check now.** Mix requests with different prices and saved answers that need
  only a review. Vary dispatch order and reuse one review. Independently check
  which costs remain after each send or reuse, when the spending warning appears
  and what the ledger records. Equal starting totals can conceal a mismatch.
- **Revisit first.** In `src/pydelity/costs/budget.py`, `_Grant._plan` pairs
  jobs with prices by position. Consider carrying each known job and its price
  together from planning through dispatch. Keep estimates for work that still
  depends on earlier results separate.

## Share batching across assembly and translation

- **Check now.** Mix repeated text, new text and saved batches awaiting review
  in plain text, translation and plain versions of translations. Verify the
  order of first use, one submission per missing key, one review per eligible
  saved batch and zero requests on an unchanged repeat.
- **Revisit.** Share the logic for grouping missing texts and scheduling saved
  reviews in `src/pydelity/assembling/wording.py`. Keep language filtering,
  source and target keys and request construction with the respective planners
  in `assembling/assembly.py` and `translating/translation.py`.

## Share review matching for outlines and schemas

- **Check now.** Exercise PDF and text fallback independently for the producer
  and reviewer. Hold the proposal fixed, then vary the findings shown to the
  reviewer or the proposal itself. Verify when the saved review still applies
  and which requests are needed on resume.
- **Revisit.** Compare `_matching_review` in `assembling/assembly.py` and
  `proposing/domain_schema.py` under `src/pydelity/`. Share the checks for the
  exact proposal and the request the reviewer saw in its own format. Keep each
  stage's prompt construction and correction validation local.
