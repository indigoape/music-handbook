"""Tests for ``fretboard.tuning``: open strings and fret arithmetic.

Rule: "Same place, new key", Appendix A (all-fourths tuning) and Appendix B, Proposition
"Fret arithmetic" (on a string whose open note is o, fret n sounds o + n mod 12).

API under test (string 0 is the low E; a ``Tuning`` is a tuple of six open pitch classes):

- ``tuning(name) -> Tuning``: ``"standard"`` or ``"all-fourths"``; ``ValueError`` for others.
- ``open_offsets(tun) -> tuple[int, ...]``: unreduced semitones above the low string.
- ``note_at(tun, string, fret) -> int``: pitch class, ``(open + fret) mod 12``.
- ``fret_for(tun, string, note) -> int``: lowest fret in 0..11 sounding ``note``.
"""

import pytest
from hypothesis import given
from hypothesis import strategies as st

from fretboard import tuning

pytestmark = pytest.mark.xfail(
    strict=True, raises=NotImplementedError, reason="awaiting implementation"
)

strings = st.integers(0, 5)
frets = st.integers(0, 24)
pitch_classes = st.integers(0, 11)
names = st.sampled_from(["standard", "all-fourths"])


# --- The tunings ---------------------------------------------------------------------------------


def test_standard_tuning_is_4_9_2_7_11_4():
    assert tuning.tuning("standard") == (4, 9, 2, 7, 11, 4)


def test_all_fourths_tuning_is_4_9_2_7_0_5():
    assert tuning.tuning("all-fourths") == (4, 9, 2, 7, 0, 5)


def test_unknown_tuning_name_is_an_error():
    with pytest.raises(ValueError, match="tuning"):
        tuning.tuning("dropped-d")


def test_standard_strings_step_by_5_except_g_to_b_which_is_4():
    t = tuning.tuning("standard")
    assert [(t[i + 1] - t[i]) % 12 for i in range(5)] == [5, 5, 5, 4, 5]


def test_all_fourths_strings_each_step_by_5():
    t = tuning.tuning("all-fourths")
    assert [(t[i + 1] - t[i]) % 12 for i in range(5)] == [5, 5, 5, 5, 5]


def test_open_offsets():
    assert tuning.open_offsets(tuning.tuning("standard")) == (0, 5, 10, 15, 19, 24)
    assert tuning.open_offsets(tuning.tuning("all-fourths")) == (0, 5, 10, 15, 20, 25)


def test_standard_tuning_spans_exactly_two_octaves():
    # Appendix A: swapping one fourth for a major third makes the span exactly 24.
    assert tuning.open_offsets(tuning.tuning("standard"))[-1] == 24


# --- The lattice formulas of Appendix A ----------------------------------------------------------


@given(strings, frets)
def test_standard_lattice_formula(s, f):
    # pi_std(s, f) = 4 + 5s + f - [s >= 4]  (mod 12)
    expected = (4 + 5 * s + f - (1 if s >= 4 else 0)) % 12
    assert tuning.note_at(tuning.tuning("standard"), s, f) == expected


@given(strings, frets)
def test_all_fourths_lattice_formula(s, f):
    # pi_4(s, f) = 4 + 5s + f  (mod 12)
    assert tuning.note_at(tuning.tuning("all-fourths"), s, f) == (4 + 5 * s + f) % 12


@given(st.integers(0, 4), st.integers(5, 24))
def test_all_fourths_equal_note_vectors(s, f):
    # (1, -5): one string up, five frets down, is the same note.
    t = tuning.tuning("all-fourths")
    assert tuning.note_at(t, s + 1, f - 5) == tuning.note_at(t, s, f)


@given(strings, st.integers(0, 12))
def test_all_fourths_equal_note_vector_0_12(s, f):
    t = tuning.tuning("all-fourths")
    assert tuning.note_at(t, s, f + 12) == tuning.note_at(t, s, f)


@given(strings, frets)
def test_top_two_strings_are_one_semitone_higher_in_all_fourths(s, f):
    std, af = tuning.tuning("standard"), tuning.tuning("all-fourths")
    shift = 1 if s >= 4 else 0
    assert tuning.note_at(af, s, f) == (tuning.note_at(std, s, f) + shift) % 12


# --- Proposition "Fret arithmetic" ---------------------------------------------------------------


@given(names, strings, frets)
def test_fret_n_is_open_plus_n(name, s, n):
    t = tuning.tuning(name)
    assert tuning.note_at(t, s, n) == (t[s] + n) % 12


@given(names, strings, frets)
def test_twelfth_fret_is_the_same_note_an_octave_up(name, s, n):
    t = tuning.tuning(name)
    assert tuning.note_at(t, s, n + 12) == tuning.note_at(t, s, n)
    assert tuning.note_at(t, s, 12) == t[s]


@given(names, strings, pitch_classes)
def test_fret_for_finds_the_lowest_fret(name, s, x):
    t = tuning.tuning(name)
    f = tuning.fret_for(t, s, x)
    assert 0 <= f <= 11
    assert tuning.note_at(t, s, f) == x


def test_fret_to_note_drill_answers():
    # Exercise "Standard tuning, fret to note": A, E, F, B, G, C, A.
    std = tuning.tuning("standard")
    cases = [(0, 5, 9), (1, 7, 4), (2, 3, 5), (3, 4, 11), (4, 8, 7), (5, 8, 0), (1, 12, 9)]
    for s, f, expected in cases:
        assert tuning.note_at(std, s, f) == expected


def test_note_to_fret_drill_answers():
    # Exercise "Standard tuning, note to fret": C on D string 10; B on G string 4; E on B string 5;
    # G on low E 3; F# on A string 9.
    std = tuning.tuning("standard")
    assert tuning.fret_for(std, 2, 0) == 10
    assert tuning.fret_for(std, 3, 11) == 4
    assert tuning.fret_for(std, 4, 4) == 5
    assert tuning.fret_for(std, 0, 7) == 3
    assert tuning.fret_for(std, 1, 6) == 9


def test_all_fourths_drill_answers():
    af, std = tuning.tuning("all-fourths"), tuning.tuning("standard")
    # (a) Fret 5 up all six strings: A D G C F Bb.
    assert [tuning.note_at(af, s, 5) for s in range(6)] == [9, 2, 7, 0, 5, 10]
    # (b) Top string (F): A at fret 4, C at fret 7. In standard: frets 5 and 8.
    assert (tuning.fret_for(af, 5, 9), tuning.fret_for(af, 5, 0)) == (4, 7)
    assert (tuning.fret_for(std, 5, 9), tuning.fret_for(std, 5, 0)) == (5, 8)
    # (c) E and G on the fifth string: standard B string 5 and 8; all-fourths C string 4 and 7.
    assert (tuning.fret_for(std, 4, 4), tuning.fret_for(std, 4, 7)) == (5, 8)
    assert (tuning.fret_for(af, 4, 4), tuning.fret_for(af, 4, 7)) == (4, 7)


def test_standard_primer_anchor_and_the_three_cs():
    std = tuning.tuning("standard")
    assert tuning.note_at(std, 0, 5) == 9  # low E fret 5 is A
    assert tuning.note_at(std, 3, 5) == 0  # G string fret 5 is C
    assert tuning.note_at(std, 0, 8) == tuning.note_at(std, 5, 8) == 0  # the other two Cs
