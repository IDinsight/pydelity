"""pydelity: PDF to structured JSON, faithfully.

Importing pydelity does not read settings or environment variables, and does not log.
pydelity logs through loguru, with its messages disabled by default. Call
``loguru.logger.enable("pydelity")`` to see them. The ``pydelity`` command enables
them itself.
"""

# Standard Library
from importlib.metadata import version as _distribution_version

# Third Party Library
from loguru import logger as _logger

# Package Library
from pydelity.api import (
    aassemble,
    aestimate,
    aextract,
    ameasure,
    aproject,
    apropose_schema,
    arun,
    assemble,
    asurvey,
    atranslate,
    averify_breaks,
    estimate,
    extract,
    load,
    measure,
    project,
    propose_schema,
    run,
    survey,
    translate,
    verify_breaks,
)
from pydelity.assembling.schemas import DocumentFile
from pydelity.config.schemas import Config
from pydelity.costs.budget import SpendDeclinedError
from pydelity.costs.schemas import Accounting, AccountingSummary, CostEstimate
from pydelity.errors import (
    AssemblyError,
    BudgetExceededError,
    ConfigError,
    ExtractionError,
    MissingApiKeyError,
    OutputError,
    PageBreakError,
    PdfError,
    ProjectionError,
    ProviderError,
    PydelityError,
    PydelityWarning,
    SchemaError,
    SurveyError,
    TranslationError,
)
from pydelity.extracting.schemas import PageFile
from pydelity.pipeline.schemas import RunRecord, RunResult
from pydelity.projecting.schemas import DomainCoverageFile, DomainFile
from pydelity.proposing.schemas import SchemaNotesFile
from pydelity.surveying.schemas import PdfFacts, PdfSurvey
from pydelity.verifying.schemas import BreakFile

__all__ = [
    "Accounting",
    "AccountingSummary",
    "AssemblyError",
    "BreakFile",
    "BudgetExceededError",
    "Config",
    "ConfigError",
    "CostEstimate",
    "DocumentFile",
    "DomainCoverageFile",
    "DomainFile",
    "ExtractionError",
    "MissingApiKeyError",
    "OutputError",
    "PageBreakError",
    "PageFile",
    "PdfError",
    "PdfFacts",
    "PdfSurvey",
    "ProjectionError",
    "ProviderError",
    "PydelityError",
    "PydelityWarning",
    "RunRecord",
    "RunResult",
    "SchemaError",
    "SchemaNotesFile",
    "SpendDeclinedError",
    "SurveyError",
    "TranslationError",
    "__version__",
    "aassemble",
    "aestimate",
    "aextract",
    "ameasure",
    "aproject",
    "apropose_schema",
    "arun",
    "assemble",
    "asurvey",
    "atranslate",
    "averify_breaks",
    "estimate",
    "extract",
    "load",
    "measure",
    "project",
    "propose_schema",
    "run",
    "survey",
    "translate",
    "verify_breaks",
]

__version__ = _distribution_version("pydelity")

# Keep pydelity's log messages off until the caller enables them.
_logger.disable("pydelity")
