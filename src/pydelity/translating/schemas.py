"""Translation's model answers and what they are made from.

A batch of translations (`TranslationAnswer`) gives each text sent its translation by a
local ID. Like the other steps' answers, it uses only strings, lists and objects, with
no patterns or bounds, so it fits every provider's structured output. Each accepted
answer is saved in ``translation/`` as a `TranslationAnswerFile`, with the verifier's
review when translation's verifier is on (`TranslationVerifierVerdict`). With the
``styles`` setting off, the translator answers with `TextOnlyTranslationAnswer`, whose
JSON schema has no style field. The plain versions of translations are saved there
too, as `pydelity.assembling.schemas.PlainAnswerFile`s.
The translations themselves, and how they were made, are in ``document.json``
(`pydelity.assembling.schemas.DocumentFile`).

Output models accept fields they do not know, so a file written by a newer pydelity
with the same major ``schema_version`` still loads.
"""

# Standard Library
from datetime import datetime
from typing import ClassVar, Literal

# Third Party Library
from pydantic import BaseModel, ConfigDict

# Package Library
from pydelity.assembling.schemas import (
    AnswerVerdict,
    AnswerVerification,
    PlainSent,
    TranslationCheckResult,
    TranslationSettings,
    wording_outcomes,
)
from pydelity.styles import Hidden, StylePiece, described
from pydelity.utils.fingerprints import FileOrigin, RecordedOutcome, recorded_outcomes


class _Output(BaseModel):
    """Base for the models stored in output files."""

    model_config = ConfigDict(use_attribute_docstrings=True)


class TranslatedText(_Output):
    """One text's translation."""

    id: str
    """The text's ID, as the request lists it."""

    translation: str
    """The text in the language asked for, with its meaning, numbers and names kept."""

    translation_styles: list[StylePiece] | None
    """The styles of the translation, as pieces that join to it, giving its words the
    styles of the words they translate; null when no stretch of it is styled."""


class TranslationAnswer(_Output):
    """The translations of a batch of texts."""

    texts: list[TranslatedText]
    """One translation for each text listed, each text once."""


class TranslationBatchInputs(_Output):
    """What a batch of translations depends on."""

    instructions: str | None
    """``advanced.translation.instructions``."""

    model: str
    """The translation model, as ``<provider>:<model-id>``."""

    pdf_sha256: str
    """The PDF's SHA-256 hex digest."""

    prompt_version: int
    """The version of translation's prompts."""

    settings: TranslationSettings
    """The translation settings the answer depends on."""

    styles: bool
    """Whether the request sent the texts' styles and asked for the translations'
    styles, from the ``styles`` setting."""

    texts: list[PlainSent]
    """The texts sent, in the order the request lists them."""

    translate_to: str
    """The language translated into, as a BCP-47 tag."""


class TranslationVerifierVerdict(AnswerVerdict):
    """The verifier's verdict on a batch of translations."""

    corrected: TranslationAnswer | None
    """Every text's translation again with every problem fixed; null when the answer
    passed or cannot be corrected."""


class TranslationAnswerFile(_Output):
    """The contents of ``translation/translation-<16 hex digits>.json``."""

    answer: TranslationAnswer
    """The model's accepted answer."""

    answered_at: datetime
    """When the answer was accepted (UTC)."""

    attempts: int
    """How many answers the model gave: 1 plus the retries used."""

    checks: list[TranslationCheckResult]
    """The result of each check on the answer, in the order the checks run. An answer
    that still fails one is used, its failures are listed, and a text it gives no
    translation keeps none."""

    fingerprint: str
    """``sha256:`` fingerprint of ``inputs``."""

    inputs: TranslationBatchInputs
    """What the answer depends on."""

    kind: Literal["translation"]
    """What the answer is about."""

    pydelity_version: str
    """The pydelity version that wrote the file."""

    schema_version: str
    """The version of this file's schema, ``"MAJOR.MINOR"``."""

    verification: AnswerVerification[TranslationVerifierVerdict] | None
    """The verifier's review of the answer, or ``None`` when no verifier reviewed
    it."""

    @property
    def kept(self) -> TranslationAnswer:
        """The verifier's correction when it is used, else the answer."""

        verification = self.verification
        if verification is None or not verification.correction_applied:
            return self.answer
        return verification.verdict.corrected or self.answer

    def _outcomes(self, origin: FileOrigin) -> list[RecordedOutcome]:
        """List the translator's answer and then its review."""

        return wording_outcomes(self, agent="translator", origin=origin)


recorded_outcomes.register(TranslationAnswerFile, TranslationAnswerFile._outcomes)


# The text-only translation classes, which the translator and its verifier answer with
# while the ``styles`` setting is off. Their docstrings are the styled classes'
# docstrings, which their JSON schemas show the model.


class TextOnlyTranslatedText(TranslatedText):
    """One text's translation."""

    translation_styles: Hidden = None  # ty: ignore[incompatible-mutable-override]


class TextOnlyTranslationAnswer(TranslationAnswer):
    """The translations of a batch of texts."""

    saved_as: ClassVar[type[BaseModel]] = TranslationAnswer

    texts: list[TextOnlyTranslatedText] = described(  # ty: ignore[incompatible-attribute-override]
        TranslationAnswer, "texts"
    )


class TextOnlyTranslationVerifierVerdict(TranslationVerifierVerdict):
    """The verifier's verdict on a batch of translations."""

    saved_as: ClassVar[type[BaseModel]] = TranslationVerifierVerdict

    corrected: TextOnlyTranslationAnswer | None = described(  # ty: ignore[incompatible-mutable-override]
        TranslationVerifierVerdict, "corrected"
    )
