"""The book's computed tables, as Markdown (pipe tables) for Quarto code cells."""

from __future__ import annotations

import itertools
from collections.abc import Iterable, Sequence

from . import cost, fifths, pitch, shapes, song, walk
from .fifths import phi, semitones_for_fifths
from .figures import NAMES, key_fifths, key_name, spell
from .pitch import (
    MAJOR,
    MODE_NAMES,
    major_scale,
    mode_home,
    mode_intervals,
    mode_major_root,
    mode_name,
    relative_minor,
    signature_notes,
)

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


# --- Part 2: the major scale and its modes ------------------------------------------------------


def _m_tex(n: int) -> str:
    """LaTeX for M_n without the dollars, braces only for two digits."""
    return f"M_{n}" if n < 10 else f"M_{{{n}}}"


def _m_name(n: int) -> str:
    """LaTeX name of M_n."""
    return f"${_m_tex(n)}$"


def _num(k: int) -> str:
    """``k`` in maths, with a sign unless it is 0: ``$+1$``, ``$0$``, ``$-5$``."""
    return f"${k:+d}$" if k else "$0$"


def _row(cells: list[str]) -> str:
    """One pipe-table row; an empty last cell is written ``| |``."""
    return "| " + " | ".join(cells).rstrip() + " |"


_M_INTERVALS = (
    "unison",
    "up a fifth / up a fourth",
    "up / down a whole step",
    "down / up a minor third",
    "up / down a major third",
    "down / up a semitone",
    "a tritone",
)
"""The interval of a move of k and -k fifths, k = 0..6, as ``tbl-cost`` words it."""


def major_cost() -> str:
    """Cost of moving C major (M_0) by k fifths, k = 0..6, the tritone included (P2)."""
    rows = [
        "| $k$ | interval | from $M_0$ | key | shared | changed | motion |",
        "|--:|:--|:--|:--|:-:|:-:|:-:|",
    ]
    c_major = major_scale(0)
    for k, interval in enumerate(_M_INTERVALS):
        ks = (k,) if k in (0, 6) else (k, -k)
        sets = "$" + "/".join(_m_tex(semitones_for_fifths(j)) for j in ks) + "$"
        keys = " / ".join(key_name(j) for j in ((6, -6) if k == 6 else ks))
        other = major_scale(semitones_for_fifths(k))
        shared = cost.shared_notes(c_major, other)
        label = f"$\\pm{k}$" if len(ks) == 2 else f"${k}$"
        cells = [label, interval, sets, keys, str(shared), str(7 - shared)]
        rows.append(_row([*cells, str(cost.min_motion(c_major, other))]))
    return "\n".join(rows)


def key_signatures() -> str:
    """The fifteen key signatures, k = -7..7, with the major and relative minor keys (P3)."""
    rows = ["| $k$ | major | minor | sharps or flats |", "|--:|:--|:--|:--|"]
    for k in range(-7, 8):
        step = 1 if k > 0 else -1
        altered = " ".join(spell(x + step, k) for x in signature_notes(k)) or "none"
        minor = spell(relative_minor(7 * k), k)
        rows.append(_row([_num(k), key_name(k), minor, altered]))
    return "\n".join(rows)


def modes_of(n: int = 0) -> str:
    """The seven modes of M_n, Lydian to Locrian: the window read from left to right (P4)."""
    rows = ["| mode | home | degree | place | steps above home |", "|:--|:--|:-:|:-:|:--|"]
    k = key_fifths(n)
    for place, mode in enumerate(MODE_NAMES, start=-1):
        home = mode_home(n, mode)
        degree = MAJOR.index((home - n) % 12) + 1
        steps = " ".join(str(d) for d in mode_intervals(mode))
        rows.append(_row([mode, spell(home, k), str(degree), f"${place}$", steps]))
    return "\n".join(rows)


def _degree(offset: int) -> str:
    """Name of a step above the home note against the major scale: 4, ♭7, ♯4."""
    if offset in MAJOR:
        return str(MAJOR.index(offset) + 1)
    return "♭" + str(MAJOR.index((offset + 1) % 12) + 1)


def modes_on(home: int = 0) -> str:
    """The seven modes on one natural home note, Lydian to Locrian, one fifth down each (P5).

    Each row names the set M_n behind the mode, its major key, the notes from ``home`` and the
    one note lowered a semitone from the row before. ``ValueError`` if ``home`` is not natural.
    """
    if home % 12 not in major_scale(0):
        raise ValueError(f"modes_on needs a natural home note, not {home}")
    rows = [
        f"| mode on {spell(home, 0)} | set | major key | notes | lowered |",
        "|:--|:--|:--|:--|:--|",
    ]
    first = phi(home) - 12 if phi(home) > 5 else phi(home)  # F..B is -1..5
    prev: tuple[int, ...] = ()
    for i, mode in enumerate(MODE_NAMES):
        k = first + 1 - i  # Lydian is one fifth above Ionian, Locrian five below
        steps = mode_intervals(mode)
        notes = " ".join(spell(home + d, k) for d in steps)
        lowered = ""
        if prev:
            (old,) = set(prev) - set(steps)
            name = "♯" + _degree(old - 1) if old not in MAJOR else _degree(old)
            lowered = f"{name} $\\to$ {_degree(old - 1)}"
        n = mode_major_root(home, mode)
        rows.append(_row([mode, _m_name(n), key_name(k), notes, lowered]))
        prev = steps
    return "\n".join(rows)


def major_spot(anchor: int = 0) -> str:
    """The seven major scales at one anchor, in order of rising key, with the mode heard there (P7).

    ``k`` is the key change in fifths from shape 1, ``c_1 - c_d``.
    """
    head = "| shape | set | major key | mode from {} | $c_d$ | $k$ from shape 1 |"
    rows = [head.format(spell(anchor, 0) if anchor % 12 in major_scale(0) else NAMES[anchor])]
    rows.append("|:-:|:--|:--|:--|:-:|:-:|")
    for shape, n in shapes.m_shapes_at_spot(anchor):
        cells = [str(shape), _m_name(n), key_name(key_fifths(n)), mode_name(n, anchor)]
        k = shapes.m_key_change_fifths(1, shape)
        rows.append(_row([*cells, f"${shapes.m_c(shape)}$", _num(k)]))
    return "\n".join(rows)


def major_key_change_matrix() -> str:
    """The 7x7 table of key changes in fifths, ``c_i - c_j``; the tritone pair is in bold (P7)."""
    head = "| from \\\\ to | " + " | ".join(str(j) for j in shapes.M_SHAPES) + " |"
    rows = [head, "|:-:|" + ":-:|" * len(shapes.M_SHAPES)]
    for i in shapes.M_SHAPES:
        cells = []
        for j in shapes.M_SHAPES:
            k = shapes.m_key_change_fifths(i, j)
            cells.append("$\\cdot$" if k == 0 else f"**{_num(k)}**" if abs(k) == 6 else _num(k))
        rows.append(_row([f"**{i}**", *cells]))
    return "\n".join(rows)


def major_circle_walk(n: int = 0, shape: int = 1, steps: int = 7) -> str:
    """Walk up a fifth and up three shapes at a time from shape ``shape`` of M_n (P9).

    Keys are spelled with sharps added one per step; the first fret that rises is in bold.
    """
    stops = walk.m_walk(n, shape, steps)
    k0 = key_fifths(n)
    frets = []
    for i, stop in enumerate(stops):
        rose = i > 0 and stop.anchor_fret > stops[i - 1].anchor_fret
        frets.append(f"**{stop.anchor_fret}**" if rose else str(stop.anchor_fret))
    rows = [
        "| | " + " | ".join(_m_name(s.key) for s in stops) + " |",  # unlabelled: within 72
        "|:--|" + ":-:|" * len(stops),
        _row(["major key", *(key_name(k0 + i) for i in range(len(stops)))]),
        _row(["shape", *(str(s.shape) for s in stops)]),
        _row(["anchor fret", *frets]),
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


# --- The song chapter ----------------------------------------------------------------------------

_TRIADS = {frozenset({0, 4, 7}): "major", frozenset({0, 3, 7}): "minor"}


def _triad(chord: frozenset[int]) -> tuple[int, str] | None:
    """Root and kind of a major or minor triad, or None for any other set."""
    for root in sorted(chord):
        kind = _TRIADS.get(frozenset((x - root) % 12 for x in chord))
        if kind is not None:
            return root, kind
    return None


def _spelled(notes: frozenset[int], home: int = 9) -> str:
    """Note names, a triad from its root up, anything else in order from ``home``."""
    triad = _triad(notes) if len(notes) == 3 else None
    start = triad[0] if triad else home
    return " ".join(_MINOR_NAMES[x] for x in sorted(notes, key=lambda x: (x - start) % 12))


def melody_notes(counts: dict[int, int], against: frozenset[int], name: str) -> str:
    """Each melody pitch class, how many notes have it, and whether the scale ``against`` has it."""
    rows = [f"| note | $x$ | times | in {name} |", "|:--|:-:|:-:|:-:|"]
    for x, times in sorted(counts.items()):
        rows.append(f"| {_MINOR_NAMES[x]} | {x} | {times} | {'yes' if x in against else 'no'} |")
    inside = sum(times for x, times in counts.items() if x in against)
    rows.append(f"| all | | {sum(counts.values())} | {inside} |")
    return "\n".join(rows)


def chord_changes(symbols: Sequence[str], chords: Sequence[Iterable[int]]) -> str:
    """Each different chord change once, in the order first made: times, cost and key change.

    Shared notes, motion and ``k`` come from ``song.chord_change_costs``; ``k`` is "none" when the
    two chords are of different kinds (a minor and a major triad), which have no key-change reading.
    """
    chords = [frozenset(c) for c in chords]
    if len(symbols) != len(chords):
        raise ValueError("chord_changes needs one pitch-class set for each chord symbol")
    pairs = list(itertools.pairwise(symbols))
    changes = song.chord_change_costs(chords)
    rows = [
        "| change | times | shared | motion | $k$ | as a key change |",
        "|:--|:-:|:-:|:-:|:-:|:--|",
    ]
    seen = set()
    for i, ((a, b), change) in enumerate(zip(pairs, changes, strict=True)):
        if (a, b) in seen:
            continue
        seen.add((a, b))
        if change.k is None:
            kinds = [_triad(c) for c in (chords[i], chords[i + 1])]
            if all(kinds):
                words, k = f"{kinds[0][1]} to {kinds[1][1]}", "none"
            else:
                words, k = "different chords", "none"
        elif change.k == 0:
            words, k = "same chord", _num(0)
        else:
            words, k = shapes.change_label(change.k), _num(change.k)
        times = pairs.count((a, b))
        rows.append(
            f"| {a} $\\to$ {b} | {times} | {change.shared} | {change.motion} | {k} | {words} |"
        )
    return "\n".join(rows)


def song_scales(
    rows: Sequence[tuple[str, Iterable[int]]], scales: Sequence[tuple[str, frozenset[int]]]
) -> str:
    """Each ``(name, notes)`` row against each ``(name, scale)``: "yes", or "no" and the gaps.

    Missing notes are named as A minor spells them (F♯, G♯).
    """
    out = [
        "| | notes | " + " | ".join(name for name, _ in scales) + " |",
        "|:--|:--|" + ":-:|" * len(scales),
    ]
    for name, row in rows:
        notes = frozenset(row)
        cells = []
        for _, scale in scales:
            missing = notes - scale
            cells.append("yes" if not missing else "no " + _spelled(missing))
        out.append(f"| {name} | {_spelled(notes)} | " + " | ".join(cells) + " |")
    return "\n".join(out)
