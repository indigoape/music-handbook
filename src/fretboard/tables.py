"""The book's computed tables, as Markdown (pipe tables) for Quarto code cells."""

from __future__ import annotations

from . import cost, fifths, pitch, shapes, walk
from .fifths import phi, semitones_for_fifths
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


# --- Part 3: the sixth-diminished scales ---------------------------------------------------------

_SD_INTERVALS = {
    0: "unison",
    1: "up a fifth / up a fourth",
    2: "up / down a whole step",
    3: "down / up a minor third",
    4: "up / down a major third",
    5: "down / up a semitone",
    6: "tritone",
}
_DEGREE_NAMES = {0: "1", 2: "2", 3: "♭3", 4: "3", 5: "4", 7: "5", 8: "♭6", 9: "6", 11: "7"}


def _sd_scale(minor: bool):
    return pitch.minor_sixth_diminished if minor else pitch.sixth_diminished


def sd_cost(*, minor: bool = False) -> str:
    """Cost of moving the (minor) sixth-diminished scale on C by k fifths, |k| = 0..6.

    Shared and changed notes, and the smallest total semitone motion (``cost.min_motion``), for
    +k and -k; the two signs agree, which the table checks rather than assumes.
    """
    scale = _sd_scale(minor)
    rows = ["| $k$ | interval | from C | shared | changed | motion |", "|--:|:--|:--|:-:|:-:|:-:|"]
    for k in range(7):
        ends = (k, -k) if 0 < k < 6 else (k,)
        stats = set()
        for e in ends:
            other = scale(semitones_for_fifths(e))
            shared = cost.shared_notes(scale(0), other)
            stats.add((shared, 8 - shared, cost.min_motion(scale(0), other)))
        if len(stats) != 1:
            raise AssertionError(f"+{k} and -{k} fifths cost differently")
        ((shared, changed, motion),) = stats
        sign = "\\pm" if 0 < k < 6 else ""
        to = " / ".join(NAMES[semitones_for_fifths(e)] for e in ends)
        rows.append(
            f"| ${sign}{k}$ | {_SD_INTERVALS[k]} | {to} | {shared} | {changed} | {motion} |"
        )
    return "\n".join(rows)


def sd_keys_at_spot(anchor: int = 9, *, minor: bool = False) -> str:
    """The eight (minor) sixth-diminished keys at one anchor: degree, key and fifths coordinate."""
    rows = [
        "| degree $d$ under the anchor | key $n = p - d$ | scale | $\\varphi(n)$ |",
        "|:-:|:-:|:--|:-:|",
    ]
    for d, n in shapes.sd_keys_at_spot(anchor, minor=minor):
        name = f"{NAMES[n]}{'m' if minor else ''}6 diminished"
        rows.append(f"| {_DEGREE_NAMES[d]} ($d={d}$) | ${n}$ | {name} | ${phi(n)}$ |")
    return "\n".join(rows)


def sd_shape_matrix(*, minor: bool = False) -> str:
    """Shapes d_i -> d_j at one spot: key change d_i - d_j semitones, shared notes in brackets.

    Moves that share six notes, the most possible, are in bold.
    """
    scale = _sd_scale(minor)
    degrees = [d for d, _ in shapes.sd_keys_at_spot(0, minor=minor)]
    head = "| from \\\\ to | " + " | ".join(_DEGREE_NAMES[d] for d in degrees) + " |"
    rows = [head, "|:-:|" + ":-:|" * len(degrees)]
    for di in degrees:
        cells = []
        for dj in degrees:
            if di == dj:
                cells.append("$\\cdot$")
                continue
            t = (di - dj) % 12
            shared = cost.shared_notes(scale(0), scale(t))
            cell = f"{t} ({shared})"
            cells.append(f"**{cell}**" if shared == 6 else cell)
        rows.append(f"| **{_DEGREE_NAMES[di]}** | " + " | ".join(cells) + " |")
    return "\n".join(rows)


def scale_families() -> str:
    """The Afterword's survey: each scale's steps, size, number of keys and longest fifths run."""
    families = (
        ("pentatonic $P_n$", pitch.pentatonic),
        ("major $M_n$", pitch.major_scale),
        ("natural minor", lambda n: pitch.major_scale(n + 3)),
        ("sixth-diminished $S_n$", pitch.sixth_diminished),
        ("minor sixth-diminished", pitch.minor_sixth_diminished),
        ("harmonic minor", pitch.harmonic_minor),
        ("whole-tone", pitch.whole_tone),
        ("octatonic", pitch.octatonic),
    )
    rows = [
        "| scale | pitch classes for $n = 0$ | notes | different keys | longest run in fifths |",
        "|:--|:--|:-:|:-:|:-:|",
    ]
    for name, scale in families:
        notes = scale(0)
        steps = ", ".join(str(x) for x in sorted(notes))
        keys = len({scale(n) for n in range(12)})
        rows.append(f"| {name} | {steps} | {len(notes)} | {keys} | {fifths.longest_run(notes)} |")
    return "\n".join(rows)
