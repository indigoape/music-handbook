"""Walking round the circle of fifths, and sliding to a new root (book: "The seam" section)."""

from __future__ import annotations

from typing import NamedTuple


class Stop(NamedTuple):
    """One stop on a walk: the key, the shape number, and the low-E anchor fret (unwrapped)."""

    key: int
    shape: int
    anchor_fret: int


def walk(key: int, shape: int, steps: int) -> list[Stop]:
    """Walk up a fifth and up two shapes each time, ``steps`` times; ``steps + 1`` stops.

    Shape numbers wrap 5 to 1 (``1 -> 3 -> 5 -> 2 -> 4 -> 1``). The first stop's anchor fret is
    ``anchor_fret(key, shape)``; each later fret is the previous one plus the change in anchor
    pitch (0 or -1), not wrapped into 1..12, so the drift down the neck shows.
    """
    raise NotImplementedError


def slide_new_key(key: int, shape: int) -> int:
    """Key reached by sliding to the second note on the low E string of shape ``shape``.

    Reading that note as the root gives shape 1 of the returned key: ``key + D_(shape+1)``,
    with ``D_6 = 12`` (shape 5 slides to the same key).
    """
    raise NotImplementedError
