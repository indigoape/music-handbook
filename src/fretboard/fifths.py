"""Fifths coordinates: the map x -> 7x mod 12 (book: "Fifths coordinates")."""

from __future__ import annotations

from collections.abc import Iterable


def phi(x: int) -> int:
    """phi(x) = 7x mod 12, in 0..11."""
    return (7 * x) % 12


def phi_set(notes: Iterable[int]) -> frozenset[int]:
    """Apply phi to every pitch class in ``notes``."""
    return frozenset(phi(x) for x in notes)


def fifths_moved(t: int) -> int:
    """Number of fifths k for a transposition of ``t`` semitones: ``7t mod 12`` taken in -5..5.

    The tritone (``t`` = 6, k = +/-6) is ambiguous and not specified; this returns +6.
    """
    k = (7 * t) % 12
    return k - 12 if k > 6 else k


def semitones_for_fifths(k: int) -> int:
    """Semitones in 0..11 that a move of ``k`` fifths amounts to: ``7k mod 12``."""
    return (7 * k) % 12


def run_start(notes: Iterable[int]) -> int | None:
    """Where ``notes`` starts as a run of fifths: ``s`` if phi(notes) is {s, ..., s + len - 1}.

    For 1 to 11 pitch classes the start is unique; ``None`` if phi(notes) is not consecutive
    (mod 12). ``ValueError`` for an empty set or all twelve notes.
    """
    values = phi_set(notes)
    if not 1 <= len(values) <= 11:
        raise ValueError(f"run_start needs 1 to 11 pitch classes, not {len(values)}")
    for s in values:
        if all((s + j) % 12 in values for j in range(len(values))):
            return s
    return None


def longest_run(notes: Iterable[int]) -> int:
    """Length of the longest block of neighbouring coordinates (cyclic, mod 12) in ``phi_set``.

    A scale is a run of neighbours on the circle of fifths iff ``longest_run(scale) == len(scale)``.
    """
    coords = phi_set(notes)
    if len(coords) == 12:
        return 12
    best = 0
    for start in coords:
        if (start - 1) % 12 in coords:
            continue
        length = 0
        while (start + length) % 12 in coords:
            length += 1
        best = max(best, length)
    return best
