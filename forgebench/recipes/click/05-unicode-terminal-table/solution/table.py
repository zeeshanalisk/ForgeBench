from __future__ import annotations
import re
import unicodedata

_ANSI_RE = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")
_VALID_ALIGNMENTS = {"left", "right", "center"}


def display_width(value):
    """Return terminal-cell width, ignoring ANSI SGR/control sequences."""
    text = _ANSI_RE.sub("", str(value))
    width = 0
    for char in text:
        if char == "\t":
            width += 4 - (width % 4)
        elif unicodedata.combining(char):
            continue
        elif unicodedata.category(char).startswith("C"):
            continue
        elif unicodedata.east_asian_width(char) in {"F", "W"}:
            width += 2
        else:
            width += 1
    return width


def _pad(value, width, alignment):
    text = str(value)
    gap = max(0, width - display_width(text))
    if alignment == "right":
        return " " * gap + text
    if alignment == "center":
        left = gap // 2
        return " " * left + text + " " * (gap - left)
    return text + " " * gap


def render_table(headers, rows, *, alignments=None, separator="  "):
    """Render a deterministic plain-text table with ANSI/Unicode-aware padding."""
    headers = tuple(str(x) for x in headers)
    rows = [tuple(str(x) for x in row) for row in rows]
    if not headers:
        raise ValueError("at least one header is required")
    count = len(headers)
    if any(len(row) != count for row in rows):
        raise ValueError("every row must contain the same number of cells as headers")
    if "\n" in separator or "\r" in separator:
        raise ValueError("separator must be a single-line string")
    if alignments is None:
        alignments = ("left",) * count
    else:
        alignments = tuple(alignments)
        if len(alignments) != count:
            raise ValueError("alignments must contain one value per column")
        if any(value not in _VALID_ALIGNMENTS for value in alignments):
            raise ValueError("alignments must be left, right, or center")
    matrix = [headers, *rows]
    widths = [max(display_width(row[i]) for row in matrix) for i in range(count)]
    render = lambda row: separator.join(_pad(row[i], widths[i], alignments[i]) for i in range(count)).rstrip()
    lines = [render(headers)]
    rule = "+".join("-" * width for width in widths)
    lines.append(rule)
    lines.extend(render(row) for row in rows)
    return "\n".join(lines)
