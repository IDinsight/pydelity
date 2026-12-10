"""The schema version of each file pydelity writes, as ``"MAJOR.MINOR"``.

A change that only adds fields raises the minor version. A change that removes,
renames or redefines a field raises the major version.
"""

# Each answer file in ``assembly/``: one model answer assembly kept, with its checks.
ASSEMBLY_ANSWER_SCHEMA_VERSION = "1.0"

# ``page_breaks/<NNNN>-<NNNN>.json``: one page break's verdict, its checks and hints.
BREAK_SCHEMA_VERSION = "1.0"

# ``document.json``: the whole PDF as one document in reading order.
DOCUMENT_SCHEMA_VERSION = "1.0"

# ``domain_coverage.json``: the document's content that ``domain.json`` leaves
# uncited, the answers sent back for a verbatim string, and merge conflicts.
DOMAIN_COVERAGE_SCHEMA_VERSION = "1.0"

# ``domain.json``: the domain schema filled with the document's content, with
# citations.
DOMAIN_SCHEMA_VERSION = "1.0"

# ``pdf_facts.json``: the measured facts and their summary.
FACTS_SCHEMA_VERSION = "1.0"

# Each line of ``cost.jsonl``: one model request and its cost.
LEDGER_SCHEMA_VERSION = "1.0"

# ``report/manifest.json``: the rendered page images.
MANIFEST_SCHEMA_VERSION = "1.0"

# ``pages/<NNNN>.json``: one page's extracted items and their checks.
PAGE_SCHEMA_VERSION = "1.0"

# Each answer file in ``projection/``: one model answer projection kept for a window,
# with its checks.
PROJECTION_ANSWER_SCHEMA_VERSION = "1.0"

# ``run.json``: one run on one PDF.
RUN_SCHEMA_VERSION = "1.0"

# Each answer file in ``schema/``: one model answer the domain schema kept, with its
# checks.
SCHEMA_ANSWER_SCHEMA_VERSION = "1.0"

# ``schema_notes.json``: the domain schema in use and where each section of the
# document's outline goes in it.
SCHEMA_NOTES_SCHEMA_VERSION = "1.0"

# ``pdf_survey.json``: the checked survey of one PDF.
SURVEY_SCHEMA_VERSION = "1.0"

# Each answer file in ``translation/``: one model answer translation kept, with its
# checks.
TRANSLATION_ANSWER_SCHEMA_VERSION = "1.0"

# ``uploads.json``: the PDF's uploads to each provider.
UPLOADS_SCHEMA_VERSION = "1.0"
