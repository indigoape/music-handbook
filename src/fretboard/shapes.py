"""The five shapes and the key change at a fixed spot (book: "Set-up" to "The five shapes")."""

from __future__ import annotations

from .tuning import Tuning

Position = tuple[int, int]
"""``(string, fret)``; string 0 is the low E."""


def anchor_pitch(key: int, shape: int) -> int:
    """Pitch class of the anchor of shape ``shape`` (1..5) of key ``key``: ``key + D_shape``."""
    raise NotImplementedError


def anchor_fret(key: int, shape: int) -> int:
    """Fret on the low E string (standard or all-fourths) of the anchor, in 1..12."""
    raise NotImplementedError


def key_for_anchor(anchor: int, shape: int) -> int:
    """Key whose shape ``shape`` has the given anchor: ``anchor - D_shape``."""
    raise NotImplementedError


def key_change(i: int, j: int) -> int:
    """Semitones the key rises going from shape ``i`` to shape ``j`` at a fixed spot, 0..11."""
    raise NotImplementedError


def key_change_fifths(i: int, j: int) -> int:
    """Fifths moved going from shape ``i`` to shape ``j``: ``c_i - c_j`` with ``c = phi(D)``."""
    raise NotImplementedError


def key_change_table() -> tuple[tuple[int, ...], ...]:
    """5x5 table of fifths, ``table[i - 1][j - 1] == key_change_fifths(i, j)``; diagonal 0."""
    raise NotImplementedError


def change_label(k: int) -> str:
    """Interval name for a key change of ``k`` fifths, 0 <= |k| <= 5.

    ``0`` is ``"unison"``; otherwise ``"<name> <up|down>"`` with name one of
    ``P5 P4 M2 m3 M3 m2``, for example ``+1 -> "P5 up"`` and ``+3 -> "m3 down"``.
    """
    raise NotImplementedError


def shapes_at_spot(anchor: int) -> list[tuple[int, int]]:
    """The five ``(shape, key)`` pairs playable at ``anchor``, in order of rising key."""
    raise NotImplementedError


def shape_positions(key: int, shape: int, tun: Tuning) -> list[Position]:
    """The 12 ``(string, fret)`` positions of a shape, low note to high note.

    Two notes per string, string 0 first. The notes are consecutive scale notes going up from
    the anchor on string 0 at ``anchor_fret(key, shape)``; frets are unreduced integers.
    """
    raise NotImplementedError
