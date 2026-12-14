"""Open strings and fret arithmetic (book: Appendix A and Appendix B, "Fret arithmetic")."""

from __future__ import annotations

import itertools

Tuning = tuple[int, ...]
"""Open-string pitch classes, low string first (string 0 is the low E)."""

TUNINGS: dict[str, Tuning] = {
    "standard": (4, 9, 2, 7, 11, 4),
    "all-fourths": (4, 9, 2, 7, 0, 5),
}


def tuning(name: str) -> Tuning:
    """Return a named tuning: ``"standard"`` or ``"all-fourths"``; ``ValueError`` otherwise."""
    try:
        return TUNINGS[name]
    except KeyError:
        raise ValueError(f"unknown tuning: {name!r}") from None


def open_offsets(tun: Tuning) -> tuple[int, ...]:
    """Semitones of each open string above the low string, as unreduced integers.

    Each is the sum of the gaps from the low string, so standard tuning gives
    ``(0, 5, 10, 15, 19, 24)`` and all-fourths gives ``(0, 5, 10, 15, 20, 25)``.
    """
    out = [0]
    for a, b in itertools.pairwise(tun):
        out.append(out[-1] + (b - a) % 12)
    return tuple(out)


def note_at(tun: Tuning, string: int, fret: int) -> int:
    """Pitch class sounded at ``(string, fret)``: ``(open + fret) mod 12``."""
    return (tun[string] + fret) % 12


def fret_for(tun: Tuning, string: int, note: int) -> int:
    """Lowest fret in 0..11 on ``string`` that sounds pitch class ``note``."""
    return (note - tun[string]) % 12


LOW_E_MIDI = 40
"""MIDI number of the open low string (E2) in both tunings here."""


def midi_at(tun: Tuning, string: int, fret: int) -> int:
    """MIDI number sounded at ``(string, fret)``: E2 (40) plus the open offset plus the fret."""
    return LOW_E_MIDI + open_offsets(tun)[string] + fret
