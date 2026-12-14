"""Tests for what the song chapter prints and draws, and for the octave the guitar plays it in.

Rule: the propositions S2 to S7 of ``tests/test_song.py`` (the melody's notes, the chords outside
M_0, the chord-change costs, part 3 against the song, one spot at fret 5). The tables here print
those facts, so these tests pin the printed rows. Two further facts the chapter states:

S7a (the octave). Guitar music is written an octave above where it sounds, so the melody, written
   E4 to G5 (MIDI 64 to 79), sounds E3 to G4 (52 to 67) on the guitar (``song.sounding``). A
   position's sounding pitch is ``tuning.midi_at``: the low E string open is E2, MIDI 40, and the
   others are ``tuning.open_offsets`` above it.
S7b (where to reach, at real pitch). Every sounding melody note is somewhere in the M_0 shape 6
   box. In the P_0 shape 1 box every sounding note is there except F3 (53, twice) and B3 (59, five
   times). F3 is at (1, 8), inside frets 5 to 8, one fret above the box on the A string. No B3 lies
   in frets 5 to 8; the nearest are (3, 4), a fret below the box on the G string, and (2, 9), the
   M_0 box's own B3 on the D string.

S4a (bar by bar). The melody has 3 3 3 3 3 3 2 1 3 3 3 3 3 3 2 2 notes a bar. Every F and B in
   it falls on a bar whose chord holds that note (F on the F chord, B on the E chord), so the
   notes the pentatonic box lacks are chord tones. In the D bars (3 and 11) melody and chord give
   {0, 2, 6, 9}, inside one major scale only: M_7, A Dorian, one fifth from M_0. In bars 7 and 14
   the E chord under D and B gives {2, 4, 8, 11}, inside M_9 only (A Ionian, three fifths away),
   but also inside S_0 and the minor S on A with nothing changed: G# B D are three notes of the
   G# diminished seventh.

New API (beyond ``tests/test_song.py``):

- ``Song.notes_per_bar`` and ``song.bar_pcs(song) -> tuple[frozenset[int], ...]``: the melody's
  pitch classes bar by bar.
- ``tuning.midi_at(tun, string, fret) -> int``: MIDI number sounded at ``(string, fret)``.
- ``song.GUITAR_OCTAVE`` (12) and ``song.sounding(song) -> tuple[int, ...]``: the melody's MIDI
  numbers an octave down, as a guitarist reads the notation.
- ``song.positions_of(midi, positions, tun) -> list[Position]``: those of ``positions`` that
  sound exactly ``midi``, in the order given.
- ``tables.melody_notes(counts, against, name)``, ``tables.chord_changes(symbols, chords)``,
  ``tables.song_scales(rows, scales)`` and ``figures.song_spot(sounding)``.
"""

from __future__ import annotations

import xml.etree.ElementTree as ET
from pathlib import Path

import pytest
from hypothesis import given
from hypothesis import strategies as st

from fretboard import figures, pitch, shapes, tables, tuning

SCORE = Path(__file__).resolve().parent.parent / "scores" / "house-of-the-rising-sun.abc"
STD = tuning.tuning("standard")
AFT = tuning.tuning("all-fourths")

AM, C, D, F, E = (
    frozenset({9, 0, 4}),
    frozenset({0, 4, 7}),
    frozenset({2, 6, 9}),
    frozenset({5, 9, 0}),
    frozenset({4, 8, 11}),
)
CYCLE = ("Am", "C", "D", "F", "Am", "C", "E", "E", "Am", "C", "D", "F", "Am", "E", "Am", "E")
CHORDS = {"Am": AM, "C": C, "D": D, "F": F, "E": E}


@pytest.fixture(scope="module")
def tune():
    from fretboard import song

    return song, song.load(SCORE)


def _window(lo, hi):
    return [(string, fret) for string in range(6) for fret in range(lo, hi + 1)]


# --- S4a: bar by bar ----------------------------------------------------------------------------


def test_s4a_notes_per_bar(tune):
    song, s = tune
    assert s.notes_per_bar == (3, 3, 3, 3, 3, 3, 2, 1, 3, 3, 3, 3, 3, 3, 2, 2)
    assert sum(s.notes_per_bar) == len(s.melody)
    assert song.bar_pcs(s)[0] == frozenset({9, 0})
    assert frozenset().union(*song.bar_pcs(s)) == song.melody_pcs(s)


def test_s4a_f_and_b_are_chord_tones_where_they_sound(tune):
    """S4a: F only over the F chord, B only over the E chord."""
    song, s = tune
    for symbol, bar, chord in zip(s.chords, song.bar_pcs(s), song.chord_pcs(s), strict=True):
        assert (bar & {5, 11}) <= chord
        if 5 in bar:
            assert symbol == "F"
        if 11 in bar:
            assert symbol == "E"


def test_s4a_the_d_bars_are_a_dorian(tune):
    """S4a: melody and chord in bars 3 and 11 lie in M_7 only, heard from A as Dorian."""
    song, s = tune
    for i in (2, 10):
        notes = song.bar_pcs(s)[i] | song.chord_pcs(s)[i]
        assert notes == frozenset({0, 2, 6, 9})
        assert song.covering_modes(notes, 9) == [(7, "Dorian")]


def test_s4a_the_e_bars_under_d_read_as_a_major_or_as_part_3(tune):
    """S4a: bars 7 and 14 lie only in M_9 among major scales, and in both part 3 scales."""
    song, s = tune
    for i in (6, 13):
        notes = song.bar_pcs(s)[i] | song.chord_pcs(s)[i]
        assert notes == frozenset({2, 4, 8, 11})
        assert song.covering_modes(notes, 9) == [(9, "Ionian")]
        assert notes <= pitch.sixth_diminished(0)
        assert notes <= pitch.minor_sixth_diminished(9)
        assert notes - {4} <= pitch.diminished_seventh(8)


# --- S7a: the octave -----------------------------------------------------------------------------


def test_s7a_midi_at_open_strings():
    """S7a: standard tuning is E2 A2 D3 G3 B3 E4; all-fourths ends C4 F4."""
    assert [tuning.midi_at(STD, s, 0) for s in range(6)] == [40, 45, 50, 55, 59, 64]
    assert [tuning.midi_at(AFT, s, 0) for s in range(6)] == [40, 45, 50, 55, 60, 65]
    assert tuning.midi_at(STD, 0, 5) == 45  # the anchor A at fret 5 is A2


@given(st.integers(0, 5), st.integers(0, 24))
def test_s7a_midi_at_agrees_with_note_at(string, fret):
    """S7a (property): the MIDI number reduced mod 12 is the pitch class ``note_at`` gives."""
    assert tuning.midi_at(STD, string, fret) % 12 == tuning.note_at(STD, string, fret)
    assert tuning.midi_at(STD, string, fret + 1) == tuning.midi_at(STD, string, fret) + 1


def test_s7a_the_melody_sounds_e3_to_g4(tune):
    """S7a: written E4 to G5, the melody sounds an octave lower on the guitar."""
    song, s = tune
    assert song.GUITAR_OCTAVE == 12
    sounding = song.sounding(s)
    assert sounding == tuple(m - 12 for m in s.melody)
    assert (min(sounding), max(sounding)) == (52, 67)


def test_s7a_positions_of_keeps_the_given_order(tune):
    """S7a: ``positions_of`` filters the positions to those sounding one MIDI number."""
    song, _ = tune
    assert song.positions_of(59, _window(0, 12), STD) == [(2, 9), (3, 4), (4, 0)]
    assert song.positions_of(59, [], STD) == []


# --- S7b: where to reach, at real pitch -----------------------------------------------------------


def test_s7b_the_m0_box_holds_every_sounding_note(tune):
    """S7b: each of the melody's sounding pitches is in the M_0 shape 6 box."""
    song, s = tune
    box = shapes.m_shape_positions(0, 6, STD)
    assert all(song.positions_of(m, box, STD) for m in set(song.sounding(s)))
    assert song.positions_of(59, box, STD) == [(2, 9)]
    assert song.positions_of(53, box, STD) == [(1, 8)]


def test_s7b_the_p0_box_lacks_only_f3_and_b3(tune):
    """S7b: off the P_0 shape 1 box are F3 (twice) and B3 (five times), 7 of 43 notes."""
    song, s = tune
    box = shapes.p_shape_positions(0, 1, STD)
    missing = [m for m in song.sounding(s) if not song.positions_of(m, box, STD)]
    assert sorted(set(missing)) == [53, 59]
    assert (missing.count(53), missing.count(59), len(missing)) == (2, 5, 7)


def test_s7b_where_to_reach_for_f3_and_b3(tune):
    """S7b: F3 at (1, 8) inside frets 5 to 8; B3 only outside them, at (3, 4) or (2, 9)."""
    song, _ = tune
    assert song.positions_of(53, _window(5, 8), STD) == [(1, 8)]
    assert song.positions_of(59, _window(5, 8), STD) == []
    assert song.positions_of(59, _window(4, 9), STD) == [(2, 9), (3, 4)]
    assert (3, 5) in shapes.p_shape_positions(0, 1, STD)  # the box's lowest G-string note


# --- Tables --------------------------------------------------------------------------------------


def test_melody_notes_table(tune):
    """S2 and S7: each melody note, how often it sounds, and whether P_0 has it."""
    song, s = tune
    out = tables.melody_notes(song.melody_pc_counts(s), pitch.pentatonic(0), "$P_0$")
    assert out.splitlines() == [
        "| note | $x$ | times | in $P_0$ |",
        "|:--|:-:|:-:|:-:|",
        "| C | 0 | 10 | yes |",
        "| D | 2 | 8 | yes |",
        "| E | 4 | 8 | yes |",
        "| F | 5 | 2 | no |",
        "| G | 7 | 1 | yes |",
        "| A | 9 | 9 | yes |",
        "| B | 11 | 5 | no |",
        "| all | | 43 | 36 |",
    ]


def test_chord_changes_table(tune):
    """S5: each different change once, in the order the verse first makes it, with its count."""
    song, s = tune
    out = tables.chord_changes(song.chord_symbols(s), song.chord_pcs(s))
    assert out.splitlines() == [
        "| change | times | shared | motion | $k$ | as a key change |",
        "|:--|:-:|:-:|:-:|:-:|:--|",
        "| Am $\\to$ C | 3 | 2 | 2 | none | minor to major |",
        "| C $\\to$ D | 2 | 0 | 6 | $+2$ | M2 up |",
        "| D $\\to$ F | 2 | 1 | 3 | $-3$ | m3 up |",
        "| F $\\to$ Am | 2 | 2 | 1 | none | major to minor |",
        "| C $\\to$ E | 1 | 1 | 2 | $+4$ | M3 up |",
        "| E $\\to$ E | 1 | 3 | 0 | $0$ | same chord |",
        "| E $\\to$ Am | 2 | 1 | 2 | none | major to minor |",
        "| Am $\\to$ E | 2 | 1 | 2 | none | minor to major |",
    ]


def test_chord_changes_table_needs_one_chord_per_symbol():
    with pytest.raises(ValueError, match=r".+"):
        tables.chord_changes(["Am", "C"], [AM])


def test_song_scales_table(tune):
    """S4 and S6: each chord and the melody against M_0, S_0 and the minor S on A."""
    song, s = tune
    rows = [(sym, CHORDS[sym]) for sym in ("Am", "C", "D", "F", "E")]
    rows.append(("melody", song.melody_pcs(s)))
    scales = [
        ("$M_0$", pitch.major_scale(0)),
        ("$S_0$", pitch.sixth_diminished(0)),
        ("$S^-_9$", pitch.minor_sixth_diminished(9)),
    ]
    assert tables.song_scales(rows, scales).splitlines() == [
        "| | notes | $M_0$ | $S_0$ | $S^-_9$ |",
        "|:--|:--|:-:|:-:|:-:|",
        "| Am | A C E | yes | yes | yes |",
        "| C | C E G | yes | yes | no G |",
        "| D | D F♯ A | no F♯ | no F♯ | yes |",
        "| F | F A C | yes | yes | yes |",
        "| E | E G♯ B | no G♯ | yes | yes |",
        "| melody | A B C D E F G | yes | yes | no G |",
    ]


def test_song_tables_keep_natural_width_in_the_pdf(tune):
    # Pipe-table rows over 72 columns make Pandoc wrap the cells.
    song, s = tune
    made = [
        tables.melody_notes(song.melody_pc_counts(s), pitch.pentatonic(0), "$P_0$"),
        tables.chord_changes(song.chord_symbols(s), song.chord_pcs(s)),
        tables.song_scales([("melody", song.melody_pcs(s))], [("$M_0$", pitch.major_scale(0))]),
    ]
    assert all(len(row) <= 72 for out in made for row in out.splitlines())


# --- Figure --------------------------------------------------------------------------------------


def test_song_spot_figure(tune):
    """S7b: two boxes at fret 5; blue marks F3 and B3, in the M_0 box and as reaches from P_0."""
    song, s = tune
    svg = figures.song_spot(song.sounding(s))
    root = ET.fromstring(svg)
    assert root.tag == "{http://www.w3.org/2000/svg}svg"
    assert root.get("viewBox")
    blue = f'fill="{figures.PALETTE["shared"]}"'
    # M_0 box: (1, 8) F3 and (2, 9) B3; P_0 box reaches: (1, 8) F3, (2, 9) and (3, 4) B3.
    assert svg.count(blue) == 5


# --- The score as printed ------------------------------------------------------------------------


def test_score_lines_fit_the_page():
    """S1: the chapter prints the ABC file, so no line is wider than a PDF code block (80)."""
    lines = SCORE.read_text(encoding="utf-8").splitlines()
    assert all(len(line) <= 80 for line in lines)


def test_score_names_the_earliest_records():
    """S1: the S: lines name the 1933 and 1937 recordings that document the tune as traditional."""
    text = SCORE.read_text(encoding="utf-8")
    sources = " ".join(line[2:] for line in text.splitlines() if line.startswith("S:"))
    for fact in ("Ashley", "Foster", "1933", "Georgia Turner", "Lomax", "Library of Congress"):
        assert fact in sources, fact
    assert "1937" in sources


# --- music21 stays optional ---------------------------------------------------------------------


def test_importing_the_package_does_not_load_music21():
    """music21 is in the ``book`` group only: no module of ``fretboard`` imports it at load time."""
    import subprocess
    import sys

    code = (
        "import sys\n"
        "from fretboard import cost, figures, fifths, pitch, shapes, song, tables, tuning, walk\n"
        "print('music21' in sys.modules)\n"
    )
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True)
    assert out.stdout.strip() == "False"


# --- The practice plan (the chapter's exercises) ---------------------------------------------


def test_exr_song_box_one_place_for_each_pitch(tune):
    """@exr-song-box: eight pitches, E3 to G4, one place each in the M_0 box, strings 1 to 4."""
    song, s = tune
    box = shapes.m_shape_positions(0, 6, STD)
    where = {m: song.positions_of(m, box, STD) for m in sorted(set(song.sounding(s)))}
    assert where == {
        52: [(1, 7)],
        53: [(1, 8)],
        57: [(2, 7)],
        59: [(2, 9)],
        60: [(3, 5)],
        62: [(3, 7)],
        64: [(3, 9)],
        67: [(4, 8)],
    }


def test_exr_song_dorian_shape_2_of_m7_moves_two_dots_one_fret(tune):
    """@exr-song-dorian: at the A anchor M_7 is shape 2; against M_0 shape 6 only F becomes F#."""
    assert (2, 7) in shapes.m_shapes_at_spot(9)
    old = set(shapes.m_shape_positions(0, 6, STD))
    new = set(shapes.m_shape_positions(7, 2, STD))
    assert sorted(old - new) == [(1, 8), (4, 6)]
    assert sorted(new - old) == [(1, 9), (4, 7)]


def test_exr_song_g_sharp_near_the_spot():
    """@exr-song-e-bars: G# in frets 4 to 9 is at (0, 4), (2, 6), (4, 9) and (5, 4)."""
    found = [p for p in _window(4, 9) if tuning.note_at(STD, *p) == 8]
    assert found == [(0, 4), (2, 6), (4, 9), (5, 4)]


@given(st.integers(0, 11))
def test_exr_song_transpose_keeps_every_cost(t):
    """@exr-song-transpose: moving every chord by t keeps shared notes, motion and k."""
    from fretboard import song

    chords = [CHORDS[sym] for sym in CYCLE]
    moved = [frozenset((x + t) % 12 for x in c) for c in chords]
    assert song.chord_change_costs(moved) == song.chord_change_costs(chords)


def test_exr_song_transpose_to_e_minor(tune):
    """@exr-song-transpose: up a fifth the melody is in M_7 only, E Aeolian."""
    song, s = tune
    moved = frozenset((x + 7) % 12 for x in song.melody_pcs(s))
    assert song.covering_modes(moved, 4) == [(7, "Aeolian")]


# --- Further facts the chapter's text states ------------------------------------------------------


def test_s6a_only_the_d_bars_leave_s0(tune):
    """@sec-song: melody and chord stay in S_0 in 14 of 16 bars; bars 3 and 11 leave it."""
    song, s = tune
    s0 = pitch.sixth_diminished(0)
    bars = zip(song.bar_pcs(s), song.chord_pcs(s), strict=True)
    outside = [i for i, (bar, chord) in enumerate(bars, start=1) if not (bar | chord) <= s0]
    assert outside == [3, 11]


def test_s6a_the_one_g_is_in_bar_6_over_c(tune):
    """@sec-song: the melody's only G is in bar 6, over the C chord."""
    song, s = tune
    assert [i for i, bar in enumerate(song.bar_pcs(s), start=1) if 7 in bar] == [6]
    assert s.chords[5] == "C"
    assert song.melody_pc_counts(s)[7] == 1


def test_s6a_the_two_part_3_scales_share_am_and_d8():
    """@sec-song: S_0 and the minor S on A share A C E and G# B D F, seven notes."""
    both = pitch.sixth_diminished(0) & pitch.minor_sixth_diminished(9)
    assert both == AM | pitch.diminished_seventh(8)
    assert len(both) == 7
    assert (
        pitch.diminished_seventh(11) == pitch.diminished_seventh(20) == pitch.diminished_seventh(8)
    )


def test_s5a_a_major_triad_is_not_a_run_in_fifths():
    """@sec-song: phi(C E G) = {0, 4, 1}, longest run 2, so the window argument does not apply."""
    from fretboard import fifths

    assert fifths.phi_set(C) == frozenset({0, 1, 4})
    assert fifths.longest_run(C) == 2
    assert all(fifths.longest_run(chord) == 2 for chord in CHORDS.values())


def test_s5a_motion_of_c_to_d_is_the_largest_in_the_verse(tune):
    song, s = tune
    motions = [change.motion for change in song.chord_change_costs(song.chord_pcs(s))]
    assert max(motions) == 6
    assert min(m for m in motions if m) == 1
