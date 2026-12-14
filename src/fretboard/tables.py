"""The book's computed tables, as Markdown (pipe tables) for Quarto code cells."""

from __future__ import annotations

from . import shapes, walk
from .figures import NAMES
from .pitch import relative_minor

_ARROWS = {"up": "$\\uparrow$", "down": "$\\downarrow$"}
_MINOR_NAMES = tuple("G♯" if x == 8 else name for x, name in enumerate(NAMES))
"""Minor key names as the walk table spells them (G♯ minor rather than A♭ minor)."""


def _set_name(n: int) -> str:
    """LaTeX name of P_n, braces only for two digits (keeps pipe-table rows within 72 columns)."""
    return f"$P_{n}$" if n < 10 else f"$P_{{{n}}}$"


def _signed(k: int) -> str:
    return f"${k:+d}$"


def _change_cell(k: int) -> str:
    """One cell of a key-change table: a dot for no change, else ``k`` and its interval."""
    if k == 0:
        return "$\\cdot$"
    if k == 6:
        return f"{_signed(k)} TT"
    name, direction = shapes.change_label(k).split()
    return f"{_signed(k)} {name}{_ARROWS[direction]}"


def _fifths_matrix(table: tuple[tuple[int, ...], ...]) -> str:
    head = "| from \\\\ to | " + " | ".join(str(j) for j in shapes.SHAPES) + " |"
    rule = "|:-:|" + ":-:|" * len(shapes.SHAPES)
    rows = [head, rule]
    for i, row in zip(shapes.SHAPES, table, strict=True):
        rows.append(f"| **{i}** | " + " | ".join(_change_cell(k) for k in row) + " |")
    return "\n".join(rows)


def key_change_matrix() -> str:
    """The 5x5 table of key changes in fifths, ``k = c_i - c_j``, with the interval beside each."""
    return _fifths_matrix(shapes.key_change_table())


def moving_anchor_table(d: int) -> str:
    """The 5x5 table of key changes in fifths when the anchor moves ``d`` frets (up for d > 0).

    ``k = c_i - c_j + 7d`` (mod 12) in -5..6, laid out as ``key_change_matrix()``, which it
    equals at ``d = 0``. The tritone, ``k = +6``, is written ``$+6$ TT``.
    """
    return _fifths_matrix(shapes.move_key_change_table(d))


def circle_walk(n: int = 0, shape: int = 1, steps: int = 6) -> str:
    """Walk up a fifth and up two shapes at a time from shape ``shape`` of P_n.

    Each stop is named by its set P_n and by its minor key; the first fret that drops is in bold.
    """
    stops = walk.p_walk(n, shape, steps)
    frets = []
    for i, stop in enumerate(stops):
        dropped = i > 0 and stop.anchor_fret < stops[i - 1].anchor_fret
        frets.append(f"**{stop.anchor_fret}**" if dropped else str(stop.anchor_fret))
    rows = [
        "| set | " + " | ".join(_set_name(s.key) for s in stops) + " |",
        "|:--|" + ":-:|" * len(stops),
        "| minor key | " + " | ".join(_MINOR_NAMES[relative_minor(s.key)] for s in stops) + " |",
        "| shape | " + " | ".join(str(s.shape) for s in stops) + " |",
        "| anchor fret (low E) | " + " | ".join(frets) + " |",
    ]
    return "\n".join(rows)
