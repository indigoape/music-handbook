"""Fifths coordinates: the map x -> 7x mod 12 (book: "Fifths coordinates")."""

from __future__ import annotations

from collections.abc import Iterable


def phi(x: int) -> int:
    """phi(x) = 7x mod 12, in 0..11."""
    raise NotImplementedError


def phi_set(notes: Iterable[int]) -> frozenset[int]:
    """Apply phi to every pitch class in ``notes``."""
    raise NotImplementedError


def fifths_moved(t: int) -> int:
    """Number of fifths k for a transposition of ``t`` semitones: ``7t mod 12`` taken in -5..5.

    The tritone (``t`` = 6, k = +/-6) is ambiguous and not specified.
    """
    raise NotImplementedError


def semitones_for_fifths(k: int) -> int:
    """Semitones in 0..11 that a move of ``k`` fifths amounts to: ``7k mod 12``."""
    raise NotImplementedError
