"""Tests for ``fretboard.pitch``: pitch classes, names and scales.

Rule: "Same place, new key", Definition "Pitch classes", Definition "Minor pentatonic" and
Appendix B (integer pitch notation: a primer).

API under test (all pure functions):

- ``pc(x) -> int``: ``x mod 12``, in 0..11.
- ``transpose(x, t) -> int``: ``(x + t) mod 12``.
- ``interval(x, y) -> int``: ``(y - x) mod 12``, the interval up from x to y.
- ``note_name(x, *, flats=False) -> str``: ASCII name, ``"C#"`` or (flats) ``"Db"``.
- ``parse_note(name) -> int``: inverse of ``note_name``; accepts both spellings.
- ``minor_pentatonic_degrees() -> (0, 3, 5, 7, 10)``.
- ``minor_pentatonic(r) -> frozenset[int]``: P(r) = r + D.
- ``major_scale(r) -> frozenset[int]``: the seven-note major scale on r.
"""

import pytest
from hypothesis import given
from hypothesis import strategies as st

from fretboard import pitch

pytestmark = pytest.mark.xfail(
    strict=True, raises=NotImplementedError, reason="awaiting implementation"
)

SHARP = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
FLAT = ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]
pitch_classes = st.integers(min_value=0, max_value=11)
any_ints = st.integers(min_value=-1000, max_value=1000)


# --- Definition "Pitch classes": Z_12, transposition is x -> x + t -------------------------------


def test_pc_examples():
    assert pitch.pc(12) == 0
    assert pitch.pc(-1) == 11
    assert pitch.pc(16) == 4
    assert pitch.pc(-3) == 9


@given(any_ints)
def test_pc_is_in_range_and_congruent(x):
    assert 0 <= pitch.pc(x) <= 11
    assert (pitch.pc(x) - x) % 12 == 0


def test_transpose_examples_from_appendix_b():
    # "A up a fifth is 9 + 7 = 16 = 4, which is E."
    assert pitch.transpose(9, 7) == 4
    # "D down a fourth is 2 - 5 = -3 = 9, which is A."
    assert pitch.transpose(2, -5) == 9


@given(pitch_classes, any_ints)
def test_transpose_is_addition_mod_12(x, t):
    assert pitch.transpose(x, t) == (x + t) % 12


@given(pitch_classes, any_ints)
def test_transpose_round_trip(x, t):
    assert pitch.transpose(pitch.transpose(x, t), -t) == x


@given(pitch_classes, st.integers(0, 12))
def test_going_down_t_is_going_up_12_minus_t(x, t):
    # Appendix B: "Going down t is the same as going up 12 - t."
    assert pitch.transpose(x, -t) == pitch.transpose(x, 12 - t)


@given(pitch_classes)
def test_an_octave_is_nothing(x):
    assert pitch.transpose(x, 12) == x


# --- Appendix B: the interval from x to y is y - x mod 12 ----------------------------------------


@pytest.mark.parametrize(
    ("x", "y", "expected"),
    [
        (9, 4, 7),  # A to E, a fifth
        (4, 9, 5),  # E to A, a fourth
        (11, 2, 3),  # B to D, a minor third
        (7, 5, 10),  # G to F, a minor seventh
        (0, 9, 9),  # C to A, a major sixth
        (5, 0, 7),  # F to C, a fifth
    ],
)
def test_interval_drill_answers(x, y, expected):
    assert pitch.interval(x, y) == expected


@given(pitch_classes, pitch_classes)
def test_interval_takes_x_to_y(x, y):
    assert 0 <= pitch.interval(x, y) <= 11
    assert pitch.transpose(x, pitch.interval(x, y)) == y


# --- Appendix B: the twelve numbers and their names ----------------------------------------------


@pytest.mark.parametrize("x", range(12))
def test_note_names_match_the_primer_table(x):
    assert pitch.note_name(x) == SHARP[x]
    assert pitch.note_name(x, flats=True) == FLAT[x]


def test_enharmonic_names_share_a_number():
    # "C# and Db are both 1."
    assert pitch.parse_note("C#") == pitch.parse_note("Db") == 1


@pytest.mark.parametrize(
    ("names", "numbers"),
    [
        # Exercise "Name the number" and its answer.
        (["F#", "Bb", "E", "Ab", "D#", "G", "B", "F", "C#", "A"], [6, 10, 4, 8, 3, 7, 11, 5, 1, 9]),
        # Exercise "Number to note" read back: 9, 2, 11, 1, 8, 5, 10, 3, 6, 4.
        (["A", "D", "B", "C#", "G#", "F", "A#", "D#", "F#", "E"], [9, 2, 11, 1, 8, 5, 10, 3, 6, 4]),
    ],
)
def test_parse_note_drill_answers(names, numbers):
    assert [pitch.parse_note(n) for n in names] == numbers


@given(pitch_classes, st.booleans())
def test_parse_note_inverts_note_name(x, flats):
    assert pitch.parse_note(pitch.note_name(x, flats=flats)) == x


def test_white_keys_are_0_2_4_5_7_9_11():
    assert [pitch.parse_note(n) for n in "CDEFGAB"] == [0, 2, 4, 5, 7, 9, 11]


@pytest.mark.parametrize(
    ("x", "t", "expected"),
    [
        # Exercise "Quick adds" with its answers.
        (9, 7, 4),
        (4, 5, 9),
        (11, 3, 2),
        (7, 10, 5),
        (2, -5, 9),
        (0, -1, 11),
        (9, 9, 6),
        (4, 12, 4),
    ],
)
def test_quick_adds(x, t, expected):
    assert pitch.transpose(x, t) == expected


# --- Definition "Minor pentatonic": P(r) = r + D, D = {0, 3, 5, 7, 10} ----------------------------


def test_degrees():
    assert pitch.minor_pentatonic_degrees() == (0, 3, 5, 7, 10)


def test_worked_examples_from_the_book():
    assert pitch.minor_pentatonic(9) == frozenset({9, 0, 2, 4, 7})  # A C D E G
    assert pitch.minor_pentatonic(4) == frozenset({4, 7, 9, 11, 2})  # E G A B D
    assert pitch.minor_pentatonic(2) == frozenset({2, 5, 7, 9, 0})  # D F G A C


def test_a_minor_and_e_minor_share_d_e_g_a():
    a, e = pitch.minor_pentatonic(9), pitch.minor_pentatonic(4)
    assert a & e == frozenset({2, 4, 7, 9})
    assert a - e == frozenset({0})  # C
    assert e - a == frozenset({11})  # B


@given(pitch_classes)
def test_pentatonic_has_five_notes_and_is_r_plus_d(r):
    p = pitch.minor_pentatonic(r)
    assert p == frozenset((r + d) % 12 for d in (0, 3, 5, 7, 10))
    assert len(p) == 5


@given(pitch_classes, any_ints)
def test_transposing_a_scale_transposes_its_notes(r, t):
    expected = frozenset(pitch.transpose(x, t) for x in pitch.minor_pentatonic(r))
    assert pitch.minor_pentatonic(pitch.transpose(r, t)) == expected


# --- Seven-note scale (used by the book's Exercise on the major scale) ---------------------------


def test_c_major_is_the_white_keys():
    assert pitch.major_scale(0) == frozenset({0, 2, 4, 5, 7, 9, 11})


def test_g_major_has_f_sharp():
    assert pitch.major_scale(7) == frozenset({7, 9, 11, 0, 2, 4, 6})


@given(pitch_classes)
def test_major_scale_is_transposed_c_major(r):
    assert pitch.major_scale(r) == frozenset((r + x) % 12 for x in (0, 2, 4, 5, 7, 9, 11))
