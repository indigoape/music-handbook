"""Tests for the final chapter, "Learning a song: House of the Rising Sun" (``fretboard.song``).

Rule: the chapter ``chapters/song.qmd`` (after part 3, before the Afterword) is a capstone. It
applies the book's tools to one traditional tune, stored as ABC in
``scores/house-of-the-rising-sun.abc`` and read with ``music21`` (BSD-3, in the ``book``
dependency group). Every test below names the fact the chapter will state. Pitch classes are
integers mod 12 with C = 0 (so A = 9, F# = 6, G# = 8), as everywhere in the book.

The score (our own plain setting, melody and chord symbols only; no lyrics, no intro, no riff,
no accompaniment pattern; the famous 1960s arrangements are copyrighted and are not used). A
minor, 6/8, sixteen bars, one chord a bar, the common traditional chord cycle
``Am C D F | Am C E E | Am C D F | Am E Am E``. The header has ``T:``, ``C:Traditional``, ``S:``
(our own setting of the traditional melody, and where it is documented as traditional) and
``Z:`` (transcriber Indigo Ape). The melody has 43 notes from E4 (MIDI 64) to G5 (MIDI 79).

API the implementer should provide (new module ``src/fretboard/song.py``; ``pcs`` is any
iterable of pitch classes, positions are ``(string, fret)`` pairs as in ``fretboard.shapes``):

- ``load(path) -> Song``: read an ABC file (``str`` or ``Path``) with music21.
- ``Song`` (a frozen dataclass): ``title: str``, ``composer: str``, ``meter: str`` ("6/8"),
  ``tonic: int`` (the key's tonic pitch class, 9 for K:Am), ``mode: str`` (a name from
  ``pitch.MODE_NAMES``; "Aeolian" for K:Am), ``bars: int``, ``melody: tuple[int, ...]`` (the
  MIDI numbers of the melody notes in order, rests left out; A4 = 69) and ``chords: tuple[str,
  ...]`` (the chord symbol of each bar, as written, e.g. "Am").
- ``melody_pcs(song) -> frozenset[int]``: the pitch classes of the melody.
- ``melody_pc_counts(song) -> dict[int, int]``: how many melody notes have each pitch class.
- ``chord_symbols(song) -> tuple[str, ...]``: one symbol a bar, in order (same as ``song.chords``).
- ``chord_pcs(song) -> tuple[frozenset[int], ...]``: the pitch classes of each bar's chord (a
  triad: root, third, fifth), in bar order.
- ``covering_modes(pcs, home) -> list[tuple[int, str]]``: every ``(n, mode)`` such that the
  notes ``pcs`` all lie in M_n and ``home`` is a note of M_n heard as that mode (the mode name
  is ``pitch.mode_name(n, home)``); sorted by n. Empty if no major scale contains ``pcs``.
- ``ChordChange`` (a ``NamedTuple``) with fields ``shared: int`` (``cost.shared_notes``),
  ``motion: int`` (``cost.min_motion``) and ``k: int | None``.
- ``chord_change_costs(chords) -> list[ChordChange]``: for each consecutive pair in
  ``chords`` (a sequence of equal-sized pitch-class sets), one ``ChordChange``. ``k`` is the
  key change in fifths (``fifths.fifths_moved``) when the second chord is the first transposed
  (same chord type, the second is the first moved ``t`` semitones), ``0`` for the same chord,
  and ``None`` when they are different chord types (the move has no key-change reading). If
  several ``t`` work (only the augmented triad is symmetric) the smallest ``t`` in 0..11 is used.
  ``ValueError`` if two chords differ in size.
- ``spot_coverage(pcs, positions, tun) -> frozenset[int]``: those of ``pcs`` that sound at at
  least one ``(string, fret)`` in ``positions`` (``tuning.note_at``).

Propositions the chapter states (S1-S7):

S1 (the score). The file is plain ABC with the header above, key A minor, 6/8, 16 bars and a
   chord symbol on every bar; there is no lyrics line.
S2 (the melody's notes). The melody uses exactly seven pitch classes, {0, 2, 4, 5, 7, 9, 11}
   (C D E F G A B), the whole of M_0, in the counts C 10, D 8, E 8, F 2, G 1, A 9, B 5 (43).
S3 (the window). M_0 is the only major scale that contains the melody, so the melody is "M_0
   heard from 9", A Aeolian, and the tune is A natural minor with every note inside it. No
   melody note lies outside M_0 (none is stated as an exception). Each chord alone also fits
   other windows: Am in M_0, M_5, M_7 (Aeolian, Phrygian, Dorian); the cycle as a whole does not.
S4 (the chords outside M_0). Taken as triads the chords are Am {9,0,4}, C {0,4,7}, D {2,6,9},
   F {5,9,0}, E {4,8,11}. The union of the cycle is {0,2,4,5,6,7,8,9,11}, nine notes; exactly
   two are outside M_0: F# (6) in the D chord and G# (8) in the E chord. (The brief expected G#
   only; the D major chord's F# is outside M_0 too.)
S5 (what each chord change costs). For the fifteen changes within the verse, shared notes,
   minimum motion and key change k are as in ``EXPECTED_CHANGES`` below: Am->C shares 2, moves
   2, has no k (minor to major); C->D shares 0, moves 6, k = +2; D->F shares 1, moves 3, k = -3;
   C->E shares 1, moves 2, k = +4; E->E shares 3, moves 0, k = 0. Reversing a change keeps
   shared and motion and negates k.
S6 (part 3 meets the song). The cycle has nine notes, so no sixth-diminished scale (eight
   notes), major or minor, contains it. The best any one scale does is four of the five distinct
   chords: S_0 (the major sixth-diminished scale on C = M_0 plus G#) holds Am, C, E, F and the
   whole melody, and misses only D; the minor sixth-diminished scale on A, {9,11,0,2,4,5,6,8},
   holds Am, D, E, F (both F# and G#) and misses only C (it has no G). The G# diminished seventh
   {8,11,2,5} lies in both, and so does the E chord.
S7 (one spot). At the anchor A, fret 5 on the low E string, the seven keys at the spot include
   shape 6 of M_0 (the A box, three notes per string, frets 5 to 10) and shape 1 of P_0 (the A
   minor pentatonic box, two notes per string, frets 5 to 8). Brute force on the fretboard: the
   M_0 box sounds all seven melody notes; the P_0 box sounds {0,2,4,7,9} and misses F (5) and
   B (11), which are 7 of the 43 melody notes (F twice, B five times). Within frets 5 to 8 the
   missing F is at (1, 8) and (4, 6) and the missing B at (0, 7) and (5, 7).
"""

from __future__ import annotations

import itertools
import re
from pathlib import Path

import pytest
from hypothesis import assume, given
from hypothesis import strategies as st

from fretboard import cost, fifths, pitch, shapes, tuning

SCORE = Path(__file__).resolve().parent.parent / "scores" / "house-of-the-rising-sun.abc"

pending = pytest.mark.xfail(strict=True, reason="awaiting implementation of fretboard.song")

STD = tuning.tuning("standard")

CYCLE = ("Am", "C", "D", "F", "Am", "C", "E", "E", "Am", "C", "D", "F", "Am", "E", "Am", "E")

AM, C, D, F, E = (
    frozenset({9, 0, 4}),
    frozenset({0, 4, 7}),
    frozenset({2, 6, 9}),
    frozenset({5, 9, 0}),
    frozenset({4, 8, 11}),
)
CHORDS = {"Am": AM, "C": C, "D": D, "F": F, "E": E}

MELODY_PC_COUNTS = {0: 10, 2: 8, 4: 8, 5: 2, 7: 1, 9: 9, 11: 5}

# (shared, motion, k) for each of the 15 changes within the verse (S5).
EXPECTED_CHANGES = [
    (2, 2, None),  # Am -> C
    (0, 6, 2),  # C -> D
    (1, 3, -3),  # D -> F
    (2, 1, None),  # F -> Am
    (2, 2, None),  # Am -> C
    (1, 2, 4),  # C -> E
    (3, 0, 0),  # E -> E
    (1, 2, None),  # E -> Am
    (2, 2, None),  # Am -> C
    (0, 6, 2),  # C -> D
    (1, 3, -3),  # D -> F
    (2, 1, None),  # F -> Am
    (1, 2, None),  # Am -> E
    (1, 2, None),  # E -> Am
    (1, 2, None),  # Am -> E
]


def _load():
    from fretboard import song

    return song, song.load(SCORE)


# --- S1: the score file -------------------------------------------------------------------------
# These check the committed score directly (music21 only); they do not wait for fretboard.song.


def test_s1_header_fields():
    """S1: T:, C:Traditional, S: (own setting, traditional source) and Z: (Indigo Ape)."""
    text = SCORE.read_text(encoding="utf-8")
    header = text.split("K:", 1)[0]
    assert re.search(r"^T:House of the Rising Sun$", header, re.M)
    assert re.search(r"^C:Traditional$", header, re.M)
    s_line = re.search(r"^S:(.+)$", header, re.M)
    assert s_line is not None
    assert "own" in s_line.group(1).lower()
    assert "traditional" in s_line.group(1).lower()
    assert re.search(r"^Z:.*Indigo Ape", header, re.M)
    assert re.search(r"^M:6/8$", header, re.M)
    assert re.search(r"^K:Am$", text, re.M)


def test_s1_no_lyrics():
    """S1: melody and chords only, so no lyric (``w:``/``W:``) lines."""
    text = SCORE.read_text(encoding="utf-8")
    assert not re.search(r"^[wW]:", text, re.M)


def test_s1_music21_reads_sixteen_bars_with_a_chord_each():
    """S1: music21 parses the score: 16 bars of 3 quarter lengths, the chord cycle in order."""
    from music21 import converter, harmony, stream

    score = converter.parse(str(SCORE))
    measures = list(score.recurse().getElementsByClass(stream.Measure))
    assert len(measures) == 16
    assert {m.duration.quarterLength for m in measures} == {3.0}
    symbols = [h.figure for h in score.recurse().getElementsByClass(harmony.ChordSymbol)]
    assert tuple(symbols) == CYCLE


# --- S1/S2: loading and the melody ---------------------------------------------------------------


@pending
def test_s1_load_header_and_key():
    """S1: ``load`` gives title, composer, 6/8, 16 bars and the key A Aeolian (tonic 9)."""
    _, s = _load()
    assert s.title == "House of the Rising Sun"
    assert s.composer == "Traditional"
    assert s.meter == "6/8"
    assert (s.tonic, s.mode) == (9, "Aeolian")
    assert s.mode in pitch.MODE_NAMES
    assert s.bars == 16


@pending
def test_s1_load_accepts_str_and_path():
    """S1: ``load`` takes a ``str`` or a ``Path`` and gives the same song."""
    from fretboard import song

    assert song.load(str(SCORE)) == song.load(SCORE)


@pending
def test_s2_melody_notes():
    """S2: 43 melody notes from E4 (64) to G5 (79), starting A A C, ending B E."""
    _, s = _load()
    assert len(s.melody) == 43
    assert (min(s.melody), max(s.melody)) == (64, 79)
    assert s.melody[:3] == (69, 69, 72)
    assert s.melody[-2:] == (71, 64)


@pending
def test_s2_melody_pitch_class_set():
    """S2: the melody's pitch classes are exactly C D E F G A B, the whole of M_0."""
    song, s = _load()
    assert song.melody_pcs(s) == frozenset({0, 2, 4, 5, 7, 9, 11})
    assert song.melody_pcs(s) == pitch.major_scale(0)


@pending
def test_s2_melody_pitch_class_counts():
    """S2: how often each pitch class sounds; the counts add up to the 43 notes."""
    song, s = _load()
    counts = song.melody_pc_counts(s)
    assert counts == MELODY_PC_COUNTS
    assert sum(counts.values()) == len(s.melody) == 43
    assert set(counts) == song.melody_pcs(s)


# --- S3: the window and the mode -----------------------------------------------------------------


@pending
def test_s3_only_m0_contains_the_melody():
    """S3: heard from A, the melody is in one set only: M_0 as A Aeolian."""
    song, s = _load()
    assert song.covering_modes(song.melody_pcs(s), 9) == [(0, "Aeolian")]


@pending
def test_s3_same_notes_other_homes():
    """S3: the same melody from another home of M_0 is another mode of M_0 (shapes unchanged)."""
    song, s = _load()
    pcs = song.melody_pcs(s)
    assert song.covering_modes(pcs, 0) == [(0, "Ionian")]
    assert song.covering_modes(pcs, 2) == [(0, "Dorian")]


@pending
def test_s3_no_melody_note_outside_m0():
    """S3: every melody note is in M_0; the tune is all inside A natural minor."""
    song, s = _load()
    assert song.melody_pcs(s) - pitch.major_scale(0) == frozenset()
    assert song.melody_pcs(s) <= pitch.mode_scale(s.tonic, s.mode)


@pending
@pytest.mark.parametrize(
    ("chord", "home", "expected"),
    [
        (AM, 9, [(0, "Aeolian"), (5, "Phrygian"), (7, "Dorian")]),
        (C, 0, [(0, "Ionian"), (5, "Mixolydian"), (7, "Lydian")]),
        (D, 2, [(2, "Ionian"), (7, "Mixolydian"), (9, "Lydian")]),
        (E, 4, [(4, "Ionian"), (9, "Mixolydian"), (11, "Lydian")]),
    ],
)
def test_s3_each_chord_fits_three_windows(chord, home, expected):
    """S3: a triad lies in exactly three major scales, the home being root of each reading."""
    song, _ = _load()
    assert song.covering_modes(chord, home) == expected


@pending
def test_s3_no_window_for_the_whole_cycle():
    """S3: no major scale contains all the chords, so none reads the cycle (empty list)."""
    song, s = _load()
    assert song.covering_modes(frozenset().union(*song.chord_pcs(s)), 9) == []


@pending
@given(
    pcs=st.frozensets(st.integers(0, 11), min_size=1, max_size=7),
    home=st.integers(0, 11),
)
def test_s3_covering_modes_matches_brute_force(pcs, home):
    """S3 (property): ``covering_modes`` lists every n with pcs and home in M_n, with the mode."""
    from fretboard import song

    expected = [
        (n, pitch.mode_name(n, home))
        for n in range(12)
        if pcs <= pitch.major_scale(n) and home in pitch.major_scale(n)
    ]
    assert song.covering_modes(pcs, home) == expected


# --- S4: the chords ------------------------------------------------------------------------------


@pending
def test_s4_chord_symbols_in_bar_order():
    """S4: the traditional chord cycle, one chord a bar."""
    song, s = _load()
    assert song.chord_symbols(s) == CYCLE
    assert s.chords == CYCLE


@pending
def test_s4_chord_pitch_class_sets():
    """S4: every bar's chord as a set of pitch classes (Am C D F E are triads)."""
    song, s = _load()
    assert song.chord_pcs(s) == tuple(CHORDS[symbol] for symbol in CYCLE)
    assert all(len(c) == 3 for c in song.chord_pcs(s))


@pending
def test_s4_chord_notes_outside_m0_are_f_sharp_and_g_sharp():
    """S4: the cycle has nine notes; the two outside M_0 are F# (D chord) and G# (E chord)."""
    song, s = _load()
    union = frozenset().union(*song.chord_pcs(s))
    assert union == frozenset({0, 2, 4, 5, 6, 7, 8, 9, 11})
    assert len(union) == 9
    assert union - pitch.major_scale(0) == frozenset({6, 8})
    outside_by_chord = {sym: CHORDS[sym] - pitch.major_scale(0) for sym in set(CYCLE)}
    assert outside_by_chord == {
        "Am": frozenset(),
        "C": frozenset(),
        "F": frozenset(),
        "D": frozenset({6}),
        "E": frozenset({8}),
    }


# --- S5: what a chord change costs ---------------------------------------------------------------


@pending
def test_s5_cost_of_each_change_in_the_verse():
    """S5: shared notes, minimum motion and key change for the 15 changes of the verse."""
    song, s = _load()
    costs = song.chord_change_costs(song.chord_pcs(s))
    assert len(costs) == 15
    assert [tuple(c) for c in costs] == EXPECTED_CHANGES
    assert [c._fields for c in costs[:1]] == [("shared", "motion", "k")]


@pending
def test_s5_costs_use_the_books_cost_functions():
    """S5: ``shared`` and ``motion`` are ``cost.shared_notes`` and ``cost.min_motion``."""
    song, s = _load()
    chords = song.chord_pcs(s)
    costs = song.chord_change_costs(chords)
    for (a, b), change in zip(itertools.pairwise(chords), costs, strict=True):
        assert change.shared == cost.shared_notes(a, b)
        assert change.motion == cost.min_motion(a, b)


@pending
def test_s5_key_change_only_between_transposed_chords():
    """S5: k exists only where the chords are transpositions: major to major (C D F E), not Am."""
    song, s = _load()
    chords = song.chord_pcs(s)
    costs = song.chord_change_costs(chords)
    for (a, b), change in zip(itertools.pairwise(chords), costs, strict=True):
        moved = [t for t in range(12) if frozenset((x + t) % 12 for x in a) == b]
        if moved:
            assert change.k == fifths.fifths_moved(moved[0])
        else:
            assert change.k is None


@pending
def test_s5_c_to_d_is_two_fifths_and_d_to_f_three_fifths_back():
    """S5: C D is +2 fifths (C G D), D to F is -3 (D G C F); C to E is +4 (C G D A E)."""
    song, _ = _load()
    assert song.chord_change_costs([C, D]) == [(0, 6, 2)]
    assert song.chord_change_costs([D, F]) == [(1, 3, -3)]
    assert song.chord_change_costs([C, E]) == [(1, 2, 4)]
    assert song.chord_change_costs([E, E]) == [(3, 0, 0)]


@pending
def test_s5_different_sizes_are_an_error():
    """S5: like ``cost.min_motion``, two chords of different sizes are a ``ValueError``."""
    from fretboard import song

    with pytest.raises(ValueError, match=r".+"):
        song.chord_change_costs([AM, AM | {2}])


@pending
@given(
    a=st.frozensets(st.integers(0, 11), min_size=3, max_size=3),
    b=st.frozensets(st.integers(0, 11), min_size=3, max_size=3),
)
def test_s5_reversing_a_change_keeps_cost_and_negates_k(a, b):
    """S5 (property): shared and motion are symmetric; k, where it exists, changes sign."""
    from fretboard import song

    # a chord symmetric under transposition (the augmented triad) has several readings of k
    assume(not any(frozenset((x + t) % 12 for x in a) == a for t in range(1, 12)))
    (forward,) = song.chord_change_costs([a, b])
    (backward,) = song.chord_change_costs([b, a])
    assert forward.shared == backward.shared
    assert forward.motion == backward.motion
    if forward.k is None:
        assert backward.k is None
    elif abs(forward.k) == 6:
        assert abs(backward.k) == 6  # the tritone is ambiguous: fifths_moved returns +6 both ways
    else:
        assert backward.k == -forward.k


# --- S6: part 3 meets the song -------------------------------------------------------------------


def _chords_inside(scale):
    return {sym for sym, chord in CHORDS.items() if chord <= scale}


@pending
def test_s6_no_sixth_diminished_scale_holds_the_cycle():
    """S6: nine notes in the cycle, eight in S_n and in the minor version: none holds it all."""
    song, s = _load()
    union = frozenset().union(*song.chord_pcs(s))
    for n in range(12):
        assert not union <= pitch.sixth_diminished(n)
        assert not union <= pitch.minor_sixth_diminished(n)


@pending
def test_s6_best_scales_hold_four_of_five_chords():
    """S6: over all 24 scales the most distinct chords held is four, by S_0 and minor on A only."""
    song, s = _load()
    chords = set(song.chord_symbols(s))
    best = {}
    for n in range(12):
        best[("S", n)] = chords & _chords_inside(pitch.sixth_diminished(n))
        best[("minor S", n)] = chords & _chords_inside(pitch.minor_sixth_diminished(n))
    assert max(len(v) for v in best.values()) == 4
    assert {key for key, v in best.items() if len(v) == 4} == {("S", 0), ("minor S", 9)}
    assert best[("S", 0)] == {"Am", "C", "E", "F"}
    assert best[("minor S", 9)] == {"Am", "D", "E", "F"}


@pending
def test_s6_s0_holds_the_melody_and_misses_only_d():
    """S6: S_0 = M_0 plus G#: the whole melody and every chord but D (its F# is outside)."""
    song, s = _load()
    s0 = pitch.sixth_diminished(0)
    assert s0 == pitch.major_scale(0) | {8}
    assert song.melody_pcs(s) <= s0
    assert set(song.chord_symbols(s)) - _chords_inside(s0) == {"D"}
    assert frozenset().union(*song.chord_pcs(s)) - s0 == frozenset({6})


@pending
def test_s6_minor_sixth_diminished_on_a_holds_both_outside_notes_but_misses_g():
    """S6: the minor S on A has F# and G# but no G, so it loses the C chord and the melody's G."""
    song, s = _load()
    ms = pitch.minor_sixth_diminished(9)
    assert ms == frozenset({9, 11, 0, 2, 4, 5, 6, 8})
    assert {6, 8} <= ms
    assert 7 not in ms
    assert set(song.chord_symbols(s)) - _chords_inside(ms) == {"C"}
    assert song.melody_pcs(s) - ms == frozenset({7})


@pending
def test_s6_g_sharp_diminished_seventh_is_in_both_scales_and_the_e_chord():
    """S6: the G# diminished seventh {8,11,2,5} and the E chord lie in S_0 and minor S on A."""
    song, s = _load()
    dim7 = pitch.diminished_seventh(8)
    assert dim7 == frozenset({8, 11, 2, 5})
    e_chord = song.chord_pcs(s)[CYCLE.index("E")]
    for scale in (pitch.sixth_diminished(0), pitch.minor_sixth_diminished(9)):
        assert dim7 <= scale
        assert e_chord <= scale
    assert e_chord - {4} <= dim7  # the E chord is E plus G# and B from the dim7 on G#


# --- S7: one spot --------------------------------------------------------------------------------


def _fretboard_window(lo, hi):
    """Every (string, fret) with ``lo <= fret <= hi``, brute force."""
    return [(string, fret) for string in range(6) for fret in range(lo, hi + 1)]


def test_s7_the_spot_offers_the_a_boxes():
    """S7: at anchor A (fret 5 on the low E) shape 6 of M_0 and shape 1 of P_0 are playable."""
    assert tuning.note_at(STD, 0, 5) == 9
    assert (6, 0) in shapes.m_shapes_at_spot(9)
    assert (1, 0) in shapes.p_shapes_at_spot(9)
    assert shapes.m_anchor_fret(0, 6) == shapes.p_anchor_fret(0, 1) == 5


@pending
def test_s7_three_notes_per_string_box_covers_the_melody():
    """S7: the M_0 A box (frets 5 to 10) sounds every melody note, checked on the fretboard."""
    song, s = _load()
    positions = shapes.m_shape_positions(0, 6, STD)
    assert len(positions) == 18
    assert {fret for _, fret in positions} <= set(range(5, 11))
    assert song.spot_coverage(song.melody_pcs(s), positions, STD) == song.melody_pcs(s)
    # brute force over the frets the box spans: nothing else is needed for the melody
    window = _fretboard_window(5, 10)
    assert set(positions) <= set(window)
    assert song.spot_coverage(song.melody_pcs(s), window, STD) == song.melody_pcs(s)


@pending
def test_s7_pentatonic_box_misses_f_and_b():
    """S7: the P_0 A box has {0,2,4,7,9}; the melody's F and B are outside it."""
    song, s = _load()
    positions = shapes.p_shape_positions(0, 1, STD)
    assert len(positions) == 12
    assert {fret for _, fret in positions} <= set(range(5, 9))
    covered = song.spot_coverage(song.melody_pcs(s), positions, STD)
    assert covered == pitch.pentatonic(0) == frozenset({0, 2, 4, 7, 9})
    assert song.melody_pcs(s) - covered == frozenset({5, 11})


@pending
def test_s7_melody_notes_outside_the_pentatonic_box_are_seven_of_forty_three():
    """S7: F sounds twice and B five times in the melody: 7 of 43 notes need a note off the box."""
    song, s = _load()
    outside = song.melody_pcs(s) - pitch.pentatonic(0)
    counts = song.melody_pc_counts(s)
    assert outside == frozenset({5, 11})
    assert sum(counts[x] for x in outside) == 7
    assert sum(1 for midi in s.melody if midi % 12 in outside) == 7


@pending
def test_s7_f_and_b_near_the_pentatonic_box():
    """S7: inside frets 5 to 8 the F is at (1, 8) and (4, 6), the B at (0, 7) and (5, 7)."""
    song, _ = _load()
    window = _fretboard_window(5, 8)
    assert [p for p in window if tuning.note_at(STD, *p) == 5] == [(1, 8), (4, 6)]
    assert [p for p in window if tuning.note_at(STD, *p) == 11] == [(0, 7), (5, 7)]
    assert song.spot_coverage({5, 11}, window, STD) == frozenset({5, 11})
    assert song.spot_coverage({5, 11}, shapes.p_shape_positions(0, 1, STD), STD) == frozenset()


@pending
@given(
    pcs=st.frozensets(st.integers(0, 11)),
    lo=st.integers(0, 12),
    width=st.integers(0, 6),
)
def test_s7_spot_coverage_is_brute_force(pcs, lo, width):
    """S7 (property): ``spot_coverage`` is the pitch classes of ``pcs`` found in the positions."""
    from fretboard import song

    positions = _fretboard_window(lo, lo + width)
    sounded = {tuning.note_at(STD, string, fret) for string, fret in positions}
    assert song.spot_coverage(pcs, positions, STD) == frozenset(pcs) & sounded
