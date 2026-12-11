"""The book's computed tables, as Markdown (pipe tables) for Quarto code cells."""

from __future__ import annotations

from . import shapes, walk
from .figures import NAMES

_ARROWS = {"up": "$\\uparrow$", "down": "$\\downarrow$"}
_KEY_NAMES = tuple("G♯" if x == 8 else name for x, name in enumerate(NAMES))
"""Key names as the walk table spells them (G♯ minor rather than A♭ minor)."""


def _signed(k: int) -> str:
    return f"${k:+d}$"


def key_change_matrix() -> str:
    """The 5x5 table of key changes in fifths, ``k = c_i - c_j``, with the interval beside each."""
    head = "| from \\\\ to | " + " | ".join(str(j) for j in shapes.SHAPES) + " |"
    rule = "|:-:|" + ":-:|" * len(shapes.SHAPES)
    rows = [head, rule]
    for i, row in zip(shapes.SHAPES, shapes.key_change_table(), strict=True):
        cells = []
        for k in row:
            if k == 0:
                cells.append("$\\cdot$")
            else:
                name, direction = shapes.change_label(k).split()
                cells.append(f"{_signed(k)} {name}{_ARROWS[direction]}")
        rows.append(f"| **{i}** | " + " | ".join(cells) + " |")
    return "\n".join(rows)


def circle_walk(key: int = 9, shape: int = 1, steps: int = 6) -> str:
    """Walk up a fifth and up two shapes at a time; the first fret that drops is in bold."""
    stops = walk.walk(key, shape, steps)
    frets = []
    for n, stop in enumerate(stops):
        dropped = n > 0 and stop.anchor_fret < stops[n - 1].anchor_fret
        frets.append(f"**{stop.anchor_fret}**" if dropped else str(stop.anchor_fret))
    rows = [
        "| key (minor) | " + " | ".join(_KEY_NAMES[s.key] for s in stops) + " |",
        "|:--|" + ":-:|" * len(stops),
        "| shape | " + " | ".join(str(s.shape) for s in stops) + " |",
        "| anchor fret (low E) | " + " | ".join(frets) + " |",
    ]
    return "\n".join(rows)
