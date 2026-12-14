"""The five shapes and the key change at a fixed spot (book: "Set-up" to "The five shapes").

The major-root functions (``p_*``, where the key ``n`` names the set P_n) hold the logic. The
minor-root functions (key ``r`` is the minor home note, P_{r+3}) are thin wrappers kept for the
tests and callers that use them. Shape numbers belong to the set, not the mode: shape 1 of P_0
is the A minor shape 1 box at frets 5 to 8.
"""

from __future__ import annotations

import itertools

from .fifths import fifths_moved, phi
from .pitch import MINOR_SIXTH_DIMINISHED, SIXTH_DIMINISHED, relative_major, relative_minor
from .tuning import Tuning, open_offsets

Position = tuple[int, int]
"""``(string, fret)``; string 0 is the low E."""

SHAPES = (1, 2, 3, 4, 5)
FIFTHS_ORDER = (4, 1, 3, 5, 2)
"""The shapes at one spot, in order of rising key (Proposition "five shapes at one spot")."""

ANCHOR_OFFSETS: tuple[int, ...] = (-3, 0, 2, 4, 7)
"""a_1..a_5: the anchor of shape s of P_n is n + a_s (shape 1 is on the minor home note)."""

_LOW_E = 4
_GAPS = tuple(
    (b - a) % 12 for a, b in itertools.pairwise((*ANCHOR_OFFSETS, ANCHOR_OFFSETS[0]))
)  # (3, 2, 2, 3, 2): steps from each shape's anchor up to the next shape's
_LABELS = {
    0: "unison",
    1: "P5 up",
    -1: "P4 up",
    2: "M2 up",
    -2: "M2 down",
    3: "m3 down",
    -3: "m3 up",
    4: "M3 up",
    -4: "M3 down",
    5: "m2 down",
    -5: "m2 up",
}


def anchor_offset(shape: int) -> int:
    """a_shape, the anchor's offset from the major root: (-3, 0, 2, 4, 7) for shapes 1..5."""
    return ANCHOR_OFFSETS[shape - 1]


def p_c(shape: int) -> int:
    """c_shape = phi(a_shape) = (3, 0, 2, 4, 1): the anchor's place in the window of P_n.

    The window is phi(P_n) = {7n, ..., 7n + 4}; the anchor of shape s sits at 7n + c_s.
    """
    return phi(anchor_offset(shape))


def p_anchor_pitch(n: int, shape: int) -> int:
    """Pitch class of the anchor of shape ``shape`` (1..5) of P_n: ``n + a_shape``."""
    return (n + anchor_offset(shape)) % 12


def p_anchor_fret(n: int, shape: int) -> int:
    """Fret on the low E string (standard or all-fourths) of that anchor, in 1..12."""
    return (p_anchor_pitch(n, shape) - _LOW_E - 1) % 12 + 1


def p_key_for_anchor(anchor: int, shape: int) -> int:
    """Major root of the set whose shape ``shape`` has the given anchor: ``anchor - a_shape``."""
    return (anchor - anchor_offset(shape)) % 12


def p_shapes_at_spot(anchor: int) -> list[tuple[int, int]]:
    """The five ``(shape, n)`` pairs playable at ``anchor``, in order of rising key."""
    return [(s, p_key_for_anchor(anchor, s)) for s in FIFTHS_ORDER]


def p_shape_positions(n: int, shape: int, tun: Tuning) -> list[Position]:
    """The 12 ``(string, fret)`` positions of shape ``shape`` of P_n, low note to high note.

    Two notes per string, string 0 first. The notes are consecutive scale notes going up from
    the anchor on string 0 at ``p_anchor_fret(n, shape)``; frets are unreduced integers.
    """
    offsets = open_offsets(tun)
    height = offsets[0] + p_anchor_fret(n, shape)
    out: list[Position] = []
    for i in range(12):
        string = i // 2
        out.append((string, height - offsets[string]))
        height += _GAPS[(shape - 1 + i) % 5]
    return out


def key_change(i: int, j: int) -> int:
    """Semitones the key rises going from shape ``i`` to shape ``j`` at a fixed spot, 0..11.

    ``a_i - a_j``, the same whether keys are named by major root or minor home note.
    """
    return (anchor_offset(i) - anchor_offset(j)) % 12


def key_change_fifths(i: int, j: int) -> int:
    """Fifths moved going from shape ``i`` to shape ``j``: ``c_i - c_j`` with ``c = phi(a)``."""
    return p_c(i) - p_c(j)


def key_change_table() -> tuple[tuple[int, ...], ...]:
    """5x5 table of fifths, ``table[i - 1][j - 1] == key_change_fifths(i, j)``; diagonal 0."""
    return tuple(tuple(key_change_fifths(i, j) for j in SHAPES) for i in SHAPES)


def p_key_after_move(n: int, from_shape: int, to_shape: int, d: int) -> int:
    """Major root of the set whose ``to_shape`` is anchored ``d`` frets from ``from_shape`` of P_n.

    Proposition "moving the anchor": the new anchor ``p_anchor_pitch(n, from_shape) + d`` must
    be ``n' + a_to``, so ``n' = n + a_from - a_to + d`` (mod 12). ``d > 0`` is up the neck.
    """
    return p_key_for_anchor(p_anchor_pitch(n, from_shape) + d, to_shape)


def move_key_change(i: int, j: int, d: int) -> int:
    """Semitones the key rises going from shape ``i`` to shape ``j`` ``d`` frets away, 0..11.

    ``a_i - a_j + d``; at ``d = 0`` this is ``key_change(i, j)``.
    """
    return (key_change(i, j) + d) % 12


def move_key_change_fifths(i: int, j: int, d: int) -> int:
    """Fifths moved going from shape ``i`` to shape ``j`` ``d`` frets away, in -5..6.

    ``c_i - c_j + 7d`` (mod 12); each fret up adds 7 fifths, that is takes away 5. The tritone
    is reported as +6, as ``fifths.fifths_moved`` does.
    """
    return fifths_moved(move_key_change(i, j, d))


def move_key_change_table(d: int) -> tuple[tuple[int, ...], ...]:
    """5x5 table, ``table[i - 1][j - 1] == move_key_change_fifths(i, j, d)``.

    At ``d = 0`` it is ``key_change_table()``.
    """
    return tuple(tuple(move_key_change_fifths(i, j, d) for j in SHAPES) for i in SHAPES)


def change_label(k: int) -> str:
    """Interval name for a key change of ``k`` fifths, 0 <= |k| <= 5.

    ``0`` is ``"unison"``; otherwise ``"<name> <up|down>"`` with name one of
    ``P5 P4 M2 m3 M3 m2``, for example ``+1 -> "P5 up"`` and ``+3 -> "m3 down"``.
    """
    try:
        return _LABELS[k]
    except KeyError:
        raise ValueError(f"no interval label for {k} fifths; need -5..5") from None


# --- Part 3: sixth-diminished shapes, named by the scale degree under the anchor -----------------


def sd_keys_at_spot(anchor: int, *, minor: bool = False) -> list[tuple[int, int]]:
    """The eight ``(degree d, key n)`` pairs of sixth-diminished scales containing ``anchor``.

    Degrees ascending, ``n = anchor - d``; the degrees are those of the major sixth-diminished
    scale (0, 2, 4, 5, 7, 8, 9, 11), or of the minor one (0, 2, 3, 5, 7, 8, 9, 11) if ``minor``.
    """
    degrees = MINOR_SIXTH_DIMINISHED if minor else SIXTH_DIMINISHED
    return [(d, (anchor - d) % 12) for d in degrees]


# --- Minor-root wrappers: key r is the minor home note, the set is P_{r+3} -----------------------


def degree(shape: int) -> int:
    """D_shape, the minor-pentatonic degree under the anchor (the anchor of minor key 0)."""
    return anchor_pitch(0, shape)


def c(shape: int) -> int:
    """c_shape = phi(D_shape), taken in -6..5: (0, -3, -1, 1, -2) for shapes 1..5."""
    x = phi(degree(shape))
    return x - 12 if x > 6 else x


def anchor_pitch(key: int, shape: int) -> int:
    """Pitch class of the anchor of shape ``shape`` (1..5) of key ``key``: ``key + D_shape``."""
    return p_anchor_pitch(relative_major(key), shape)


def anchor_fret(key: int, shape: int) -> int:
    """Fret on the low E string (standard or all-fourths) of the anchor, in 1..12."""
    return p_anchor_fret(relative_major(key), shape)


def key_for_anchor(anchor: int, shape: int) -> int:
    """Key whose shape ``shape`` has the given anchor: ``anchor - D_shape``."""
    return relative_minor(p_key_for_anchor(anchor, shape))


def shapes_at_spot(anchor: int) -> list[tuple[int, int]]:
    """The five ``(shape, key)`` pairs playable at ``anchor``, keys as minor home notes."""
    return [(s, relative_minor(n)) for s, n in p_shapes_at_spot(anchor)]


def shape_positions(key: int, shape: int, tun: Tuning) -> list[Position]:
    """The 12 ``(string, fret)`` positions of shape ``shape`` of the minor key ``key``."""
    return p_shape_positions(relative_major(key), shape, tun)
