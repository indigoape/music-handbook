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


# --- Part 3 and the Afterword: eight-note scales and the scales the method does not reach --------

SIXTH_DIMINISHED: tuple[int, ...] = (0, 2, 4, 5, 7, 8, 9, 11)
"""The degrees of the major sixth-diminished scale: the major scale plus the flat sixth, 8."""

MINOR_SIXTH_DIMINISHED: tuple[int, ...] = (0, 2, 3, 5, 7, 8, 9, 11)
"""The degrees of the minor sixth-diminished scale: the major version with 3 in place of 4."""

SIXTH_CHORD: tuple[int, ...] = (0, 4, 7, 9)
"""The major sixth chord (C6 = C E G A for n = 0)."""

MINOR_SIXTH_CHORD: tuple[int, ...] = (0, 3, 7, 9)
"""The minor sixth chord (Cm6 = C Eb G A for n = 0)."""

DIMINISHED_SEVENTH: tuple[int, ...] = (0, 3, 6, 9)
"""A stack of minor thirds, the same set from any of its four notes."""

HARMONIC_MINOR: tuple[int, ...] = (0, 2, 3, 5, 7, 8, 11)
WHOLE_TONE: tuple[int, ...] = (0, 2, 4, 6, 8, 10)
OCTATONIC: tuple[int, ...] = (0, 2, 3, 5, 6, 8, 9, 11)
"""Whole step first; the half-step-first octatonic on n is ``octatonic(n + 1)``."""


def _on(n: int, steps: tuple[int, ...]) -> frozenset[int]:
    return frozenset((n + d) % 12 for d in steps)


def sixth_diminished(n: int) -> frozenset[int]:
    """S_n = n + {0, 2, 4, 5, 7, 8, 9, 11}: the major scale M_n plus the note n + 8."""
    return _on(n, SIXTH_DIMINISHED)


def sixth_diminished_notes(n: int) -> tuple[int, ...]:
    """The eight notes of S_n in scale order from ``n``."""
    return tuple((n + d) % 12 for d in SIXTH_DIMINISHED)


def sixth_chord(n: int) -> frozenset[int]:
    """The major sixth chord on ``n``: n + {0, 4, 7, 9}."""
    return _on(n, SIXTH_CHORD)


def diminished_seventh(x: int) -> frozenset[int]:
    """D_x = x + {0, 3, 6, 9}; any of its four notes names the same chord."""
    return _on(x, DIMINISHED_SEVENTH)


def minor_sixth_diminished(n: int) -> frozenset[int]:
    """The minor sixth-diminished scale on ``n``: n + {0, 2, 3, 5, 7, 8, 9, 11}."""
    return _on(n, MINOR_SIXTH_DIMINISHED)


def minor_sixth_diminished_notes(n: int) -> tuple[int, ...]:
    """The eight notes of the minor sixth-diminished scale on ``n`` in scale order from ``n``."""
    return tuple((n + d) % 12 for d in MINOR_SIXTH_DIMINISHED)


def minor_sixth_chord(n: int) -> frozenset[int]:
    """The minor sixth chord on ``n``: n + {0, 3, 7, 9}."""
    return _on(n, MINOR_SIXTH_CHORD)


def harmonic_minor(n: int) -> frozenset[int]:
    """The harmonic minor scale on ``n``: n + {0, 2, 3, 5, 7, 8, 11}."""
    return _on(n, HARMONIC_MINOR)


def whole_tone(n: int) -> frozenset[int]:
    """The whole-tone scale through ``n``: n + {0, 2, 4, 6, 8, 10}."""
    return _on(n, WHOLE_TONE)


def octatonic(n: int) -> frozenset[int]:
    """The octatonic (diminished) scale on ``n``, whole step first.

    n + {0, 2, 3, 5, 6, 8, 9, 11}: the two diminished sevenths D_n and D_(n+2).
    """
    return _on(n, OCTATONIC)
