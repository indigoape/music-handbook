"""The five shapes and the key change at a fixed spot (book: "Set-up" to "The five shapes")."""

from __future__ import annotations

from .fifths import phi
from .pitch import MINOR_PENTATONIC
from .tuning import Tuning, open_offsets

Position = tuple[int, int]
"""``(string, fret)``; string 0 is the low E."""

SHAPES = (1, 2, 3, 4, 5)
FIFTHS_ORDER = (4, 1, 3, 5, 2)
"""The shapes at one spot, in order of rising key (Proposition "five shapes at one spot")."""

_LOW_E = 4
_GAPS = (3, 2, 2, 3, 2)  # steps between consecutive minor pentatonic degrees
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


def degree(shape: int) -> int:
    """D_shape, the scale degree the anchor of shape ``shape`` sits on."""
    return MINOR_PENTATONIC[shape - 1]


def c(shape: int) -> int:
    """c_shape = phi(D_shape), taken in -6..5: (0, -3, -1, 1, -2) for shapes 1..5."""
    x = phi(degree(shape))
    return x - 12 if x > 6 else x


def anchor_pitch(key: int, shape: int) -> int:
    """Pitch class of the anchor of shape ``shape`` (1..5) of key ``key``: ``key + D_shape``."""
    return (key + degree(shape)) % 12


def anchor_fret(key: int, shape: int) -> int:
    """Fret on the low E string (standard or all-fourths) of the anchor, in 1..12."""
    return (anchor_pitch(key, shape) - _LOW_E - 1) % 12 + 1


def key_for_anchor(anchor: int, shape: int) -> int:
    """Key whose shape ``shape`` has the given anchor: ``anchor - D_shape``."""
    return (anchor - degree(shape)) % 12


def key_change(i: int, j: int) -> int:
    """Semitones the key rises going from shape ``i`` to shape ``j`` at a fixed spot, 0..11."""
    return (degree(i) - degree(j)) % 12


def key_change_fifths(i: int, j: int) -> int:
    """Fifths moved going from shape ``i`` to shape ``j``: ``c_i - c_j`` with ``c = phi(D)``."""
    return c(i) - c(j)


def key_change_table() -> tuple[tuple[int, ...], ...]:
    """5x5 table of fifths, ``table[i - 1][j - 1] == key_change_fifths(i, j)``; diagonal 0."""
    return tuple(tuple(key_change_fifths(i, j) for j in SHAPES) for i in SHAPES)


def change_label(k: int) -> str:
    """Interval name for a key change of ``k`` fifths, 0 <= |k| <= 5.

    ``0`` is ``"unison"``; otherwise ``"<name> <up|down>"`` with name one of
    ``P5 P4 M2 m3 M3 m2``, for example ``+1 -> "P5 up"`` and ``+3 -> "m3 down"``.
    """
    try:
        return _LABELS[k]
    except KeyError:
        raise ValueError(f"no interval label for {k} fifths; need -5..5") from None


def shapes_at_spot(anchor: int) -> list[tuple[int, int]]:
    """The five ``(shape, key)`` pairs playable at ``anchor``, in order of rising key."""
    return [(s, key_for_anchor(anchor, s)) for s in FIFTHS_ORDER]


def shape_positions(key: int, shape: int, tun: Tuning) -> list[Position]:
    """The 12 ``(string, fret)`` positions of a shape, low note to high note.

    Two notes per string, string 0 first. The notes are consecutive scale notes going up from
    the anchor on string 0 at ``anchor_fret(key, shape)``; frets are unreduced integers.
    """
    offsets = open_offsets(tun)
    height = offsets[0] + anchor_fret(key, shape)
    out: list[Position] = []
    for n in range(12):
        string = n // 2
        out.append((string, height - offsets[string]))
        height += _GAPS[(shape - 1 + n) % 5]
    return out
