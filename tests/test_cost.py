"""Tests for ``fretboard.cost``: what a key change costs.

Rule: "One fretboard, every key", Proposition "One fifth, one note, one semitone" and the cost
table.
Transposing a pentatonic scale by k fifths, 1 <= |k| <= 5: (a) the scales share 5 - |k| notes;
(b) exactly |k| notes change, each by one semitone, down if k > 0 and up if k < 0; (c) the
smallest possible total movement is |k| semitones. The same for the seven-note major scale
(Exercise 4): |k| notes change, each one semitone, up for k > 0.

API under test:

- ``shared_notes(a, b) -> int``: size of the intersection of two note collections.
- ``note_changes(n, k) -> frozenset[tuple[int, int]]``: ``(old, new)`` pairs for P_n moved k
  fifths. ``old`` is only in P_n, ``new`` only in the new scale, ``new`` is ``old`` one semitone
  down (k > 0) or up (k < 0). Empty for k = 0. The book's examples start from minor keys r, so
  the tests pass the set ``relative_major(r)``.
- ``min_motion(a, b) -> int``: least total semitone movement over all one-to-one pairings.
"""

import pytest
from hypothesis import given
from hypothesis import strategies as st

from fretboard import cost, fifths, pitch
from fretboard.pitch import relative_major

pitch_classes = st.integers(0, 11)
fifths_1_to_5 = st.integers(-5, 5).filter(lambda k: k != 0)

# Table "Cost of transposing a pentatonic scale by k fifths", from A minor (9):
# k -> (key reached, shared, changed, motion)
COST_TABLE = {
    0: (9, 5, 0, 0),
    1: (4, 4, 1, 1),  # E minor
    -1: (2, 4, 1, 1),  # D minor
    2: (11, 3, 2, 2),  # B minor
    -2: (7, 3, 2, 2),  # G minor
    3: (6, 2, 3, 3),  # F# minor
    -3: (0, 2, 3, 3),  # C minor
    4: (1, 1, 4, 4),  # C# minor
    -4: (5, 1, 4, 4),  # F minor
    5: (8, 0, 5, 5),  # G# minor
    -5: (10, 0, 5, 5),  # Bb minor
}


@pytest.mark.parametrize("k", sorted(COST_TABLE))
def test_cost_table_from_a_minor(k):
    key, shared, changed, motion = COST_TABLE[k]
    assert (key - 9) % 12 == fifths.semitones_for_fifths(k)
    a, b = pitch.minor_pentatonic(9), pitch.minor_pentatonic(key)
    assert cost.shared_notes(a, b) == shared
    assert len(cost.note_changes(relative_major(9), k)) == changed
    assert cost.min_motion(a, b) == motion


def test_shared_notes_counts_the_intersection():
    assert cost.shared_notes({1, 2, 3}, {3, 4}) == 1
    assert cost.shared_notes([1, 2], [5, 6]) == 0
    assert cost.shared_notes({7}, {7}) == 1


# --- (a) shared notes = 5 - |k| ------------------------------------------------------------------


@given(pitch_classes, st.integers(-5, 5))
def test_scales_share_five_minus_abs_k_notes(r, k):
    r2 = pitch.transpose(r, fifths.semitones_for_fifths(k))
    shared = cost.shared_notes(pitch.minor_pentatonic(r), pitch.minor_pentatonic(r2))
    assert shared == 5 - abs(k)


# --- (b) |k| notes change, each by one semitone --------------------------------------------------


@given(pitch_classes, st.integers(-5, 5))
def test_exactly_abs_k_notes_change(r, k):
    assert len(cost.note_changes(relative_major(r), k)) == abs(k)


@given(pitch_classes, fifths_1_to_5)
def test_each_changed_note_moves_one_semitone_down_for_k_positive(r, k):
    r2 = pitch.transpose(r, fifths.semitones_for_fifths(k))
    old_scale, new_scale = pitch.minor_pentatonic(r), pitch.minor_pentatonic(r2)
    changes = cost.note_changes(relative_major(r), k)
    assert {old for old, _ in changes} == old_scale - new_scale
    assert {new for _, new in changes} == new_scale - old_scale
    step = -1 if k > 0 else 1
    for old, new in changes:
        assert new == (old + step) % 12


def test_no_change_for_k_zero():
    assert cost.note_changes(relative_major(9), 0) == frozenset()


@pytest.mark.parametrize(
    ("r", "k", "expected"),
    [
        (9, 1, {(0, 11)}),  # A minor -> E minor: C -> B
        (9, -1, {(4, 5)}),  # A minor -> D minor: E -> F
        (9, 2, {(0, 11), (7, 6)}),  # A minor -> B minor
        # The chain of five keys at one spot, each step a fifth up (figure "chain").
        (2, 1, {(5, 4)}),  # D -> A: F -> E
        (4, 1, {(7, 6)}),  # E -> B: G -> F#
        (11, 1, {(2, 1)}),  # B -> F#: D -> C#
    ],
)
def test_book_examples_of_changed_notes(r, k, expected):
    assert cost.note_changes(relative_major(r), k) == frozenset(expected)


# --- (c) the smallest possible total movement is |k| --------------------------------------------


@given(pitch_classes, st.integers(-5, 5))
def test_minimum_motion_is_abs_k(r, k):
    r2 = pitch.transpose(r, fifths.semitones_for_fifths(k))
    assert cost.min_motion(pitch.minor_pentatonic(r), pitch.minor_pentatonic(r2)) == abs(k)


def test_min_motion_small_cases():
    assert cost.min_motion({0, 4, 7}, {0, 4, 7}) == 0
    assert cost.min_motion({0}, {6}) == 6
    assert cost.min_motion({0}, {11}) == 1  # the short way round the circle
    assert cost.min_motion({0, 4}, {1, 3}) == 2


equal_sized_sets = st.integers(1, 5).flatmap(
    lambda n: st.tuples(
        st.sets(pitch_classes, min_size=n, max_size=n),
        st.sets(pitch_classes, min_size=n, max_size=n),
    )
)


@given(equal_sized_sets)
def test_min_motion_is_symmetric_and_zero_only_for_equal_sets(pair):
    a, b = pair
    assert cost.min_motion(a, b) == cost.min_motion(b, a)
    assert (cost.min_motion(a, b) == 0) == (a == b)


# --- Exercise 4: the seven-note scale, same mechanism, opposite sign -----------------------------


@given(pitch_classes, fifths_1_to_5)
def test_major_scale_changes_abs_k_notes_one_semitone_each_up_for_k_positive(r, k):
    r2 = pitch.transpose(r, fifths.semitones_for_fifths(k))
    old_scale, new_scale = pitch.major_scale(r), pitch.major_scale(r2)
    dropped, added = old_scale - new_scale, new_scale - old_scale
    assert len(dropped) == len(added) == abs(k)
    step = 1 if k > 0 else -1
    assert {(x + step) % 12 for x in dropped} == added


def test_c_major_to_g_major_raises_f_to_f_sharp():
    assert pitch.major_scale(0) - pitch.major_scale(7) == frozenset({5})
    assert pitch.major_scale(7) - pitch.major_scale(0) == frozenset({6})
