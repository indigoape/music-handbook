"""Open strings and fret arithmetic (book: Appendix A and Appendix B, "Fret arithmetic")."""

from __future__ import annotations

Tuning = tuple[int, ...]
"""Open-string pitch classes, low string first (string 0 is the low E)."""


def tuning(name: str) -> Tuning:
    """Return a named tuning: ``"standard"`` or ``"all-fourths"``; ``ValueError`` otherwise."""
    raise NotImplementedError


def open_offsets(tun: Tuning) -> tuple[int, ...]:
    """Semitones of each open string above the low string, as unreduced integers.

    Each is the sum of the gaps from the low string, so standard tuning gives
    ``(0, 5, 10, 15, 19, 24)`` and all-fourths gives ``(0, 5, 10, 15, 20, 25)``.
    """
    raise NotImplementedError


def note_at(tun: Tuning, string: int, fret: int) -> int:
    """Pitch class sounded at ``(string, fret)``: ``(open + fret) mod 12``."""
    raise NotImplementedError


def fret_for(tun: Tuning, string: int, note: int) -> int:
    """Lowest fret in 0..11 on ``string`` that sounds pitch class ``note``."""
    raise NotImplementedError
