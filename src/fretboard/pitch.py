"""Pitch classes mod 12, note names and scales (book: Definition "Pitch classes", Appendix B).

Pentatonics are indexed by their major root: ``pentatonic(n)`` is P_n = n + {0, 2, 4, 7, 9}. The
minor pentatonic on m is the same set heard from another home note, P_{m+3}; the minor-root
functions here are thin wrappers over the major-root ones.
"""

from __future__ import annotations

MAJOR_PENTATONIC: tuple[int, ...] = (0, 2, 4, 7, 9)
"""The steps of P_n above its major root n, in order (Definition "Pentatonic sets")."""

_TO_RELATIVE_MAJOR = 3
"""Semitones from a minor home note up to the major root of the same set (a minor third)."""

MINOR_PENTATONIC: tuple[int, ...] = tuple(
    sorted((d + _TO_RELATIVE_MAJOR) % 12 for d in MAJOR_PENTATONIC)
)
"""The degrees D = (0, 3, 5, 7, 10) of the minor pentatonic, in order: P_{m+3} seen from m."""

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


def pentatonic(n: int) -> frozenset[int]:
    """P_n = n + {0, 2, 4, 7, 9}, the pentatonic set whose major root is ``n``."""
    return frozenset((n + d) % 12 for d in MAJOR_PENTATONIC)


def relative_major(m: int) -> int:
    """Major root of the minor pentatonic on ``m``: ``m + 3``, so minor on m is P_{m+3}."""
    return (m + _TO_RELATIVE_MAJOR) % 12


def relative_minor(n: int) -> int:
    """Minor home note of P_n: ``n - 3`` (P_0 heard from 9 is A minor pentatonic)."""
    return (n - _TO_RELATIVE_MAJOR) % 12


def minor_pentatonic(m: int) -> frozenset[int]:
    """The minor pentatonic on root ``m``, m + {0, 3, 5, 7, 10}; the same set as P_{m+3}."""
    return pentatonic(relative_major(m))


def major_scale(r: int) -> frozenset[int]:
    """The seven-note major scale on root ``r``, as a set of pitch classes."""
    return frozenset((r + d) % 12 for d in MAJOR)
