"""Walking round the circle of fifths, and sliding to a new root (book: "The seam" section)."""

from __future__ import annotations

from collections.abc import Callable
from typing import NamedTuple

from .pitch import minor_pentatonic_degrees, relative_major, relative_minor
from .shapes import m_anchor_fret, m_anchor_pitch, p_anchor_fret, p_anchor_pitch


class Stop(NamedTuple):
    """One stop on a walk: the key, the shape number, and the low-E anchor fret (unwrapped).

    ``key`` is a major root n (the set P_n) from ``p_walk`` and a minor home note from ``walk``.
    """

    key: int
    shape: int
    anchor_fret: int


def _walk(
    start: Stop, steps: int, next_shape: Callable[[int], int], anchor: Callable[[int, int], int]
) -> list[Stop]:
    """Up a fifth and to ``next_shape`` each step; the fret follows the anchor, taken in -6..5."""
    stops = [start]
    for _ in range(steps):
        prev = stops[-1]
        k, s = (prev.key + 7) % 12, next_shape(prev.shape)
        change = (anchor(k, s) - anchor(prev.key, prev.shape) + 6) % 12 - 6
        stops.append(Stop(k, s, prev.anchor_fret + change))
    return stops


def p_walk(n: int, shape: int, steps: int) -> list[Stop]:
    """Walk up a fifth and up two shapes each time from shape ``shape`` of P_n; ``steps + 1`` stops.

    Shape numbers wrap 5 to 1 (``1 -> 3 -> 5 -> 2 -> 4 -> 1``). The first stop's anchor fret is
    ``p_anchor_fret(n, shape)``; each later fret is the previous one plus the change in anchor
    pitch (0 or -1), not wrapped into 1..12, so the drift down the neck shows.
    """
    start = Stop(n % 12, shape, p_anchor_fret(n, shape))
    return _walk(start, steps, lambda s: (s + 1) % 5 + 1, p_anchor_pitch)


def m_walk(n: int, shape: int, steps: int) -> list[Stop]:
    """Walk up a fifth and up three shapes each time from shape ``shape`` of M_n.

    Shape numbers wrap 7 to 1 (``1 -> 4 -> 7 -> 3 -> 6 -> 2 -> 5 -> 1``). The first stop's
    anchor fret is ``m_anchor_fret(n, shape)``; each later fret is the previous one plus the
    change in anchor pitch (0 or +1), not wrapped, so the drift up the neck shows.
    """
    start = Stop(n % 12, shape, m_anchor_fret(n, shape))
    return _walk(start, steps, lambda s: (s + 2) % 7 + 1, m_anchor_pitch)


def walk(key: int, shape: int, steps: int) -> list[Stop]:
    """As ``p_walk`` from the minor key ``key``; each stop's key is a minor home note."""
    return [
        stop._replace(key=relative_minor(stop.key))
        for stop in p_walk(relative_major(key), shape, steps)
    ]


def slide_new_key(key: int, shape: int) -> int:
    """Key reached by sliding to the second note on the low E string of shape ``shape``.

    Reading that note as the root gives shape 1 of the returned key: ``key + D_(shape+1)``,
    with ``D_6 = 12`` (shape 5 slides to the same key).
    """
    return (key + (*minor_pentatonic_degrees(), 12)[shape]) % 12
