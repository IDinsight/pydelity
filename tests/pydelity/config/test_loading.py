"""Tests for settings: config files, precedence, validation and the example files."""

# Standard Library
import json
import shutil

from collections.abc import Callable
from decimal import Decimal
from pathlib import Path

# Third Party Library
import pytest
import yaml

from pydantic import BaseModel

# Package Library
import pydelity

from pydelity.config.loading import resolve_config
from pydelity.config.schemas import (
    AdvancedConfig,
    Config,
    ExtractionConfig,
    ModelPrices,
    SchemaConfig,
    SurveyConfig,
    UploadsConfig,
)
from pydelity.errors import ConfigError
from pydelity.surveying.facts import facts_fingerprint
from pydelity.surveying.schemas import Facts, PdfFacts, PdfIdentity
from pydelity.surveying.survey import survey_fingerprint, survey_inputs
from tests.fixtures.mock_providers import MockProviders

# The repo's root folder, three levels above this file's folder.
_REPO_ROOT = Path(__file__).absolute().parents[3]

# The example config files users copy.
_EXAMPLES = (
    _REPO_ROOT / "examples" / "config.json",
    _REPO_ROOT / "examples" / "config.yaml",
)


def _field_names(model: type[BaseModel]) -> set[str]:
    """Return the setting names a settings model accepts.

    Parameters
    ----------
    model
        The settings model.

    Returns
    -------
    set[str]
        Its field names.
    """

    return set(model.model_fields)


def _read_example(path: Path) -> dict:
    """Read an example config file as plain data.

    Parameters
    ----------
    path
        The JSON or YAML file.

    Returns
    -------
    dict
        Its settings, as written.
    """

    text = path.read_text(encoding="utf-8")
    return json.loads(text) if path.suffix == ".json" else yaml.safe_load(text)


def test_a_missing_schema_file_is_a_settings_error_before_any_request(
    pdf_path: Callable[[str], Path],
) -> None:
    """A ``schema`` naming no file is named in the settings error."""

    with pytest.raises(ConfigError, match="schema") as raised:
        resolve_config(pdf=pdf_path("irs_form_w9.pdf"), settings={"schema": "no.json"})

    assert "no.json" in str(raised.value)


@pytest.mark.parametrize(("source", "value"), [("keyword", -1), ("file", 3)])
def test_a_neighbor_pages_outside_0_to_2_is_a_settings_error_before_any_request(  # noqa: PLR0913, PLR0917 - fixtures and parameters
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    source: str,
    survey_answer: Callable[..., dict],
    tmp_path: Path,
    value: int,
) -> None:
    """``advanced.extraction.neighbor_pages`` below 0 or above 2 is a settings error.

    The error names the setting, and nothing is sent or written.
    """

    mock = mock_providers(answers=[survey_answer()])
    config_file = tmp_path / "run.yaml"
    config_file.write_text(
        f"advanced:\n  extraction:\n    neighbor_pages: {value}\n", encoding="utf-8"
    )
    pdf = pdf_path("irs_form_w9.pdf")
    advanced = {"extraction": {"neighbor_pages": value}}
    start = {
        "file": lambda: pydelity.extract(pdf, config=config_file, output_dir="out"),
        "keyword": lambda: pydelity.extract(pdf, advanced=advanced, output_dir="out"),
    }[source]

    with pytest.raises(ConfigError) as raised:
        start()

    lines = str(raised.value).splitlines()
    assert lines[0] == "1 invalid setting:"
    assert lines[1].startswith("- advanced.extraction.neighbor_pages: ")
    assert len(lines) == 2
    assert mock.requests == []
    assert not Path("out").exists()


@pytest.mark.parametrize(
    ("settings", "expected"),
    [
        (
            {"advanced": {"assembly": {"verify": False}}, "verify": True},
            (True, True, True, False, True),
        ),
        (
            {"advanced": {"translation": {"verify": True}}},
            (False, False, False, False, True),
        ),
    ],
    ids=["assembly-off", "translation-on"],
)
def test_assembly_s_and_translation_s_verifiers_follow_verify_unless_set_alone(
    expected: tuple[bool, bool, bool, bool, bool],
    pdf_path: Callable[[str], Path],
    settings: dict[str, object],
) -> None:
    """Assembly's and translation's own ``verify`` turn only their verifier on or off.

    ``expected`` is whether the survey's, page extraction's, page-break
    verification's, assembly's and translation's verifiers run.
    """

    config = resolve_config(pdf=pdf_path("irs_form_w9.pdf"), settings=settings)

    assert (
        config.verify_survey,
        config.verify_extraction,
        config.verify_page_breaks,
        config.verify_assembly,
        config.verify_translation,
    ) == expected


def test_config_file_paths_resolve_against_its_folder_and_keywords_win(
    pdf_path: Callable[[str], Path], tmp_path: Path
) -> None:
    """A YAML file sets every top-level setting; relative paths are the file's.

    Each step's instructions and page extraction's own model sit under
    ``advanced``. A PDF and a model given as keywords win over the file's, and page
    extraction's own model wins over the global one.
    """

    folder = tmp_path / "settings"
    (folder / "docs").mkdir(parents=True)
    shutil.copy(pdf_path("irs_form_w9.pdf"), folder / "docs" / "form.pdf")
    config_file = folder / "run.yml"
    config_file.write_text(
        "\n".join(
            [
                "pdf: docs/form.pdf",
                "output_dir: results",
                "languages: [ar, EN_us]",
                "model: openai:gpt-6.2-astra",
                "max_cost: 2.50",
                "overwrite: true",
                "pages: 5, 1-3, 2",
                "pause: false",
                "advanced:",
                "  extraction:",
                "    concurrent_pages: 3",
                "    instructions: Read each page's fields.",
                "    model: anthropic:claude-sonnet-5-5",
                "  provider_retries: 4",
                "  survey:",
                "    effort: medium",
                "    instructions: Read the fields.",
            ]
        ),
        encoding="utf-8",
    )
    other_pdf = pdf_path("irs_pub1_arabic.pdf")

    from_file = resolve_config(config=config_file)
    overridden = resolve_config(
        config=config_file,
        pdf=other_pdf,
        settings={"model": "anthropic:claude-sonnet-5-5"},
    )

    assert from_file.pdf == folder / "docs" / "form.pdf"
    assert from_file.output_folder == folder / "results"
    assert from_file.languages == ["ar", "en-US"]
    assert from_file.model == "openai:gpt-6.2-astra"
    assert from_file.max_cost == Decimal("2.50")
    assert from_file.overwrite is True
    assert from_file.pages == "1-3,5"
    assert from_file.pause is False
    assert from_file.advanced.extraction.concurrent_pages == 3
    assert from_file.advanced.extraction.instructions == "Read each page's fields."
    assert from_file.advanced.provider_retries == 4
    assert from_file.advanced.survey.effort == "medium"
    assert from_file.advanced.survey.check_retries == 2
    assert from_file.advanced.survey.instructions == "Read the fields."
    assert from_file.survey_model.setting == "openai:gpt-6.2-astra"
    assert from_file.extraction_model.setting == "anthropic:claude-sonnet-5-5"
    assert overridden.pdf == other_pdf
    assert overridden.model == "anthropic:claude-sonnet-5-5"
    assert overridden.output_folder == folder / "results"


@pytest.mark.parametrize(
    ("settings", "expected"),
    [
        ({"model": "openai:gpt-6.2-astra"}, ("openai:gpt-6.2-astra",) * 3),
        (
            {"advanced": {"extraction": {"model": "openai:gpt-6.2-astra"}}},
            (
                "anthropic:claude-opus-5-5",
                "openai:gpt-6.2-astra",
                "anthropic:claude-opus-5-5",
            ),
        ),
        (
            {
                "advanced": {"page_breaks": {"model": "anthropic:claude-sonnet-5-5"}},
                "model": "openai:gpt-6.2-astra",
            },
            (
                "openai:gpt-6.2-astra",
                "openai:gpt-6.2-astra",
                "anthropic:claude-sonnet-5-5",
            ),
        ),
    ],
    ids=["model", "extraction-model", "page-breaks-model"],
)
def test_each_step_resolves_its_own_model(
    expected: tuple[str, str, str],
    pdf_path: Callable[[str], Path],
    settings: dict[str, object],
) -> None:
    """Each later step uses its own model, else ``model``; the survey uses ``model``.

    With neither set, a step uses ``anthropic:claude-opus-5-5``. ``expected`` is
    the survey's, page extraction's and page-break verification's model. Both
    later steps' effort stays ``high`` unless set.
    """

    config = resolve_config(pdf=pdf_path("irs_form_w9.pdf"), settings=settings)

    assert (
        config.survey_model.setting,
        config.extraction_model.setting,
        config.page_breaks_model.setting,
    ) == expected
    assert config.advanced.extraction.effort == "high"
    assert config.advanced.page_breaks.effort == "high"


@pytest.mark.parametrize(
    ("file_text", "settings", "expected"),
    [
        (None, {}, (False, False, False)),
        (
            "verify: false\nadvanced:\n  survey:\n    verify: true\n",
            {},
            (True, False, False),
        ),
        (
            "verify: true\nadvanced:\n  survey:\n    verify: false\n",
            {"advanced": {"extraction": {"verify": False}}},
            (False, False, True),
        ),
        (None, {"advanced": {"extraction": {"verify": True}}}, (False, True, False)),
        (None, {"advanced": {"page_breaks": {"verify": True}}}, (False, False, True)),
        (
            "verify: true\nadvanced:\n  page_breaks:\n    verify: false\n",
            {},
            (True, True, False),
        ),
    ],
    ids=[
        "default",
        "survey-on-in-file",
        "two-off-file-and-keyword",
        "extraction-on",
        "page-breaks-on",
        "page-breaks-off-in-file",
    ],
)
def test_each_step_s_verifier_follows_verify_unless_its_own_setting_is_set(
    expected: tuple[bool, bool, bool],
    file_text: str | None,
    pdf_path: Callable[[str], Path],
    settings: dict[str, object],
    tmp_path: Path,
) -> None:
    """A step's ``verify`` under ``advanced`` turns its verifier on or off alone.

    With no setting, every verifier is off. A step's own setting decides for that
    step whatever ``verify`` is, and the other steps follow ``verify``. It can be
    set in a config file or by a nested ``advanced`` keyword, which keeps the file's
    other ``advanced`` settings. ``expected`` is whether the survey's verifier,
    page extraction's verifier and page-break verification's verifier run.
    """

    config_file = None
    if file_text is not None:
        config_file = tmp_path / "run.yaml"
        config_file.write_text(file_text, encoding="utf-8")

    config = resolve_config(
        config=config_file, pdf=pdf_path("irs_form_w9.pdf"), settings=settings
    )

    assert (
        config.verify_survey,
        config.verify_extraction,
        config.verify_page_breaks,
    ) == expected


def test_every_invalid_setting_is_named_in_one_error_before_any_request(
    mock_providers: Callable[..., MockProviders], survey_answer: Callable[..., dict]
) -> None:
    """One `ConfigError` lists each invalid setting by its path; nothing is sent."""

    mock = mock_providers(answers=[survey_answer()])
    settings = {
        "advanced": {
            "provider_retries": 11,
            "survey": {"check_retries": 9},
            "surveyy": {},
            "uploads": {"expiry_hours": 5000},
        },
        "languages": ["en", "zz"],
        "max_cost": 0,
        "pdf": "missing.pdf",
    }

    with pytest.raises(ConfigError) as raised:
        pydelity.run(config=settings, output_dir="out")

    lines = str(raised.value).splitlines()
    assert lines[0] == "7 invalid settings:"
    paths = sorted(line.split(":")[0].removeprefix("- ") for line in lines[1:])
    assert paths == [
        "advanced.provider_retries",
        "advanced.survey.check_retries",
        "advanced.surveyy",
        "advanced.uploads.expiry_hours",
        "languages[1]",
        "max_cost",
        "pdf",
    ]
    assert '- languages[1]: "zz" is not a valid BCP-47 language tag' in str(
        raised.value
    )
    assert mock.requests == []
    assert not Path("out").exists()


@pytest.mark.parametrize("example", _EXAMPLES, ids=lambda path: path.name)
def test_example_config_holds_every_setting_at_its_default(
    example: Path, pdf_path: Callable[[str], Path]
) -> None:
    """An example file holds exactly the settings `Config` accepts, at every level.

    It matches the other example's values, and resolving it with a PDF given as an
    argument gives the defaults apart from the PDF and its placeholder price entry.
    """

    data = _read_example(example)
    other = _read_example(next(path for path in _EXAMPLES if path != example))
    advanced = data["advanced"]
    (price_entry,) = advanced["models"].values()
    pdf = pdf_path("irs_form_w9.pdf")

    resolved = resolve_config(config=example, pdf=pdf)

    assert set(data) == _field_names(Config)
    assert set(advanced) == _field_names(AdvancedConfig)
    assert set(advanced["extraction"]) == _field_names(ExtractionConfig)
    assert set(advanced["schema"]) == _field_names(SchemaConfig)
    assert set(advanced["survey"]) == _field_names(SurveyConfig)
    assert set(advanced["uploads"]) == _field_names(UploadsConfig)
    assert set(price_entry) == _field_names(ModelPrices)
    assert data == other
    expected = Config(advanced={"models": advanced["models"]}, pdf=pdf)
    assert resolved.model_dump() == expected.model_dump()
    assert resolved.output_dir is None
    assert data["pdf"] == "document.pdf"


def test_neighbor_pages_takes_0_to_2_from_keywords_config_and_files(
    pdf_path: Callable[[str], Path], tmp_path: Path
) -> None:
    """``advanced.extraction.neighbor_pages`` is 1 unless set, and 0 to 2 are accepted.

    Each value can come from a keyword, a ``config`` mapping, a YAML file or a JSON
    file.
    """

    pdf = pdf_path("irs_form_w9.pdf")
    yaml_file = tmp_path / "run.yaml"
    yaml_file.write_text(
        "advanced:\n  extraction:\n    neighbor_pages: 0\n", encoding="utf-8"
    )
    json_file = tmp_path / "run.json"
    json_file.write_text(
        json.dumps({"advanced": {"extraction": {"neighbor_pages": 2}}}),
        encoding="utf-8",
    )

    def count(
        *,
        config: Path | dict[str, object] | None = None,
        settings: dict[str, object] | None = None,
    ) -> int:
        """Resolve the settings from this source and these keywords, give the count."""

        resolved = resolve_config(config=config, pdf=pdf, settings=settings)
        return resolved.advanced.extraction.neighbor_pages

    assert ExtractionConfig().neighbor_pages == 1
    assert count() == 1
    assert count(settings={"advanced": {"extraction": {"neighbor_pages": 0}}}) == 0
    assert count(config={"advanced": {"extraction": {"neighbor_pages": 2}}}) == 2
    assert count(config=yaml_file) == 0
    assert count(config=json_file) == 2


def test_spellings_of_one_language_tag_resolve_to_one_standard_form(
    facts_of: Callable[[str], Facts], pdf_path: Callable[[str], Path]
) -> None:
    """``en_US``, ``EN-us`` and ``en-US`` give ``en-US`` and the same fingerprint."""

    pdf = pdf_path("irs_form_w9.pdf")
    facts = PdfFacts(
        facts=facts_of("irs_form_w9.pdf"),
        fingerprint=facts_fingerprint("0" * 64),
        measured_at="2026-11-18T00:00:00Z",
        pdf=PdfIdentity(bytes=1, name="irs_form_w9.pdf", page_count=6, sha256="0" * 64),
        probe_version=1,
        pydelity_version="0.0.1",
        schema_version="1.0",
        summary=[],
    )

    resolved = [
        resolve_config(pdf=pdf, settings={"languages": [spelling, "iw"]})
        for spelling in ("en_US", "EN-us", "en-US")
    ]
    fingerprints = {
        survey_fingerprint(survey_inputs(config=config, facts=facts))
        for config in resolved
    }

    assert [config.languages for config in resolved] == [["en-US", "he"]] * 3
    assert len(fingerprints) == 1


def test_styles_is_off_by_default_and_turns_on_from_a_file_or_a_keyword(
    pdf_path: Callable[[str], Path], tmp_path: Path
) -> None:
    """``styles`` is off by default and can be turned on in a file or as a keyword.

    Set to true in a JSON file, a YAML file or the ``styles`` keyword, it is on. A
    keyword of false turns off a file's true. It is a top-level setting, so
    ``advanced.extraction`` holds no ``styles`` field.
    """

    pdf = pdf_path("irs_form_w9.pdf")
    json_file = tmp_path / "run.json"
    json_file.write_text(json.dumps({"styles": True}), encoding="utf-8")
    yaml_file = tmp_path / "run.yaml"
    yaml_file.write_text("styles: true\n", encoding="utf-8")

    default = resolve_config(pdf=pdf)
    turned_on = [
        resolve_config(config=json_file, pdf=pdf),
        resolve_config(config=yaml_file, pdf=pdf),
        resolve_config(pdf=pdf, settings={"styles": True}),
    ]
    turned_off = resolve_config(config=yaml_file, pdf=pdf, settings={"styles": False})

    assert default.styles is False
    assert [config.styles for config in turned_on] == [True, True, True]
    assert turned_off.styles is False
    assert "styles" in _field_names(Config)
    assert "styles" not in _field_names(ExtractionConfig)


@pytest.mark.parametrize(
    ("settings", "expected"),
    [
        ({}, ("anthropic:claude-opus-5-5", "high", "anthropic:claude-opus-5-5")),
        (
            {
                "advanced": {
                    "schema": {"effort": "low", "model": "openai:gpt-6.2-astra"}
                },
                "model": "anthropic:claude-opus-5-5",
            },
            ("openai:gpt-6.2-astra", "low", "anthropic:claude-opus-5-5"),
        ),
    ],
    ids=["default", "own-model-and-effort"],
)
def test_the_domain_schema_resolves_its_own_model_and_effort(
    expected: tuple[str, str, str],
    pdf_path: Callable[[str], Path],
    settings: dict[str, object],
) -> None:
    """The domain schema uses its own model, else ``model``, else its default.

    Its default is ``anthropic:claude-opus-5-5`` at effort ``high``. ``expected`` is
    the domain schema's model and effort, then assembly's model, which its own
    settings leave alone.
    """

    config = resolve_config(pdf=pdf_path("irs_form_w9.pdf"), settings=settings)

    assert (
        config.schema_model.setting,
        config.advanced.schema.effort,
        config.assembly_model.setting,
    ) == expected


@pytest.mark.parametrize(
    ("settings", "expected"),
    [
        ({"advanced": {"schema": {"verify": False}}, "verify": True}, (False, True)),
        ({"advanced": {"schema": {"verify": True}}}, (True, False)),
    ],
    ids=["off-alone", "on-alone"],
)
def test_the_domain_schema_s_verifier_follows_verify_unless_set_alone(
    expected: tuple[bool, bool],
    pdf_path: Callable[[str], Path],
    settings: dict[str, object],
) -> None:
    """The domain schema's own ``verify`` turns only its verifier on or off.

    ``expected`` is whether the domain schema's verifier and assembly's run.
    """

    config = resolve_config(pdf=pdf_path("irs_form_w9.pdf"), settings=settings)

    assert (config.verify_schema, config.verify_assembly) == expected


@pytest.mark.parametrize("source", ["file", "keyword"])
def test_the_removed_instructions_setting_is_unknown_before_any_request(
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    source: str,
    survey_answer: Callable[..., dict],
    tmp_path: Path,
) -> None:
    """A top-level ``instructions`` setting gets the unknown-setting error at once.

    It does so in a config file and as a keyword; instructions are set per step
    under ``advanced`` instead.
    """

    mock = mock_providers(answers=[survey_answer()])
    config_file = tmp_path / "run.yml"
    config_file.write_text("instructions: Read it.", encoding="utf-8")

    pdf = pdf_path("irs_form_w9.pdf")
    start = {
        "file": lambda: pydelity.run(pdf, config=config_file),
        "keyword": lambda: pydelity.run(pdf, instructions="Read it."),
    }[source]

    with pytest.raises(ConfigError) as raised:
        start()

    assert str(raised.value).splitlines() == [
        "1 invalid setting:",
        "- instructions: not a setting pydelity knows",
    ]
    assert mock.requests == []


def test_verify_turns_on_every_step_s_verifier_from_a_file_or_a_keyword(
    pdf_path: Callable[[str], Path], tmp_path: Path
) -> None:
    """``verify`` is off by default and can be turned on in a file or as a keyword.

    Set to true in a JSON file, a YAML file or the ``verify`` keyword, it turns on
    the survey's, page extraction's and page-break verification's verifiers, whose
    own settings stay unset.
    """

    pdf = pdf_path("irs_form_w9.pdf")
    json_file = tmp_path / "run.json"
    json_file.write_text(json.dumps({"verify": True}), encoding="utf-8")
    yaml_file = tmp_path / "run.yaml"
    yaml_file.write_text("verify: true\n", encoding="utf-8")

    default = resolve_config(pdf=pdf)
    turned_on = [
        resolve_config(config=json_file, pdf=pdf),
        resolve_config(config=yaml_file, pdf=pdf),
        resolve_config(pdf=pdf, settings={"verify": True}),
    ]

    assert (
        default.verify,
        default.advanced.survey.verify,
        default.advanced.extraction.verify,
        default.advanced.page_breaks.verify,
    ) == (False, None, None, None)
    for config in turned_on:
        assert config.verify is True
        assert (
            config.advanced.survey.verify,
            config.advanced.extraction.verify,
            config.advanced.page_breaks.verify,
        ) == (None, None, None)
        assert (
            config.verify_survey,
            config.verify_extraction,
            config.verify_page_breaks,
        ) == (True, True, True)
