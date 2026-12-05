#!/usr/bin/env python3
"""Write coverage_badge.svg with the total test coverage from .coverage.

``just test`` runs it after the tests and the docstring examples pass. It reads the
coverage data with the settings in pyproject.toml, so the badge shows the total of the
report ``just test`` prints, as a whole percent. It prints nothing on success, and
fails when there is no coverage data to report.
"""

# Standard Library
import io
import sys

from pathlib import Path

# Third Party Library
from coverage import Coverage
from coverage.exceptions import CoverageException

# Widths in tenths of a pixel of Verdana at 11 pixels. The badge's text is drawn at
# ten times its size and scaled down by ten, so every position is a whole number.
_DIGIT_WIDTH = 70
_LABEL = "coverage"
_LABEL_BOX_WIDTH = 61
_LABEL_WIDTH = 502
_PERCENT_SIGN_WIDTH = 118

# The value box fits the widest figure, "100%", so every figure gives a badge of the
# same size.
_VALUE_BOX_WIDTH = 43

REPO_ROOT = Path(__file__).resolve().parents[1]

BADGE_PATH = REPO_ROOT / "coverage_badge.svg"
CONFIG_PATH = REPO_ROOT / "pyproject.toml"
DATA_PATH = REPO_ROOT / ".coverage"


def _badge_svg(*, total: str) -> str:
    """Return the SVG text of the badge for a total coverage figure.

    The label sits on grey and the figure on blue whatever its value. The text has no
    date or version, so the same figure always gives the same text.

    Parameters
    ----------
    total
        The total coverage as a whole percent, without the percent sign.

    Returns
    -------
    str
        The SVG text, with LF line endings and a final newline.

    Examples
    --------
    >>> _badge_svg(total="95").splitlines()[1]
    '  <title>coverage: 95%</title>'
    """

    value = f"{total}%"
    text = f"{_LABEL}: {value}"
    width = _LABEL_BOX_WIDTH + _VALUE_BOX_WIDTH
    value_width = _DIGIT_WIDTH * len(total) + _PERCENT_SIGN_WIDTH

    # Text positions are in tenths of a pixel, at the middle of each box.
    label_x = _LABEL_BOX_WIDTH * 5
    value_x = _LABEL_BOX_WIDTH * 10 + _VALUE_BOX_WIDTH * 5

    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="{width}" height="20" role="img" aria-label="{text}">',
        f"  <title>{text}</title>",
        '  <linearGradient id="s" x2="0" y2="100%">',
        '    <stop offset="0" stop-color="#bbb" stop-opacity=".1"/>',
        '    <stop offset="1" stop-opacity=".1"/>',
        "  </linearGradient>",
        '  <clipPath id="r">',
        f'    <rect width="{width}" height="20" rx="3" fill="#fff"/>',
        "  </clipPath>",
        '  <g clip-path="url(#r)">',
        f'    <rect width="{_LABEL_BOX_WIDTH}" height="20" fill="#555"/>',
        f'    <rect x="{_LABEL_BOX_WIDTH}" width="{_VALUE_BOX_WIDTH}" height="20" '
        'fill="#007ec6"/>',
        f'    <rect width="{width}" height="20" fill="url(#s)"/>',
        "  </g>",
        '  <g fill="#fff" text-anchor="middle" '
        'font-family="Verdana,Geneva,DejaVu Sans,sans-serif" '
        'text-rendering="geometricPrecision" font-size="110">',
        f'    <text aria-hidden="true" x="{label_x}" y="150" fill="#010101" '
        f'fill-opacity=".3" transform="scale(.1)" textLength="{_LABEL_WIDTH}">'
        f"{_LABEL}</text>",
        f'    <text x="{label_x}" y="140" transform="scale(.1)" '
        f'textLength="{_LABEL_WIDTH}">{_LABEL}</text>',
        f'    <text aria-hidden="true" x="{value_x}" y="150" fill="#010101" '
        f'fill-opacity=".3" transform="scale(.1)" textLength="{value_width}">'
        f"{value}</text>",
        f'    <text x="{value_x}" y="140" transform="scale(.1)" '
        f'textLength="{value_width}">{value}</text>',
        "  </g>",
        "</svg>",
    ]
    return "\n".join(lines) + "\n"


def _total() -> str:
    """Return the total coverage in .coverage as a whole percent.

    The figure is the one the report's ``TOTAL`` row and
    ``coverage report --format=total`` show, read with the settings in pyproject.toml.

    Returns
    -------
    str
        The total, such as ``"95"``.

    Raises
    ------
    CoverageException
        When .coverage is missing, is not a coverage data file or holds no data.
    """

    cov = Coverage(config_file=str(CONFIG_PATH), data_file=str(DATA_PATH))
    cov.load()
    buffer = io.StringIO()
    cov.report(file=buffer, output_format="total")
    return buffer.getvalue().strip()


def main() -> int:
    """Write coverage_badge.svg from .coverage.

    Returns
    -------
    int
        0 when the badge is written, 1 when there is no coverage data to report.
    """

    try:
        total = _total()
    except CoverageException as error:
        print(f"Cannot write {BADGE_PATH.name}: {error}", file=sys.stderr)
        return 1

    BADGE_PATH.write_text(data=_badge_svg(total=total), encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
