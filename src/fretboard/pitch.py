"""Pitch classes mod 12, note names and scales (book: Definition "Pitch classes", Appendix B).

Pentatonics are indexed by their major root: ``pentatonic(n)`` is P_n = n + {0, 2, 4, 7, 9}. The
minor pentatonic on m is the same set heard from another home note, P_{m+3}; the minor-root
functions here are thin wrappers over the major-root ones. Major scales are M_n, also named by
their major root, and the modes are M_n heard from each of its seven notes (book part 2).
"""

from __future__ import annotations

from .fifths import phi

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


MODE_NAMES: tuple[str, ...] = (
    "Lydian",
    "Ionian",
    "Mixolydian",
    "Dorian",
    "Aeolian",
    "Phrygian",
    "Locrian",
)
"""The seven modes, brightest to darkest: their homes read the window of M_n from left to right.

The home of the i-th mode (counting from 0) sits at 7n + i - 1 in fifths coordinates, so its
offset above the major root is phi(i - 1): 5, 0, 7, 2, 9, 4, 11 (Proposition "modes").
"""

_MODE_OFFSETS: dict[str, int] = {name: phi(i - 1) for i, name in enumerate(MODE_NAMES)}


def _mode_offset(mode: str) -> int:
    try:
        return _MODE_OFFSETS[mode]
    except KeyError:
        raise ValueError(f"unknown mode: {mode!r}; expected one of {MODE_NAMES}") from None


def mode_intervals(mode: str) -> tuple[int, ...]:
    """The seven steps of ``mode`` above its home note, sorted; Dorian is (0, 2, 3, 5, 7, 9, 10)."""
    offset = _mode_offset(mode)
    return tuple(sorted((d - offset) % 12 for d in MAJOR))


def mode_home(n: int, mode: str) -> int:
    """The home note of ``mode`` inside M_n: Aeolian in M_0 is 9 (A minor)."""
    return (n + _mode_offset(mode)) % 12


def mode_major_root(home: int, mode: str) -> int:
    """The major root n of the set that ``mode`` on ``home`` plays; inverts ``mode_home``."""
    return (home - _mode_offset(mode)) % 12


def mode_scale(home: int, mode: str) -> frozenset[int]:
    """``mode`` on ``home`` as a set: ``home + mode_intervals(mode)``, the set M_n it belongs to."""
    return frozenset((home + d) % 12 for d in mode_intervals(mode))


def mode_name(n: int, home: int) -> str:
    """The mode of M_n with home note ``home``; ``ValueError`` if ``home`` is not in M_n."""
    offset = (home - n) % 12
    for name, x in _MODE_OFFSETS.items():
        if x == offset:
            return name
    raise ValueError(f"{home} is not a note of the major scale on {n}")


_SIGNATURE_ORDER: tuple[int, ...] = tuple(phi(j) for j in range(-1, 6))
"""F C G D A E B: the window of C major read along the circle of fifths (the order of sharps)."""


def signature_notes(k: int) -> tuple[int, ...]:
    """The naturals that carry an accidental in the key M_{7k}, -7 <= k <= 7, in signature order.

    For k > 0 they are the first k of F C G D A E B (sharpened); for k < 0 the first |k| of
    B E A D G C F (flattened); ``()`` for k = 0. ``ValueError`` for |k| > 7.
    """
    if not -7 <= k <= 7:
        raise ValueError(f"a key signature has at most 7 sharps or flats, not {k}")
    order = _SIGNATURE_ORDER if k >= 0 else _SIGNATURE_ORDER[::-1]
    return order[: abs(k)]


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
