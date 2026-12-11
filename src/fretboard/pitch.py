"""Pitch classes mod 12, note names and scales (book: Definition "Pitch classes", Appendix B)."""

from __future__ import annotations

MINOR_PENTATONIC: tuple[int, ...] = (0, 3, 5, 7, 10)
"""The degrees D of the minor pentatonic, in order."""

MAJOR: tuple[int, ...] = (0, 2, 4, 5, 7, 9, 11)
"""The degrees of the major scale."""

_SHARP = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")
_FLAT = ("C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B")
_BY_NAME = {name: x for names in (_SHARP, _FLAT) for x, name in enumerate(names)}


def pc(x: int) -> int:
    """Reduce any integer to a pitch class in 0..11."""
    return x % 12


def transpose(x: int, t: int) -> int:
    """Transpose ``x`` up ``t`` semitones (negative goes down); result in 0..11."""
    return (x + t) % 12


def interval(x: int, y: int) -> int:
    """Interval up from ``x`` to ``y`` in semitones, ``(y - x) mod 12``, in 0..11."""
    return (y - x) % 12


def note_name(x: int, *, flats: bool = False) -> str:
    """ASCII name of pitch class ``x``: ``C C# D D# E F F# G G# A A# B``, or flats ``Db`` etc."""
    return (_FLAT if flats else _SHARP)[pc(x)]


def parse_note(name: str) -> int:
    """Pitch class of an ASCII note name (``"F#"``, ``"Bb"``, ``"A"``); sharp or flat spelling."""
    try:
        return _BY_NAME[name.strip()]
    except KeyError:
        raise ValueError(f"unknown note name: {name!r}") from None


def minor_pentatonic_degrees() -> tuple[int, ...]:
    """The degrees D = (0, 3, 5, 7, 10) of the minor pentatonic, in order."""
    return MINOR_PENTATONIC


def minor_pentatonic(r: int) -> frozenset[int]:
    """P(r) = r + D, as a set of pitch classes."""
    return frozenset((r + d) % 12 for d in MINOR_PENTATONIC)


def major_scale(r: int) -> frozenset[int]:
    """The seven-note major scale on root ``r``, as a set of pitch classes."""
    return frozenset((r + d) % 12 for d in MAJOR)
