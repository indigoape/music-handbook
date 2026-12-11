"""What a key change costs (book: "What a key change costs", Proposition "One fifth, one note")."""

from __future__ import annotations

from collections.abc import Iterable


def shared_notes(a: Iterable[int], b: Iterable[int]) -> int:
    """Number of pitch classes in both scales."""
    raise NotImplementedError


def note_changes(r: int, k: int) -> frozenset[tuple[int, int]]:
    """Notes that change when P(r) moves ``k`` fifths, 1 <= |k| <= 5 (``k = 0`` gives empty).

    Returns pairs ``(old, new)``: ``old`` is in P(r) only, ``new`` is in the transposed scale
    only, and ``new`` is ``old`` moved one semitone (down if ``k > 0``, up if ``k < 0``).
    """
    raise NotImplementedError


def min_motion(a: Iterable[int], b: Iterable[int]) -> int:
    """Smallest total semitone movement turning scale ``a`` into scale ``b``.

    Brute force over all one-to-one pairings of equal-sized sets; each note moves by the shorter
    way round the circle (distance at most 6).
    """
    raise NotImplementedError
