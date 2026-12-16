#!/usr/bin/env python3
"""Generate the docs site's reference pages from pydelity's code.

Run it with ``just docs-reference``; ``just lint`` runs it before formatting Markdown.
It writes one Markdown page per topic to ``docs/src/content/docs/reference/``: the
settings, the ``pydelity`` command, the Python API, each output file, and the checks
of the survey, page extraction, page-break verification, assembly, translation, the
domain schema and projection. The pages come from the Pydantic models and their field
docstrings, the Typer command, the public functions and their NumPy docstrings, the
checks' docstrings, and the constants the probe, the cost estimate, the page-break
checks, the domain schema's checks and projection's windows use. Prettier formats the
pages afterward, and running both again gives the same bytes, so CI
catches a page the code has outgrown and a new page left uncommitted.
"""

# Standard Library
import ast
import inspect
import itertools
import json
import re
import sys
import types
import typing

from collections import deque
from collections.abc import Callable, Iterator, Sequence
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from enum import Enum
from pathlib import Path

# Third Party Library
import annotated_types
import typer

from pydantic import BaseModel, JsonValue
from pydantic.fields import FieldInfo

# Package Library
import pydelity

from pydelity import cli, errors
from pydelity.assembling import validators as assembly_checks
from pydelity.assembling.schemas import DocumentFile
from pydelity.config.schemas import Config
from pydelity.costs import budget
from pydelity.costs.schemas import CostEstimate, LedgerEntry
from pydelity.extracting import text_layer
from pydelity.extracting import validators as extraction_checks
from pydelity.extracting.schemas import PageFile
from pydelity.pipeline.schemas import RunRecord
from pydelity.projecting import merging as projection_merging
from pydelity.projecting import places as projection_places
from pydelity.projecting import prompts as projection_prompts
from pydelity.projecting import validators as projection_checks
from pydelity.projecting.schemas import DomainCoverageFile, DomainFile
from pydelity.proposing import validators as schema_checks
from pydelity.proposing.schemas import SchemaNotesFile
from pydelity.providers.profiles import PROFILES
from pydelity.providers.schemas import Uploads
from pydelity.surveying import probe, validators
from pydelity.surveying.schemas import PdfFacts, PdfSurvey
from pydelity.translating import validators as translation_checks
from pydelity.verifying import validators as break_checks
from pydelity.verifying.schemas import BreakFile

# Words for the bounds Pydantic fields carry, by annotated_types class.
_BOUND_WORDS: dict[type, tuple[str, str]] = {
    annotated_types.Ge: ("ge", "at least"),
    annotated_types.Gt: ("gt", "more than"),
    annotated_types.Le: ("le", "at most"),
    annotated_types.Lt: ("lt", "less than"),
}

# Code names in the checks' docstrings, and the words a reader of a checks page sees
# instead.
_CHECK_REFERENCES = {
    "`comparison_status` is ``compared``": (
        "the page file's ``text_comparison`` is ``compared``"
    ),
    "`unmatched_labels` records those items for review instead": (
        "those items are listed for review as ``no_matching_label`` instead"
    ),
    "passes `check_labels`": "passes the ``labels`` check",
    " (`make_windows`)": "",
    " (`place_furniture`)": "",
    " (`place_units`)": "",
    " (`empty_values`)": "",
    " (`walk_answer`)": "",
    "one of ``markers``": "a list entry's marker that ``document.json`` records",
}

# The reference page that describes each exported class, by class name.
_CLASS_PAGES = {
    "BreakFile": "page-break-json",
    "Config": "configuration",
    "DocumentFile": "document-json",
    "DomainCoverageFile": "domain-coverage-json",
    "DomainFile": "domain-json",
    "PageFile": "page-json",
    "PdfFacts": "pdf-facts-json",
    "PdfSurvey": "pdf-survey-json",
    "RunRecord": "run-json",
    "SchemaNotesFile": "schema-notes-json",
}

# How a map's key is shown in a section heading, by field name.
_KEY_NAMES = {"models": "<provider>:<model-id>"}

# The note at the top of every page, after its front matter.
_MARKER = (
    "<!-- Generated from pydelity's code by scripts/generate_reference_docs.py. Run "
    "`just docs-reference` instead of editing this file. -->"
)

# Plural words for simple type names, for "list of ..." types.
_PLURALS = {
    "boolean": "booleans",
    "integer": "integers",
    "number": "numbers",
    "path": "paths",
    "string": "strings",
}

# The repository root.
_ROOT = Path(__file__).resolve().parents[1]

# JSON-facing names of the plain Python types settings and output fields use.
_SIMPLE_TYPES: dict[object, str] = {
    Decimal: "number",
    JsonValue: "any JSON value",
    Path: "path",
    bool: "boolean",
    datetime: "date and time (ISO 8601)",
    float: "number",
    int: "integer",
    object: "any value",
    str: "string",
}

# Where the pages are written.
OUTPUT_DIR = _ROOT / "docs/src/content/docs/reference"


@dataclass(frozen=True)
class _Page:
    """One reference page."""

    body: str
    """The Markdown after the front matter and the generated-file note."""

    description: str
    """The page's description, for search engines and link previews."""

    name: str
    """The file name, without ``.md``."""

    order: int
    """The page's place in the side panel's Reference group."""

    title: str
    """The page's title."""

    def render(self) -> str:
        """Return the page's full Markdown.

        Returns
        -------
        str
            Front matter, the generated-file note, then the body.
        """

        front = "\n".join(
            [
                "---",
                f"title: {self.title}",
                f"description: {self.description}",
                "sidebar:",
                f"  order: {self.order}",
                "---",
            ]
        )
        return f"{front}\n\n{_MARKER}\n\n{self.body.strip()}\n"


def _anchor(heading: str) -> str:
    """Return the fragment Starlight gives a heading, as github-slugger makes it.

    Parameters
    ----------
    heading
        The heading's text, without Markdown.

    Returns
    -------
    str
        The fragment, such as ``advancedsurvey`` for ``advanced.survey``.
    """

    kept = re.sub(r"[^\w\- ]", "", heading.lower())
    return kept.replace(" ", "-")


def _annotation_metadata(annotation: object) -> Iterator[object]:
    """Yield the metadata inside every ``Annotated`` an annotation holds.

    Parameters
    ----------
    annotation
        A type annotation, such as ``Annotated[int, Field(ge=0)] | None``.

    Yields
    ------
    object
        Each metadata item, with a nested ``FieldInfo`` opened up.
    """

    if typing.get_origin(annotation) is typing.Annotated:
        for item in typing.get_args(annotation)[1:]:
            yield from item.metadata if isinstance(item, FieldInfo) else [item]
    for arg in typing.get_args(annotation):
        yield from _annotation_metadata(arg)


def _attribute_docstrings(cls: type) -> dict[str, str]:
    """Read the docstrings written under a class's attributes in its source.

    Parameters
    ----------
    cls
        The class, such as an ``Enum`` whose members carry docstrings.

    Returns
    -------
    dict[str, str]
        Each documented attribute's docstring, by name.
    """

    tree = ast.parse(inspect.getsource(cls))
    node = tree.body[0] if tree.body else None
    body = node.body if isinstance(node, ast.ClassDef) else []
    found: dict[str, str] = {}
    for current, following in itertools.pairwise(body):
        targets = current.targets if isinstance(current, ast.Assign) else []
        if (
            len(targets) == 1
            and isinstance(targets[0], ast.Name)
            and isinstance(following, ast.Expr)
            and isinstance(following.value, ast.Constant)
            and isinstance(following.value.value, str)
        ):
            found[targets[0].id] = following.value.value
    return found


def _bounds(field: FieldInfo) -> list[str]:
    """Describe a field's numeric bounds, such as ``at least 0``.

    Parameters
    ----------
    field
        The Pydantic field.

    Returns
    -------
    list[str]
        One phrase per bound.
    """

    items = list(field.metadata) + list(_annotation_metadata(field.annotation))
    phrases = []
    for item in items:
        for kind, (attribute, words) in _BOUND_WORDS.items():
            if isinstance(item, kind):
                phrases.append(f"{words} {getattr(item, attribute)}")
    return list(dict.fromkeys(phrases))


def _bullets(text: str) -> list[str]:
    """Write a docstring's bulleted list as Markdown list items.

    Parameters
    ----------
    text
        The list: each item starts a line with ``- ``, and its later lines are
        indented.

    Returns
    -------
    list[str]
        Each item as one Markdown list item, in the order given, with its code names
        in `_CHECK_REFERENCES` replaced.
    """

    items = re.split(r"^- ", text.strip(), flags=re.MULTILINE)
    return [f"- {_prose(_check_text(item))}" for item in items if item.strip()]


def _check_text(doc: str | None) -> str:
    """Give a check's or hint's docstring summary in a reader's words.

    Parameters
    ----------
    doc
        The check's or hint's docstring.

    Returns
    -------
    str
        The text before the parameters, each paragraph on one line, with the code
        names in `_CHECK_REFERENCES` replaced.
    """

    text, _ = _docstring_parts(doc)
    text = "\n\n".join(" ".join(part.split()) for part in text.split("\n\n"))
    for code, words in _CHECK_REFERENCES.items():
        text = text.replace(code, words)
    return text


def _choices(values: list[object]) -> str:
    """Name the values a field may take.

    Parameters
    ----------
    values
        The values, in order.

    Returns
    -------
    str
        Such as ``one of `low`, `high``` or, for one value, ```verifier```.
    """

    names = [f"`{value}`" for value in values]
    return names[0] if len(names) == 1 else "one of " + ", ".join(names)


def _code_path(path: str) -> str:
    """Write a model's path in the file as code, with any class name after it.

    Parameters
    ----------
    path
        The path, such as ``facts.pages[]`` or ``checks[] (TranslationCheckResult)``.

    Returns
    -------
    str
        Such as ```facts.pages[]``` or ```checks[]` (TranslationCheckResult)``.
    """

    base, _, class_name = path.partition(" (")
    return f"`{base}` ({class_name}" if class_name else f"`{path}`"


def _constants(module: types.ModuleType) -> list[str]:
    """List a module's public constants with the comment written above each.

    Parameters
    ----------
    module
        The module, such as `pydelity.surveying.probe`.

    Returns
    -------
    list[str]
        One Markdown list item per constant, in source order.
    """

    source = inspect.getsource(module)
    lines = source.splitlines()
    items = []
    for node in ast.parse(source).body:
        if not isinstance(node, ast.Assign | ast.AnnAssign):
            continue
        target = node.targets[0] if isinstance(node, ast.Assign) else node.target
        name = target.id if isinstance(target, ast.Name) else ""
        if not re.fullmatch(r"[A-Z][A-Z0-9_]*", name):
            continue
        comment = []
        row = node.lineno - 2
        while row >= 0 and lines[row].startswith("#"):
            comment.insert(0, lines[row].lstrip("# ").strip())
            row -= 1
        value = getattr(module, name)
        shown = sorted(value) if isinstance(value, frozenset | set) else value
        items.append(f"- `{name}` = `{shown!r}`: {_prose(' '.join(comment))}")
    return items


def _default(field: FieldInfo) -> str:
    """Describe a field's default value.

    Parameters
    ----------
    field
        The Pydantic field.

    Returns
    -------
    str
        ``required``, ``default `...` ``, or an empty string for a nested object.
    """

    if field.is_required():
        return "required"
    value = field.get_default(call_default_factory=True)
    if isinstance(value, BaseModel):
        return ""
    if isinstance(value, Enum):
        value = value.value
    return f"default `{json.dumps(value, default=str)}`"


def _docstring_parts(doc: str | None) -> tuple[str, dict[str, str]]:
    """Split a NumPy docstring into its text and its sections.

    Parameters
    ----------
    doc
        The docstring.

    Returns
    -------
    tuple[str, dict[str, str]]
        The summary and extended text, then each section's body by title, such as
        ``Parameters``.
    """

    text = inspect.cleandoc(doc or "")
    parts = re.split(r"^([A-Z][A-Za-z ]+)\n-{3,}\n", text, flags=re.MULTILINE)
    return parts[0].strip(), dict(zip(parts[1::2], parts[2::2], strict=True))


def _entries(body: str) -> list[tuple[str, str]]:
    """Read the entries of a docstring section such as Parameters or Raises.

    Parameters
    ----------
    body
        The section's text: each entry's name at the start of a line, its
        description indented below.

    Returns
    -------
    list[tuple[str, str]]
        Each entry's name and description.
    """

    entries: list[tuple[str, list[str]]] = []
    for line in body.splitlines():
        if line and not line[0].isspace():
            entries.append((line.strip(), []))
        elif entries and line.strip():
            entries[-1][1].append(line.strip())
    return [(name, " ".join(text)) for name, text in entries]


def _field_items(model: type[BaseModel], links: dict[type, str]) -> list[str]:
    """Describe a model's fields as Markdown list items.

    Parameters
    ----------
    model
        The Pydantic model.
    links
        The section path of each model the page describes, for links to them.

    Returns
    -------
    list[str]
        One item per field: its name, type, bounds, default and description.
    """

    items = []
    for name, field in model.model_fields.items():
        facts = [_type_name(field.annotation, links), *_bounds(field)]
        facts.append(_default(field))
        details = "; ".join(fact for fact in facts if fact)
        items.append(_item(f"`{name}` ({details})", field.description or ""))
    return items


def _function_section(name: str, function: Callable[..., object]) -> str:
    """Describe one public function: its signature and its docstring's sections.

    Parameters
    ----------
    name
        The name pydelity exports it as.
    function
        The function.

    Returns
    -------
    str
        The Markdown section.
    """

    text, sections = _docstring_parts(function.__doc__)
    blocks = [
        f"### `{name}`",
        f"```python\n{_signature(name, function)}\n```",
        _prose(text),
    ]
    for title in ("Parameters", "Returns", "Raises"):
        entries = _entries(sections.get(title, ""))
        if entries:
            items = "\n".join(_item(f"`{entry}`", info) for entry, info in entries)
            blocks.append(f"**{title}**\n\n{items}")
    return "\n\n".join(blocks)


def _item(label: str, text: str) -> str:
    """Write a Markdown list item, keeping later paragraphs inside the item.

    Parameters
    ----------
    label
        The item's label, such as a field name and type.
    text
        Docstring or help text, which may have several paragraphs.

    Returns
    -------
    str
        ``- label: text``, with later paragraphs indented under it.
    """

    first, *rest = _prose(text).split("\n\n")
    return "\n\n".join(
        [f"- {label}: {first}", *(f"  {paragraph}" for paragraph in rest)]
    )


def _model_section(path: str, model: type[BaseModel], links: dict[type, str]) -> str:
    """Describe one model as a page section headed by its path in the file.

    Parameters
    ----------
    path
        The section's path, such as ``facts.pages[]``, or
        ``checks[] (TranslationCheckResult)`` for a model whose path another model
        took first.
    model
        The Pydantic model.
    links
        The section path of each model the page describes.

    Returns
    -------
    str
        The Markdown section.
    """

    summary = _docstring_parts(model.__doc__)[0].split("\n\n")[0]
    items = "\n".join(_field_items(model, links))
    # A top-level label such as ``Cost estimate`` is a heading of words, not code.
    is_label = " " in path and " (" not in path
    heading = path if is_label else _code_path(path)
    return f"## {heading}\n\n{_prose(summary)}\n\n{items}"


def _models_page_body(
    root: type[BaseModel], label: str, key_names: dict[str, str]
) -> str:
    """Describe a model and every model nested in it, one section each.

    Parameters
    ----------
    root
        The top-level model, such as `PdfFacts`.
    label
        The top-level section's heading, such as ``pdf_facts.json``.
    key_names
        How a map's key is shown in a heading, by field name.

    Returns
    -------
    str
        The sections, the top level first and then breadth first. A model that a
        union puts at a path another model took first has its class name after the
        path, such as ``checks[] (TranslationCheckResult)``.
    """

    links: dict[type, str] = {root: label}
    queue = deque([(label, root)])
    ordered = []
    while queue:
        path, model = queue.popleft()
        ordered.append((path, model))
        # A nested model's path continues its parent's, without the class name.
        prefix = "" if model is root else f"{path.partition(' (')[0]}."
        for name, field in model.model_fields.items():
            for child, suffix in _nested_models(field.annotation, key_names.get(name)):
                if child not in links:
                    child_path = f"{prefix}{name}{suffix}"
                    if child_path in links.values():
                        child_path = f"{child_path} ({child.__name__})"
                    links[child] = child_path
                    queue.append((child_path, child))
    return "\n\n".join(_model_section(path, model, links) for path, model in ordered)


def _named_type(annotation: object, links: dict[type, str]) -> str:
    """Name a class: a model the page describes, an enum, or a plain type.

    Parameters
    ----------
    annotation
        The class.
    links
        The section path of each model the page describes.

    Returns
    -------
    str
        Such as ``object ([`facts`](#facts))``, ``one of `text`, `table```, or
        ``number``. An enum of one member is named by that member alone.
    """

    if annotation in links:
        path = links[annotation]  # ty: ignore[invalid-argument-type]
        return f"object ([{_code_path(path)}](#{_anchor(path)}))"
    if isinstance(annotation, type) and issubclass(annotation, Enum):
        return _choices([member.value for member in annotation])
    return _SIMPLE_TYPES.get(
        annotation, getattr(annotation, "__name__", str(annotation))
    )


def _nested_models(
    annotation: object, key_name: str | None
) -> Iterator[tuple[type[BaseModel], str]]:
    """Yield the models a field holds, with the path suffix that reaches each.

    Parameters
    ----------
    annotation
        The field's type annotation.
    key_name
        How a map's key is shown, or ``None`` for ``<key>``.

    Yields
    ------
    tuple[type[BaseModel], str]
        Each model, and ``""``, ``"[]"`` for a list item or ``".<key>"`` for a map
        value.
    """

    origin = typing.get_origin(annotation)
    args = typing.get_args(annotation)
    if isinstance(annotation, type) and issubclass(annotation, BaseModel):
        yield annotation, ""
    elif origin is dict:
        for child, suffix in _nested_models(args[1], key_name):
            yield child, f".{key_name or '<key>'}{suffix}"
    elif origin in {list, tuple}:
        for child, suffix in _nested_models(args[0], key_name):
            yield child, f"[]{suffix}"
    else:
        for arg in args:
            yield from _nested_models(arg, key_name)


def _plural(name: str) -> str:
    """Make a type name plural for ``list of ...``.

    Parameters
    ----------
    name
        A type name, such as ``string`` or ``object ([`labels[]`](#labels))``.

    Returns
    -------
    str
        The plural, such as ``strings`` or ``objects ([`labels[]`](#labels))``.
    """

    if name.startswith("object"):
        return "objects" + name.removeprefix("object")
    return _PLURALS.get(name, name)


def _prose(text: str) -> str:
    """Turn docstring or help text into Markdown prose.

    Double backticks become single ones, angle brackets outside code are escaped so
    they do not read as HTML, and line breaks inside a paragraph become spaces.

    Parameters
    ----------
    text
        The text.

    Returns
    -------
    str
        The Markdown.
    """

    text = re.sub(r"``(.+?)``", r"`\1`", text, flags=re.DOTALL)
    pieces = re.split(r"(`[^`]*`)", text)
    escaped = [
        piece
        if piece.startswith("`")
        else piece.replace("<", "&lt;").replace(">", "&gt;")
        for piece in pieces
    ]
    paragraphs = "".join(escaped).split("\n\n")
    return "\n\n".join(" ".join(paragraph.split()) for paragraph in paragraphs)


def _retry_rule(setting: str, *, answer: str = "answer", shown: str | None) -> str:
    """Say when an answer that fails a check goes back to the model and when it stays.

    Parameters
    ----------
    setting
        The step's ``check_retries`` setting, such as
        ``advanced.extraction.check_retries``.
    answer
        What the model gives, such as ``answer`` or ``verdict``.
    shown
        What the model is shown, as it reads in the middle of a sentence, such as
        ``the page``, or ``None`` when every failure of the step is strict.

    Returns
    -------
    str
        The rule, as sentences for a page's intro.
    """

    article = "an" if answer[0] in "aeiou" else "a"
    sent_back = (
        f"While retries remain (``{setting}``), {article} {answer} that fails a check "
        "is sent back to the model with its failures listed."
    )
    if shown is None:
        return (
            f"{sent_back} Every failure here is strict, so {article} {answer} goes "
            "back until it passes or retries run out. Each failure the last "
            f"{answer} still has is marked ``retries_ran_out`` in its "
            "``left_because``, and so is a review issue made from it."
        )
    return (
        f"{sent_back} The model must fix each strict failure. A failure that is not "
        "strict, named under its check below, rests on a rule about what documents "
        f"usually print or how they lay it out, and {shown} can show that the rule "
        "does not fit. The model is asked to check each such failure against "
        f"{shown} and to give that part of its {answer} again where it was right. "
        f"{article.capitalize()} {answer} whose failures are all not strict, each one "
        f"also on the model's previous {answer}, is kept with no further request. "
        f"Otherwise the {answer} given at the last allowed attempt is kept. On a "
        f"kept {answer}, a failure's ``left_because`` is ``model_kept`` when it is "
        f"not strict and was on the previous {answer}, and ``retries_ran_out`` "
        "otherwise. A review issue made from a failure has the same "
        "``left_because``."
    )


def _sequence_name(args: tuple[object, ...], links: dict[type, str]) -> str:
    """Name a list, set or tuple type.

    Parameters
    ----------
    args
        The type's arguments, such as ``(float, float, float, float)``.
    links
        The section path of each model the page describes.

    Returns
    -------
    str
        Such as ``list of strings``, ``list of 4 numbers`` or, for items of more than
        one type, ``list of (string or null)``.
    """

    if not args:
        return "list"
    item = _plural(_type_name(args[0], links))
    if " or " in item:
        item = f"({item})"
    if len(args) > 1 and args[-1] is not Ellipsis:
        return f"list of {len(args)} {item}"
    return f"list of {item}"


def _series(items: list[str]) -> str:
    """Join items as English does: ``a``, ``a and b``, ``a, b and c``.

    Parameters
    ----------
    items
        The items.

    Returns
    -------
    str
        The joined text.
    """

    if len(items) < 2:  # noqa: PLR2004 - one item needs no joining
        return "".join(items)
    return f"{', '.join(items[:-1])} and {items[-1]}"


def _signature(name: str, function: Callable[..., object]) -> str:
    """Write a function's signature with short type names.

    Parameters
    ----------
    name
        The name pydelity exports it as.
    function
        The function.

    Returns
    -------
    str
        ``pydelity.<name>(...)``, one parameter per line when it is long.
    """

    signature = inspect.signature(function)
    short = re.compile(r"\b(?:[a-z_][a-z0-9_]*\.)+([A-Za-z_]\w*)")
    # The signature's own text has the `/` and `*` markers; split it at the top-level
    # commas between parameters.
    inner = str(signature.replace(return_annotation=inspect.Signature.empty))[1:-1]
    params = [short.sub(r"\1", param.strip()) for param in _split_top_level(inner)]
    returns = short.sub(r"\1", inspect.formatannotation(signature.return_annotation))
    prefix = "async def" if inspect.iscoroutinefunction(function) else "def"
    one_line = f"{prefix} {name}({', '.join(params)}) -> {returns}"
    if len(one_line) <= 88:  # noqa: PLR2004 - the repo's line length
        return one_line
    inner = "".join(f"    {param},\n" for param in params)
    return f"{prefix} {name}(\n{inner}) -> {returns}"


def _split_top_level(text: str) -> list[str]:
    """Split a parameter list at the commas that are not inside brackets.

    Parameters
    ----------
    text
        Such as ``pdf: str | None = None, *, config: dict[str, int] = None``.

    Returns
    -------
    list[str]
        The parameters, such as ``["pdf: str | None = None", "*", ...]``.
    """

    parts, depth, start = [], 0, 0
    for index, char in enumerate(text):
        depth += (char in "[(") - (char in "])")
        if char == "," and depth == 0:
            parts.append(text[start:index])
            start = index + 1
    parts.append(text[start:])
    return [part for part in parts if part.strip()]


def _type_name(annotation: object, links: dict[type, str]) -> str:
    """Name a field's type the way the JSON or a settings file shows it.

    Parameters
    ----------
    annotation
        The type annotation.
    links
        The section path of each model the page describes.

    Returns
    -------
    str
        Such as ``integer``, ``list of strings``, ``one of `low`, `high```,
        ```verifier``` (a literal of one value) or ``object ([`facts`](#facts))``.
    """

    annotation = _unwrap(annotation)
    origin = typing.get_origin(annotation)
    args = typing.get_args(annotation)
    if origin in {typing.Union, types.UnionType}:
        names = [_type_name(arg, links) for arg in args if arg is not type(None)]
        suffix = " or null" if type(None) in args else ""
        return " or ".join(names) + suffix
    if origin is typing.Literal:
        return _choices(list(args))
    if origin in {list, tuple, set, frozenset}:
        return _sequence_name(args, links)
    if origin is dict:
        key, value = (_type_name(arg, links) for arg in args)
        return f"map of {key} to {value}"
    return _named_type(annotation, links)


def _unwrap(annotation: object) -> object:
    """Remove type aliases and ``Annotated`` from around a type.

    Parameters
    ----------
    annotation
        A type annotation, such as ``Annotated[int, Field(ge=0)]`` or an alias.

    Returns
    -------
    object
        The type underneath, such as ``int``.
    """

    while True:
        if isinstance(annotation, typing.TypeAliasType):
            annotation = annotation.__value__
        elif typing.get_origin(annotation) is typing.Annotated:
            annotation = typing.get_args(annotation)[0]
        else:
            return annotation


def assembly_checks_page() -> _Page:
    """Describe assembly's checks and its other review issues.

    Returns
    -------
    _Page
        The page.
    """

    chain_checks = [
        f"### `{name}`\n\n{_prose(_check_text(check.__doc__))}"
        for name, check in assembly_checks.CHECKS.items()
    ]
    outline_checks = [
        f"### `{name}`\n\n{_prose(_check_text(check.__doc__))}"
        for name, check in assembly_checks.OUTLINE_CHECKS.items()
    ]
    plain = _prose(_check_text(assembly_checks.check_plain_versions.__doc__))
    body = "\n\n".join(
        [
            _prose(
                "Assembly asks its model about three kinds of answer: how a chain's "
                "items join, the outline, and the plain versions of a batch of texts. "
                "Each answer, from the model or in a verifier's correction, goes "
                "through the checks for its kind. A check tests the answer against "
                "what was sent. Nothing is compared with the survey, and no text is "
                "compared with the contents pages or the bookmarks. "
                + _retry_rule("advanced.assembly.check_retries", shown=None)
            ),
            _prose(
                "What happens to an answer that still fails a check depends on its "
                "kind. A chain's answer is not used, and the chain stays split, with "
                "one ``chain_split`` issue that names the checks it fails. The "
                "outline is used, and each failure becomes a review issue. A batch of "
                "plain versions is used, and each failure about a text the document "
                "holds becomes a review issue. A text the batch gives no plain "
                "version keeps none."
            ),
            _prose(
                "At a break whose verifier ran and whose two verdicts differ, "
                "assembly first asks its model to decide the break. The decision "
                "goes through page-break verification's checks and its retry rule, "
                "described on [Page-break checks](../page-break-checks/), and becomes "
                "the break's verdict even when it still fails one. Each check it "
                "still fails becomes a review issue under that check's name."
            ),
            _prose(
                "While assembly's verifier is on (``advanced.assembly.verify``, or "
                "``verify``), it reviews each decision, chain answer, outline and "
                "batch of plain versions right after the answer is accepted. Its "
                "correction is used in place of the answer when it passes every "
                "check. Otherwise the answer is used."
            ),
            _prose(
                "Every review issue of assembly has ``assembly`` as its ``step`` and "
                "is listed in ``document.json``'s ``issues``, before translation's. "
                "The ``details`` of each issue except ``verdict_not_applied`` name "
                "the answer file in ``assembly/`` as ``file`` and the answer's "
                "``kind``: ``chain``, ``decision``, ``outline`` or ``plain``."
            ),
            "## Checks on a chain's answer",
            *chain_checks,
            "## Checks on the outline",
            *outline_checks,
            "## Check on plain versions",
            f"### `plain_versions`\n\n{plain}",
            _prose(
                "Nothing checks what a plain version says. The plain versions of "
                "translations get this check too, as translation's."
            ),
            "## Other review issues",
            _prose("These never send an answer back."),
            "### `chain_split`",
            _prose(
                "A chain that stays split, because the model says its items cannot "
                "be joined or its answer still fails a check after every retry. Each "
                "of its items is a unit of its own, and nothing is left out. The "
                "issue is on the chain's first page and item, and its ``details`` "
                "hold the chain's ``items``, its ``pages`` and the ``unit`` it would "
                "have made."
            ),
            "### `contents_unmatched`",
            _prose(
                "A contents-page unit, entry or row, or a bookmark, that the outline "
                "matches to no heading, with the model's ``reason``. Its ``details`` "
                "hold the ``ref`` the outline's request gave it."
            ),
            "### `heading_left_out`",
            _prose(
                "A heading unit the outline leaves out, with the model's ``reason``. "
                "Its ``details`` hold the ``unit`` and its ``pages``."
            ),
            "### `verdict_not_applied`",
            _prose(
                "A value in a break's verdict that assembly cannot apply, such as a "
                "piece that ends in an item not on its page, so assembly skips it. "
                "The issue is on the page before the break, and its ``details`` hold "
                "the break's ``pages``, the ``verdict`` the value is in, ``kept`` or "
                "``decision``, its ``field`` and the IDs it names."
            ),
            "### `verifier`",
            _prose(
                "A problem assembly's verifier found in an answer whose correction "
                "is not used, because it gave none or its correction failed a check. "
                "The issue is on the item and page of the ``ref`` the problem names, "
                "when it names one."
            ),
        ]
    )
    return _Page(
        body=body,
        description=(
            "The checks every assembly answer goes through and the other review "
            "issues assembly records."
        ),
        name="assembly-checks",
        order=18,
        title="Assembly checks",
    )


def cli_page() -> _Page:
    """Describe the ``pydelity`` command: its argument, options and exit codes.

    Returns
    -------
    _Page
        The page.
    """

    command = typer.main.get_command(cli.app)
    usage = " ".join(command.collect_usage_pieces(typer.Context(command)))
    items = []
    for param in command.params:
        flags = ", ".join(f"`{flag}`" for flag in param.opts)
        metavar = f" `{param.metavar}`" if getattr(param, "metavar", None) else ""
        default = getattr(param, "show_default", None)
        shown = f" Default: `{default}`." if isinstance(default, str) else ""
        help_text = _prose(getattr(param, "help", "") or "")
        items.append(f"- {flags}{metavar}: {help_text}{shown}")
    settings = cli.app.info.context_settings or {}
    help_names = settings.get("help_option_names", ["--help"])
    help_flags = ", ".join(f"`{flag}`" for flag in help_names)
    items.append(f"- {help_flags}: Show the options and exit.")

    codes = _attribute_docstrings(errors.ExitCode)
    exits = [
        f"- `{member.value}`: {_prose(codes.get(member.name, ''))}"
        for member in sorted(errors.ExitCode, key=int)
    ]
    body = "\n\n".join(
        [
            _prose(command.help or ""),
            f"```sh\npydelity {usage}\n```",
            "## Argument and options",
            "\n".join(items),
            "## Exit codes",
            "\n".join(exits),
        ]
    )
    return _Page(
        body=body,
        description="The pydelity command's argument, options and exit codes.",
        name="cli",
        order=2,
        title="Command line",
    )


def configuration_page() -> _Page:
    """Describe every setting, from the `Config` model and the models inside it.

    Returns
    -------
    _Page
        The page.
    """

    intro = _prose(
        "Settings come from the command's options, from a JSON or YAML config file "
        "(``--config``), or from keyword arguments to the Python functions. Options "
        "and keyword arguments win over the file, and the file wins over the "
        "defaults. Settings under ``advanced`` are set in the file or as an "
        "``advanced`` mapping in Python."
    )
    body = _models_page_body(Config, "Top-level settings", _KEY_NAMES)
    return _Page(
        body=f"{intro}\n\n{body}",
        description="Every setting pydelity reads, with its type, default and meaning.",
        name="configuration",
        order=1,
        title="Configuration",
    )


def cost_page() -> _Page:
    """Describe ``cost.jsonl``, the cost estimate and the constants it uses.

    Returns
    -------
    _Page
        The page.
    """

    profiles = [
        f"- `{name}`: {profile.pdf_image_tokens_per_page:,} image and "
        f"{profile.pdf_text_tokens_per_page:,} text input tokens per PDF page; "
        f"uploads kept {profile.min_upload_expiry_hours} to "
        f"{profile.max_upload_expiry_hours:,} hours."
        for name, profile in sorted(PROFILES.items())
    ]
    body = "\n\n".join(
        [
            _prose(
                "The output folder's ledger: one JSON object per line, one line for "
                "each model response pydelity received, in the order received."
            ),
            _models_page_body(LedgerEntry, "cost.jsonl line", {}),
            _models_page_body(CostEstimate, "Cost estimate", {}),
            "## Estimate constants",
            _prose("The figures the cost estimate and the ``max_cost`` checks use."),
            "\n".join(_constants(budget)),
            "\n".join(profiles),
        ]
    )
    return _Page(
        body=body,
        description=(
            "The fields of cost.jsonl and of the cost estimate, and the figures the "
            "estimate uses."
        ),
        name="cost-jsonl",
        order=13,
        title="cost.jsonl",
    )


def extraction_checks_page() -> _Page:
    """Describe page extraction's checks, its hints and its other review issues.

    Returns
    -------
    _Page
        The page.
    """

    checks = [
        f"### `{name}`\n\n{_prose(_check_text(check.__doc__))}"
        for name, check in extraction_checks.CHECKS.items()
    ]
    hints = [
        f"### `{name}`\n\n{_prose(_check_text(hint.__doc__))}"
        for name, hint in extraction_checks.HINTS.items()
    ]
    comparison = _docstring_parts(text_layer.__doc__)[0].split("\n\n")[2]
    body = "\n\n".join(
        [
            _prose(
                "Each page answer, from the extraction model or in a verifier's "
                "correction, goes through the checks and is compared with the hints. "
                "A check tests the answer against itself, the PDF's profile and the "
                "page's area. "
                + _retry_rule("advanced.extraction.check_retries", shown="the page")
                + " Each check the kept answer still fails becomes a review issue. A "
                "hint compares the answer with what "
                "code measured or the survey found about the page, which can be "
                "wrong, so the model's reading of the page image decides. A hint "
                "difference never sends an answer back and never stops a run."
            ),
            _prose(
                "A verifier correction replaces the extraction when it passes every "
                "check, whatever its hint differences. The page file's ``checks`` "
                "holds each check's result on the kept answer, and its ``hints`` each "
                "hint's differences. A hint difference becomes a review issue unless "
                "the verifier passed the page or its correction was kept. With the "
                "verifier off (``advanced.extraction.verify``, or ``verify``), every "
                "hint difference is a review issue."
            ),
            "## Checks",
            *checks,
            "## Hints",
            *hints,
            "## How text is compared",
            _prose(comparison),
            "## Other review issues",
            _prose("These are recorded without sending the answer back."),
            "### `no_matching_label`",
            _prose(_check_text(extraction_checks.unmatched_labels.__doc__)),
            "### `verifier`",
            _prose(
                "A problem page extraction's verifier found on a page whose "
                "extraction it did not replace, because it gave no correction or its "
                "correction failed a check. The issue names the item or container the "
                "problem is about, when there is one."
            ),
        ]
    )
    return _Page(
        body=body,
        description=(
            "The checks every page answer goes through, the hints it is compared "
            "with, and the other review issues page extraction records."
        ),
        name="extraction-checks",
        order=16,
        title="Page extraction checks",
    )


def main(argv: Sequence[str] | None = None) -> int:
    """Write every reference page and remove generated pages no longer made.

    Parameters
    ----------
    argv
        Unused; the script takes no arguments.

    Returns
    -------
    int
        0.
    """

    del argv
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    pages = [
        assembly_checks_page(),
        cli_page(),
        configuration_page(),
        cost_page(),
        model_file_page(
            description="Every field of pdf_facts.json, and the probe's thresholds.",
            extra=["## Measurement constants", "\n".join(_constants(probe))],
            model=PdfFacts,
            name="pdf-facts-json",
            order=4,
            title="pdf_facts.json",
        ),
        model_file_page(
            description="Every field of pdf_survey.json.",
            extra=[],
            model=PdfSurvey,
            name="pdf-survey-json",
            order=5,
            title="pdf_survey.json",
        ),
        model_file_page(
            description="Every field of a page file, pages/<NNNN>.json.",
            extra=[],
            model=PageFile,
            name="page-json",
            order=6,
            title="pages/<NNNN>.json",
        ),
        model_file_page(
            description=(
                "Every field of a verdict file, page_breaks/<NNNN>-<NNNN>.json."
            ),
            extra=[],
            model=BreakFile,
            name="page-break-json",
            order=7,
            title="page_breaks/<NNNN>-<NNNN>.json",
        ),
        model_file_page(
            description="Every field of document.json.",
            extra=[],
            model=DocumentFile,
            name="document-json",
            order=8,
            title="document.json",
        ),
        model_file_page(
            description="Every field of schema_notes.json.",
            extra=[],
            model=SchemaNotesFile,
            name="schema-notes-json",
            order=9,
            title="schema_notes.json",
        ),
        model_file_page(
            description="Every field of domain.json.",
            extra=[],
            model=DomainFile,
            name="domain-json",
            order=10,
            title="domain.json",
        ),
        model_file_page(
            description="Every field of domain_coverage.json, the coverage report.",
            extra=[],
            model=DomainCoverageFile,
            name="domain-coverage-json",
            order=11,
            title="domain_coverage.json",
        ),
        python_api_page(),
        model_file_page(
            description="Every field of run.json.",
            extra=[],
            model=RunRecord,
            name="run-json",
            order=12,
            title="run.json",
        ),
        survey_checks_page(),
        extraction_checks_page(),
        page_break_checks_page(),
        translation_checks_page(),
        schema_checks_page(),
        projection_checks_page(),
        model_file_page(
            description="Every field of uploads.json.",
            extra=[],
            model=Uploads,
            name="uploads-json",
            order=14,
            title="uploads.json",
        ),
    ]
    written = set()
    for page in pages:
        path = OUTPUT_DIR / f"{page.name}.md"
        path.write_text(page.render(), encoding="utf-8")
        written.add(path)
    for path in OUTPUT_DIR.glob("*.md"):
        if path not in written and _MARKER in path.read_text(encoding="utf-8"):
            path.unlink()
    print(f"Wrote {len(written)} reference pages to {OUTPUT_DIR.relative_to(_ROOT)}")
    return 0


def model_file_page(  # noqa: PLR0913 - one argument per part of the page
    *,
    description: str,
    extra: list[str],
    model: type[BaseModel],
    name: str,
    order: int,
    title: str,
) -> _Page:
    """Describe one output file from its model.

    Parameters
    ----------
    description
        The page's description.
    extra
        Markdown blocks added after the fields.
    model
        The file's model, such as `RunRecord`.
    name
        The page's file name, without ``.md``.
    order
        The page's place in the side panel.
    title
        The page's title, which is the file's name.

    Returns
    -------
    _Page
        The page.
    """

    summary, _ = _docstring_parts(model.__doc__)
    body = "\n\n".join([_prose(summary), _models_page_body(model, title, {}), *extra])
    return _Page(
        body=body, description=description, name=name, order=order, title=title
    )


def page_break_checks_page() -> _Page:
    """Describe page-break verification's checks, its hint and its verdict comparison.

    Returns
    -------
    _Page
        The page.
    """

    checks = [
        f"### `{name}`\n\n{_prose(_check_text(check.__doc__))}"
        for name, check in break_checks.CHECKS.items()
    ]
    hints = [
        f"### `{name}`\n\n{_prose(_check_text(hint.__doc__))}"
        for name, hint in break_checks.HINTS.items()
    ]
    comparison = _docstring_parts(text_layer.__doc__)[0].split("\n\n")[2]
    fields = ", ".join(
        f"``{field}``"
        for field in typing.get_args(break_checks._VerdictField.__value__)
    )
    body = "\n\n".join(
        [
            _prose(
                "Each verdict, from the judge or the verifier, goes through the "
                "checks. A check tests the verdict against the page files of the "
                "break's two pages. "
                + _retry_rule(
                    "advanced.page_breaks.check_retries",
                    answer="verdict",
                    shown="the two pages",
                )
                + " Each check the judge's verdict still fails becomes a review "
                "issue. The checks the verifier's verdict "
                "still fails are saved in the verdict file's ``verification`` and are "
                "not review issues. The hint compares the judge's verdict with the "
                "survey's start markers, which can be wrong, so the model's reading "
                "of the pages decides. A hint difference never sends a verdict back "
                "and never stops a run."
            ),
            _prose(
                "The judge's verdict is always the one kept. The verdict file's "
                "``checks`` holds each check's result on it, and its ``hints`` the "
                "hint's differences. With the verifier on "
                "(``advanced.page_breaks.verify``, or ``verify``), the judge's "
                "request is sent again for the verifier, so it judges the break "
                "without seeing the judge's verdict, and code compares the two "
                "verdicts. A hint difference becomes a review issue unless the "
                "verifier's verdict matches the judge's. With the verifier off, every "
                "hint difference is a review issue. When a page of a break has no "
                "content items, no request is made. The verdict says nothing "
                "continues, and its ``checks`` record 0 attempts."
            ),
            _prose(
                "Each review issue of a break has the page before the break as its "
                "``page_index``, names both pages in its message, and names the item "
                "it is about in ``item_id`` when that item is on either page."
            ),
            "## Checks",
            *checks,
            "## Hints",
            *hints,
            "## How text is compared",
            _prose(comparison),
            _prose(
                "Two texts match when their comparison forms are equal, or when both "
                f"have at least {break_checks._MIN_MATCH_CHARS} characters and a Dice "
                f"coefficient of at least {break_checks._MATCH_DICE} over those runs "
                "of three characters."
            ),
            "## Comparing the two verdicts",
            _prose(_check_text(break_checks.compare_verdicts.__doc__)),
            "### `verdicts_differ`",
            _prose(
                "Each way the verifier's verdict differs from the judge's is a "
                "review issue. Its ``details`` hold the ``field`` that differs, one "
                f"of {fields}, each verdict's value as ``kept`` and ``verifier``, the "
                "``item`` and ``entry`` where the piece ends on the page before the "
                "break, null when no piece applies, the ``cell`` of one cell's "
                "join, and the ``row`` and ``cell`` of one continuing cell's cell "
                "in the earlier page's table. The verdict file's ``verification`` "
                "keeps each difference."
            ),
            "## Boxes in two forms",
            _prose(
                "Page extraction extracts each page by itself, so a box or table that "
                "carries on across a break can be a table on one page and a container "
                "on the other. No join links a table's content to a container's, so "
                "the verdict records such a box in ``mismatched_boxes``, by the "
                "table's item ID on its page and the container's ID on the other. "
                "The ``ids`` and ``duplicates`` checks cover these IDs like every "
                "other ID the verdict names."
            ),
            "### `box_forms_differ`",
            _prose(
                "Each box in two forms is a review issue, whatever the checks, the "
                "hint and the comparison found, and it never sends a verdict back. "
                "The judge's boxes come first, then each box only the verifier's "
                "verdict records. Its ``details`` hold the ``earlier`` and ``later`` "
                "IDs and which ``verdict`` records it, ``kept`` or ``verifier``. Its "
                "``item_id`` is the table's item ID when exactly one of the two IDs "
                "is a table item on its page."
            ),
        ]
    )
    return _Page(
        body=body,
        description=(
            "The checks every page-break verdict goes through, the hint it is "
            "compared with, how the verifier's verdict is compared with the "
            "judge's, and how a box in two forms is listed."
        ),
        name="page-break-checks",
        order=17,
        title="Page-break checks",
    )


def projection_checks_page() -> _Page:
    """Describe projection's windows, its checks, its merge and its review issues.

    Returns
    -------
    _Page
        The page.
    """

    place_names, placement, windows, order, context, context_rules = _docstring_parts(
        projection_places.__doc__
    )[0].split("\n\n")[1:7]
    form_intro, form_rules = _docstring_parts(projection_prompts.__doc__)[0].split(
        "\n\n"
    )[2:4]
    walk_intro, walk_rules, checks_intro, check_rules, failures = _docstring_parts(
        projection_checks.__doc__
    )[0].split("\n\n")[1:6]
    merge_intro, merge_rules, identity = _docstring_parts(projection_merging.__doc__)[
        0
    ].split("\n\n")[1:4]
    checks = []
    for item in _bullets(check_rules):
        name, text = item.removeprefix("- `").split("`: ", 1)
        checks.append(f"### `{name}`\n\n{text[:1].upper() + text[1:]}")
    _, comparison = _entries(
        _docstring_parts(projection_checks.comparison_form.__doc__)[1]["Returns"]
    )[0]
    validation = _check_text(projection_checks.validate_value.__doc__).split("\n\n")[1]
    body = "\n\n".join(
        [
            _prose(
                "Projection fills the domain schema in one request per window, and "
                "each answer, from the model or in a verifier's correction, goes "
                "through four checks. "
                + _retry_rule(
                    "advanced.projection.check_retries", shown="the window's text"
                )
                + " Each check the kept answer still fails becomes a review issue. "
                "Code then merges the "
                "answers into ``domain.json`` and checks the result against the "
                "domain schema. What the merge cannot settle, and each part of the "
                "result that does not fit the schema, also becomes a review issue. "
                "None of these stops the run."
            ),
            _prose(
                "While projection's verifier is on (``advanced.projection.verify``, "
                "or ``verify``), it reviews each window's answer no verifier has "
                "reviewed, the saved ones included. Its correction is used in place "
                "of the answer when it passes every check. Otherwise the answer is "
                "used."
            ),
            _prose(
                "Every review issue of projection has ``projection`` as its ``step`` "
                "and no page or item. It is listed in ``domain.json``'s ``issues`` "
                "and in ``run.json``'s ``review``. ``domain_coverage.json`` also lists "
                "each answer sent back for a ``verbatim`` failure and each "
                "``values_differ`` issue."
            ),
            "## Places and windows",
            _prose(place_names),
            _prose(_check_text(placement)),
            _prose(_check_text(windows)),
            _prose(order),
            _prose(context),
            "\n".join(_bullets(context_rules)),
            "\n".join(_constants(projection_places)),
            "## The answer form",
            _prose(form_intro),
            "\n".join(_bullets(form_rules)),
            "## How an answer is read",
            _prose(walk_intro),
            "\n".join(_bullets(walk_rules)),
            "## Checks",
            _prose(checks_intro),
            *checks,
            _prose(failures),
            "### Comparison form",
            _prose(
                "A quote and the text of its places are compared in this form: "
                + _check_text(comparison[:1].lower() + comparison[1:])
            ),
            "## How the answers are merged",
            _prose(merge_intro),
            "\n".join(_bullets(merge_rules)),
            _prose(identity),
            "## Other review issues",
            "### `values_differ`",
            _prose(
                "Two or more answers gave different values for one field, and the "
                "earliest window's value is kept. Its ``details`` hold the "
                "``object``'s ID, the field's ``pointer`` in ``domain.json``'s "
                "``value``, its ``property`` and each of the ``values`` with its "
                "``window`` and ``citations``, the kept one first."
            ),
            "### `domain_invalid`",
            _prose(
                "A part of ``domain.json``'s ``value`` that does not fit the domain "
                "schema in use. " + validation + " Its ``details`` hold the "
                "``pointer`` of the value in ``value`` and the ``schema_path`` of the "
                "schema node it fails. ``domain.json`` is written anyway."
            ),
            "### `window_uncited`",
            _prose(
                "The answer used for a window cites none of the window's units, or "
                "any place inside them. A ``null`` answer is listed too. The answer "
                "is not sent back for this. Its ``details`` hold the ``window``'s ID "
                "and the window's units as ``places``. The coverage report also lists "
                "each of these units that no other answer cites, as ``uncited``."
            ),
            "### `section_uncited`",
            _prose(
                "A section of the outline, or the text before the first heading, for "
                "which the coverage report lists a place that ``domain.json`` cites "
                "in part or not at all. Places the notes leave out are not counted, "
                "since the domain schema chose to leave them out. Nothing is sent "
                "back for this. Its ``details`` hold the "
                "section's heading ``unit``, ``null`` for the text before the first "
                "heading, its ``heading_path``, and the IDs and sorted page indexes "
                "of the places listed (``places``, ``pages``). The issue is on the "
                "first page of its first listed place. A re-merge from the saved "
                "answers writes these issues again, with no request."
            ),
            "### `verifier`",
            _prose(
                "A problem projection's verifier found in a window's answer whose "
                "correction is not used, because it gave none or its correction "
                "failed a check. Its ``details`` hold the answer ``file`` in "
                "``projection/``, the answer's ``kind``, which is ``window``, the "
                "``window``'s ID, and the ``ref`` the problem names: a JSON Pointer "
                'into the answer\'s value, which is ``""`` for the root, a place, or '
                "``null`` when the problem is about nothing in particular."
            ),
        ]
    )
    return _Page(
        body=body,
        description=(
            "How projection places the document's content in windows, the checks "
            "every answer goes through, how the answers are merged, and "
            "projection's review issues."
        ),
        name="projection-checks",
        order=21,
        title="Projection checks",
    )


def python_api_page() -> _Page:
    """Describe the functions, classes and errors ``pydelity`` exports.

    Returns
    -------
    _Page
        The page.
    """

    names = [name for name in pydelity.__all__ if name != "__version__"]
    functions = [name for name in names if inspect.isfunction(getattr(pydelity, name))]
    with_async = sorted(name for name in functions if f"a{name}" in functions)

    def order(name: str) -> tuple[str, bool]:
        """Sort each async function right after its sync form, such as `run`, `arun`.

        Parameters
        ----------
        name
            The function's name.

        Returns
        -------
        tuple[str, bool]
            The sync form's name, then whether this is the async form.
        """

        is_async = name.startswith("a") and name[1:] in with_async
        return (name[1:] if is_async else name, is_async)

    functions.sort(key=order)
    classes = sorted(name for name in names if name not in functions)

    sections = [_function_section(name, getattr(pydelity, name)) for name in functions]
    class_items = []
    for name in classes:
        summary, _ = _docstring_parts(getattr(pydelity, name).__doc__)
        link = _CLASS_PAGES.get(name)
        label = f"[`{name}`](../{link}/)" if link else f"`{name}`"
        class_items.append(f"- {label}: {_prose(summary.split(chr(10) * 2)[0])}")
    body = "\n\n".join(
        [
            _prose(
                "``import pydelity`` gives these functions and classes. "
                + _series([f"``{name}``" for name in with_async])
                + " also have async forms, named with an ``a`` prefix, to await in "
                "code that runs an event loop."
            ),
            "## Functions",
            *sections,
            "## Classes and errors",
            "\n".join(class_items),
        ]
    )
    return _Page(
        body=body,
        description="The functions, classes and errors the pydelity package exports.",
        name="python-api",
        order=3,
        title="Python API",
    )


def schema_checks_page() -> _Page:
    """Describe the domain schema's checks, the keywords it accepts and its issues.

    Returns
    -------
    _Page
        The page.
    """

    nodes, sources = _docstring_parts(schema_checks.__doc__)[0].split("\n\n")[1:3]
    checks = [
        f"### `{name}`\n\n{_prose(_check_text(check.__doc__))}"
        for name, check in schema_checks.CHECKS.items()
    ]
    keywords = _series(
        [f"``{keyword}``" for keyword in schema_checks.ACCEPTED_KEYWORDS]
    )
    other_text = json.dumps(schema_checks.OTHER_TEXT_SCHEMA, indent=2)
    body = "\n\n".join(
        [
            _prose(nodes),
            _prose(sources),
            _prose(
                "A schema the user gave or edited that fails a check stops the run "
                "with ``ConfigError`` before any request, and the message lists every "
                "problem. "
                + _retry_rule("advanced.schema.check_retries", shown="the document")
                + " Each check a kept proposal or mapping still fails becomes a review "
                "issue. A proposed schema that still "
                "holds ``NaN`` or an infinity at the last attempt is not usable, "
                "since JSON cannot hold them, and the run stops with ``SchemaError``."
            ),
            _prose(
                "While the domain schema's verifier is on (``advanced.schema.verify``, "
                "or ``verify``), it reviews each proposal or mapping no verifier has "
                "reviewed, the saved ones included. Its correction is used in place "
                "of the answer when it passes every check of the answer's kind. "
                "Otherwise the answer is used."
            ),
            _prose(
                "Every review issue of the domain schema has ``schema`` as its "
                "``step`` and no item, and only a ``section_left_out`` issue has a "
                "page. Each is listed in ``schema_notes.json``'s ``issues`` and in "
                "``run.json``'s ``review``."
            ),
            "## Accepted keywords",
            _prose(
                f"A domain schema uses only the JSON Schema keywords {keywords}, and "
                "annotations whose names start with ``x-``. pydelity reads two "
                "annotations of its own. ``x-key`` says how the objects in an array "
                "of objects are told apart, either by a list of their fields or, "
                'with the string ``"position"``, by where they sit in the document. A '
                "proposed schema's key fields hold values the document prints, as "
                "the ``printed_keys`` check describes. A schema the user gave or "
                "edited may key by any fields its items require. ``x-verbatim`` "
                "marks a string copied word for word from the document. Other "
                "annotations are kept as they are."
            ),
            "## The `other_text` property",
            _prose(
                "Every proposed schema has an ``other_text`` property at its root, "
                "and a record type may have one of its own. It holds text that fits "
                "none of the schema's record types. Each has this schema, apart from "
                "descriptions and annotations other than ``x-key`` and "
                "``x-verbatim``."
            ),
            f"```json\n{other_text}\n```",
            "## Checks",
            *checks,
            "## Reading a schema file",
            _prose(
                "The file the ``schema`` setting names, or an edited "
                "``schema_proposed.json``, is read before the checks, without "
                "being changed. "
                # The summary line is left out, since the reading rules follow it.
                + _check_text(schema_checks.read_schema_file.__doc__).split("\n\n")[1]
            ),
            "## Other review issues",
            "### `section_left_out`",
            _prose(
                "A section of the outline that the proposal or mapping used leaves "
                "out of the schema, with a null ``path``. It never sends an answer "
                "back. It is on the review list before projection runs, so it can be "
                "checked before projection's requests. Its ``details`` hold the "
                "section's heading "
                "``unit``, its ``heading_path``, the ``pages`` of its heading and of "
                "every unit whose innermost section it is, and the ``reason`` the "
                "answer gives. Its page is the first of those pages. The text before "
                "the first heading gets no such issue."
            ),
            "### `verifier`",
            _prose(
                "A problem the domain schema's verifier found in a proposal or "
                "mapping whose correction is not used, because it gave none or its "
                "correction failed a check. Its ``details`` hold the answer ``file`` "
                "in ``schema/``, the answer's ``kind``, ``proposal`` or ``mapping``, "
                "and the ``ref`` the problem names. A ``ref`` is a section's heading "
                "unit ID, a unit or box ID, ``before_first_heading``, or a JSON "
                'Pointer, which is ``""`` for the root.'
            ),
        ]
    )
    return _Page(
        body=body,
        description=(
            "The checks every domain schema goes through, the keywords it may use, "
            "and the domain schema's review issues."
        ),
        name="schema-checks",
        order=20,
        title="Domain schema checks",
    )


def survey_checks_page() -> _Page:
    """Describe the survey's checks C1 to C8, its hints and its verifier issue.

    Returns
    -------
    _Page
        The page.
    """

    checks = []
    for name, function in inspect.getmembers(validators, inspect.isfunction):
        text, _ = _docstring_parts(function.__doc__)
        match = re.match(r"(C\d+): (.*)", text, flags=re.DOTALL)
        if name.startswith("check_") and match:
            label, rest = match.groups()
            checks.append(
                (
                    int(label[1:]),
                    f"### {label}\n\n{_prose(rest[:1].upper() + rest[1:])}",
                )
            )
    hints = [
        f"### `{name}`\n\n{_prose(_check_text(hint.__doc__))}"
        for name, hint in validators.HINTS.items()
    ]
    body = "\n\n".join(
        [
            _prose(
                "Each survey answer goes through checks C1 to C8 and is compared with "
                "the hints. "
                + _retry_rule("advanced.survey.check_retries", shown=None)
                + " When the survey's verifier is on (``advanced.survey.verify``, or "
                "``verify``), it reviews the accepted answer and may give a corrected "
                "one, which goes through the same checks and is sent back to the "
                "verifier in the same way. The correction replaces the answer only "
                "when it "
                "passes every check. Each check still failing on the kept answer "
                "becomes a review issue."
            ),
            "## Checks",
            *(text for _, text in sorted(checks)),
            "## Hints",
            _prose(
                "A hint compares the answer with what the probe measured, which can "
                "be wrong, so the model's reading of the PDF decides. A hint "
                "difference never sends an answer back and never stops a run. "
                "``pdf_survey.json``'s ``hints`` holds each hint's differences on the "
                "kept answer. Each difference is a review issue, unless the verifier "
                "passed the answer or its correction was kept."
            ),
            *hints,
            "## Other review issues",
            "### `verifier`",
            _prose(
                "A problem the survey's verifier found when its correction was not "
                "kept, because it gave no correction or its correction failed a check. "
                "The issue gives the problem's category and, when the problem is about "
                "one page, that page."
            ),
        ]
    )
    return _Page(
        body=body,
        description=(
            "The checks every survey answer goes through, the hints it is compared "
            "with, and the survey verifier's review issues."
        ),
        name="survey-checks",
        order=15,
        title="Survey checks",
    )


def translation_checks_page() -> _Page:
    """Describe translation's checks and its other review issue.

    Returns
    -------
    _Page
        The page.
    """

    translations = _prose(_check_text(translation_checks.check_translations.__doc__))
    body = "\n\n".join(
        [
            _prose(
                "Translation asks its model about two kinds of answer: the "
                "translations of a batch of texts and, while ``plain_text`` is on, "
                "the plain versions of a batch of translations. Each answer, from "
                "the model or in a verifier's correction, goes through the check for "
                "its kind. "
                + _retry_rule("advanced.translation.check_retries", shown=None)
                + " The last answer is used, and each failure about a text the "
                "document holds becomes a review issue. A text the batch gives no "
                "translation "
                "or plain version keeps none."
            ),
            _prose(
                "While translation's verifier is on (``advanced.translation.verify``, "
                "or ``verify``), it reviews every answer used right after the answer "
                "is accepted. Its correction is used in place of the answer when it "
                "passes the check. Otherwise the answer is used."
            ),
            _prose(
                "Every review issue of translation has ``translation`` as its "
                "``step`` and is listed in ``document.json``'s ``issues``, after "
                "assembly's. Its ``details`` name the answer file in ``translation/`` "
                "as ``file`` and the answer's ``kind``: ``translation`` or "
                "``plain``."
            ),
            "## Checks",
            f"### `translations`\n\n{translations}",
            _prose(
                "Nothing checks what a translation says. Each list entry and table "
                "cell is a text of its own, so a list or table keeps its entries and "
                "cells."
            ),
            "### `plain_versions`",
            _prose(
                "Assembly's check, described on "
                "[Assembly checks](../assembly-checks/#plain_versions), on the plain "
                "versions of a batch of translations."
            ),
            "## Other review issue",
            "### `verifier`",
            _prose(
                "A problem translation's verifier found in an answer whose "
                "correction is not used, because it gave none or its correction "
                "failed the check. The issue is on the first unit that holds the "
                "text the problem's ``ref`` names, and on no page when it names no "
                "text sent."
            ),
        ]
    )
    return _Page(
        body=body,
        description=(
            "The checks every translation answer goes through and the other review "
            "issue translation records."
        ),
        name="translation-checks",
        order=19,
        title="Translation checks",
    )


if __name__ == "__main__":
    sys.exit(main())
