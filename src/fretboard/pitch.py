"""Pitch classes mod 12, note names and scales (book: Definition "Pitch classes", Appendix B)."""

from __future__ import annotations


def pc(x: int) -> int:
    """Reduce any integer to a pitch class in 0..11."""
    raise NotImplementedError


def transpose(x: int, t: int) -> int:
    """Transpose ``x`` up ``t`` semitones (negative goes down); result in 0..11."""
    raise NotImplementedError


def interval(x: int, y: int) -> int:
    """Interval up from ``x`` to ``y`` in semitones, ``(y - x) mod 12``, in 0..11."""
    raise NotImplementedError


def note_name(x: int, *, flats: bool = False) -> str:
    """ASCII name of pitch class ``x``: ``C C# D D# E F F# G G# A A# B``, or flats ``Db`` etc."""
    raise NotImplementedError


def parse_note(name: str) -> int:
    """Pitch class of an ASCII note name (``"F#"``, ``"Bb"``, ``"A"``); sharp or flat spelling."""
    raise NotImplementedError


def minor_pentatonic_degrees() -> tuple[int, ...]:
    """The degrees D = (0, 3, 5, 7, 10) of the minor pentatonic, in order."""
    raise NotImplementedError


def minor_pentatonic(r: int) -> frozenset[int]:
    """P(r) = r + D, as a set of pitch classes."""
    raise NotImplementedError


def major_scale(r: int) -> frozenset[int]:
    """The seven-note major scale on root ``r``, as a set of pitch classes."""
    raise NotImplementedError
