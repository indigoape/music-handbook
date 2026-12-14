"""One song read through the book's tools (book: "Learning a song: House of the Rising Sun").

Scores are stored as ABC and read with music21, which is imported only inside the functions that
parse (``load`` and ``chord_pcs``), so the rest of ``fretboard`` and the pure functions here do
not need it. Everything after loading is pitch-class arithmetic on top of ``pitch``, ``cost``,
``fifths`` and ``tuning``; see ``tests/test_song.py`` (S1 to S7) and ``tests/test_song_book.py``.
"""

from __future__ import annotations

import itertools
from collections import Counter
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from functools import cache
from pathlib import Path
from typing import NamedTuple

from . import cost, fifths, pitch, tuning
from .shapes import Position

GUITAR_OCTAVE = 12
"""Guitar music is written an octave above where it sounds."""

_MODES = {"major": "Ionian", "minor": "Aeolian"}
"""music21's names for the two common modes; other modes are capitalised (``dorian``)."""


@dataclass(frozen=True)
class Song:
    """A melody with one chord symbol a bar, as read from a score."""

    title: str
    composer: str
    meter: str
    tonic: int
    mode: str
    bars: int
    melody: tuple[int, ...]
    """MIDI numbers of the melody notes in order, rests left out (A4 = 69)."""
    chords: tuple[str, ...]
    """The chord symbol of each bar as written; a bar without one continues the last."""
    notes_per_bar: tuple[int, ...] = ()
    """How many of the melody notes fall in each bar, in bar order."""


def load(path: str | Path) -> Song:
    """Read an ABC file with music21: header, key, bars, melody and one chord symbol a bar."""
    from music21 import converter, harmony, key, meter, stream

    score = converter.parse(Path(path))
    part = score.parts[0] if isinstance(score, stream.Score) and score.parts else score
    measures = list(part.recurse().getElementsByClass(stream.Measure))

    first_key = next(iter(part.recurse().getElementsByClass(key.Key)), None)
    if first_key is None:
        raise ValueError(f"{path}: the score has no key")
    mode = _MODES.get(first_key.mode, first_key.mode.capitalize())
    if mode not in pitch.MODE_NAMES:
        raise ValueError(f"{path}: unsupported mode {first_key.mode!r}")
    signature = next(iter(part.recurse().getElementsByClass(meter.TimeSignature)), None)

    melody: list[int] = []
    notes_per_bar = []
    for measure in measures:
        before = len(melody)
        for item in measure.recurse().notes:
            if not isinstance(item, harmony.ChordSymbol):
                melody.append(max(p.midi for p in item.pitches))
        notes_per_bar.append(len(melody) - before)

    chords: list[str] = []
    if any(part.recurse().getElementsByClass(harmony.ChordSymbol)):
        for i, measure in enumerate(measures, start=1):
            symbols = list(measure.recurse().getElementsByClass(harmony.ChordSymbol))
            if symbols:
                chords.append(symbols[0].figure)
            elif chords:
                chords.append(chords[-1])
            else:
                raise ValueError(f"{path}: bar {i} has no chord symbol and none comes before it")

    meta = score.metadata
    return Song(
        title=(meta.title if meta else None) or "",
        composer=(meta.composer if meta else None) or "",
        meter=signature.ratioString if signature is not None else "",
        tonic=first_key.tonic.pitchClass,
        mode=mode,
        bars=len(measures),
        melody=tuple(melody),
        chords=tuple(chords),
        notes_per_bar=tuple(notes_per_bar),
    )


def melody_pcs(song: Song) -> frozenset[int]:
    """The pitch classes of the melody."""
    return frozenset(m % 12 for m in song.melody)


def melody_pc_counts(song: Song) -> dict[int, int]:
    """How many melody notes have each pitch class (only those that occur)."""
    return dict(sorted(Counter(m % 12 for m in song.melody).items()))


def bar_pcs(song: Song) -> tuple[frozenset[int], ...]:
    """The pitch classes of the melody in each bar, in bar order."""
    out, start = [], 0
    for size in song.notes_per_bar:
        out.append(frozenset(m % 12 for m in song.melody[start : start + size]))
        start += size
    return tuple(out)


def chord_symbols(song: Song) -> tuple[str, ...]:
    """One chord symbol a bar, in order."""
    return song.chords


@cache
def _triad(symbol: str) -> frozenset[int]:
    from music21 import harmony

    chord = harmony.ChordSymbol(symbol)
    notes = (chord.root(), chord.third, chord.fifth)
    return frozenset(note.pitchClass for note in notes if note is not None)


def chord_pcs(song: Song) -> tuple[frozenset[int], ...]:
    """The pitch classes of each bar's chord, as a triad (root, third, fifth), in bar order."""
    return tuple(_triad(symbol) for symbol in song.chords)


def covering_modes(pcs: Iterable[int], home: int) -> list[tuple[int, str]]:
    """Every ``(n, mode)`` with ``pcs`` and ``home`` in M_n, the mode being M_n heard from home."""
    notes = frozenset(pcs)
    return [
        (n, pitch.mode_name(n, home))
        for n in range(12)
        if notes <= pitch.major_scale(n) and home % 12 in pitch.major_scale(n)
    ]


class ChordChange(NamedTuple):
    """What one chord change costs: shared notes, minimum motion, and key change in fifths."""

    shared: int
    motion: int
    k: int | None


def _transposition(a: frozenset[int], b: frozenset[int]) -> int | None:
    """Smallest t in 0..11 with a + t = b, or None if b is not a transposition of a."""
    return next((t for t in range(12) if frozenset((x + t) % 12 for x in a) == b), None)


def chord_change_costs(chords: Sequence[Iterable[int]]) -> list[ChordChange]:
    """One ``ChordChange`` for each consecutive pair of ``chords``.

    ``k`` is ``fifths.fifths_moved(t)`` when the second chord is the first moved ``t`` semitones
    (the smallest such t), and ``None`` when they are different kinds of chord. ``ValueError`` if
    two neighbouring chords differ in size.
    """
    sets = [frozenset(c) for c in chords]
    out = []
    for a, b in itertools.pairwise(sets):
        if len(a) != len(b):
            raise ValueError(f"chords of different sizes: {sorted(a)} and {sorted(b)}")
        t = _transposition(a, b)
        out.append(
            ChordChange(
                shared=cost.shared_notes(a, b),
                motion=cost.min_motion(a, b),
                k=None if t is None else fifths.fifths_moved(t),
            )
        )
    return out


def spot_coverage(
    pcs: Iterable[int], positions: Iterable[Position], tun: tuning.Tuning
) -> frozenset[int]:
    """Those of ``pcs`` that sound at at least one ``(string, fret)`` of ``positions``."""
    sounded = {tuning.note_at(tun, string, fret) for string, fret in positions}
    return frozenset(pcs) & sounded


def sounding(song: Song) -> tuple[int, ...]:
    """The melody's MIDI numbers as a guitar plays them: an octave below the written notes."""
    return tuple(m - GUITAR_OCTAVE for m in song.melody)


def positions_of(midi: int, positions: Iterable[Position], tun: tuning.Tuning) -> list[Position]:
    """Those of ``positions`` that sound exactly the MIDI number ``midi``, in the order given."""
    return [(s, f) for s, f in positions if tuning.midi_at(tun, s, f) == midi]
