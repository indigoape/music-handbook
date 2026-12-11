"""Walking round the circle of fifths, and sliding to a new root (book: "The seam" section)."""

from __future__ import annotations

from typing import NamedTuple

from .pitch import minor_pentatonic_degrees
from .shapes import anchor_fret, anchor_pitch


class Stop(NamedTuple):
    """One stop on a walk: the key, the shape number, and the low-E anchor fret (unwrapped)."""

    key: int
    shape: int
    anchor_fret: int


def _up_two_shapes(shape: int) -> int:
    return (shape + 1) % 5 + 1


def walk(key: int, shape: int, steps: int) -> list[Stop]:
    """Walk up a fifth and up two shapes each time, ``steps`` times; ``steps + 1`` stops.

    Shape numbers wrap 5 to 1 (``1 -> 3 -> 5 -> 2 -> 4 -> 1``). The first stop's anchor fret is
    ``anchor_fret(key, shape)``; each later fret is the previous one plus the change in anchor
    pitch (0 or -1), not wrapped into 1..12, so the drift down the neck shows.
    """
    stops = [Stop(key % 12, shape, anchor_fret(key, shape))]
    for _ in range(steps):
        prev = stops[-1]
        k, s = (prev.key + 7) % 12, _up_two_shapes(prev.shape)
        change = (anchor_pitch(k, s) - anchor_pitch(prev.key, prev.shape)) % 12
        stops.append(Stop(k, s, prev.anchor_fret + (change - 12 if change > 6 else change)))
    return stops


def slide_new_key(key: int, shape: int) -> int:
    """Key reached by sliding to the second note on the low E string of shape ``shape``.

    Reading that note as the root gives shape 1 of the returned key: ``key + D_(shape+1)``,
    with ``D_6 = 12`` (shape 5 slides to the same key).
    """
    return (key + (*minor_pentatonic_degrees(), 12)[shape]) % 12
