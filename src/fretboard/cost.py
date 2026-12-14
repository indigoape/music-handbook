"""What a key change costs (book: "What a key change costs", Proposition "One fifth, one note")."""

from __future__ import annotations

from collections.abc import Iterable
from itertools import permutations

from .fifths import semitones_for_fifths
from .pitch import major_scale, pentatonic, relative_major


def shared_notes(a: Iterable[int], b: Iterable[int]) -> int:
    """Number of pitch classes in both scales."""
    return len(set(a) & set(b))


def note_changes_p(n: int, k: int) -> frozenset[tuple[int, int]]:
    """Notes that change when P_n moves ``k`` fifths, 1 <= |k| <= 5 (``k = 0`` gives empty).

    Returns pairs ``(old, new)``: ``old`` is in P_n only, ``new`` is in the transposed scale
    only, and ``new`` is ``old`` moved one semitone (down if ``k > 0``, up if ``k < 0``).
    """
    if k == 0:
        return frozenset()
    return _changes(pentatonic(n), pentatonic(n + semitones_for_fifths(k)), -1 if k > 0 else 1)


def note_changes_m(n: int, k: int) -> frozenset[tuple[int, int]]:
    """Notes that change when the major scale M_n moves ``k`` fifths, |k| <= 5.

    Pairs ``(old, new)`` as in ``note_changes_p``, but ``new`` is ``old`` moved one semitone UP
    if ``k > 0`` and down if ``k < 0`` (7 x 7 = +1, where the pentatonic has 5 x 7 = -1).
    ``ValueError`` for |k| > 5: at the tritone five notes change but not each by one semitone.
    """
    if not -5 <= k <= 5:
        raise ValueError(f"note_changes_m needs |k| <= 5 fifths, not {k}")
    if k == 0:
        return frozenset()
    return _changes(major_scale(n), major_scale(n + semitones_for_fifths(k)), 1 if k > 0 else -1)


def _changes(old: frozenset[int], new: frozenset[int], step: int) -> frozenset[tuple[int, int]]:
    """Pair each note of ``old`` not in ``new`` with that note moved ``step`` semitones."""
    return frozenset((x, (x + step) % 12) for x in old - new)


def note_changes(r: int, k: int) -> frozenset[tuple[int, int]]:
    """As ``note_changes_p`` for the minor pentatonic on ``r`` (the set P_{r+3})."""
    return note_changes_p(relative_major(r), k)


def _distance(x: int, y: int) -> int:
    d = (y - x) % 12
    return min(d, 12 - d)


def min_motion(a: Iterable[int], b: Iterable[int]) -> int:
    """Smallest total semitone movement turning scale ``a`` into scale ``b``.

    Brute force over all one-to-one pairings of equal-sized sets; each note moves by the shorter
    way round the circle (distance at most 6).
    """
    xs, ys = sorted(set(a)), sorted(set(b))
    if len(xs) != len(ys):
        raise ValueError("min_motion needs two scales with the same number of notes")
    return min(
        sum(_distance(x, y) for x, y in zip(xs, perm, strict=True)) for perm in permutations(ys)
    )
