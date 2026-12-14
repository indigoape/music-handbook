"""Tests for ``fretboard.shapes``: the five shapes and the key change at a fixed spot.

Rule: "One fretboard, every key", Definition "Shapes and the anchor", Proposition "key change at a
fixed spot" (Delta = D_i - D_j), the 5x5 table (k = c_i - c_j), Proposition "five shapes at one
spot" (order 4, 1, 3, 5, 2) and Appendix A's shape figures.

Keys are major roots n (the set P_n). The guitar facts below are stated for minor keys (A minor
is the minor home note 9), so each test turns the minor key r into its set with
``relative_major(r) = r + 3`` and back with ``relative_minor``; the anchor of shape s of the
minor key r is r + D_s with D = (0, 3, 5, 7, 10).

API under test (shapes are 1..5, keys and anchors are pitch classes, string 0 is the low E):

- ``anchor_pitch(n, shape) -> int``: ``n + a_shape mod 12``, a = (-3, 0, 2, 4, 7).
- ``anchor_fret(n, shape) -> int``: fret of the anchor on the low E string, in 1..12
  (so A minor shape 4 is fret 12, shape 5 is fret 3). Same in standard and all-fourths.
- ``key_for_anchor(anchor, shape) -> int``: ``anchor - a_shape mod 12``.
- ``key_change(i, j) -> int``: ``(D_i - D_j) mod 12``, semitones, 0..11.
- ``key_change_fifths(i, j) -> int``: ``c_i - c_j`` (unreduced; always within -4..4).
- ``key_change_table()``: 5x5 tuple of tuples, ``table[i - 1][j - 1] == key_change_fifths(i, j)``.
- ``change_label(k) -> str``: ``"unison"``, or ``"<P5|P4|M2|m3|M3|m2> <up|down>"``.
- ``shapes_at_spot(anchor) -> list[(shape, n)]``: the five playable shapes by rising key.
- ``shape_positions(n, shape, tun) -> list[(string, fret)]``: 12 positions, low to high, two
  per string. Notes are consecutive scale notes going up from the anchor at
  ``anchor_fret(n, shape)`` on string 0; frets are unreduced non-negative integers.
"""

import itertools

import pytest
from hypothesis import given
from hypothesis import strategies as st

from fretboard import fifths, pitch, shapes, tuning
from fretboard.pitch import relative_major, relative_minor

D = (0, 3, 5, 7, 10)
pitch_classes = st.integers(0, 11)
shape_numbers = st.integers(1, 5)
tuning_names = st.sampled_from(["standard", "all-fourths"])

# Table "Key change in fifths, k = c_i - c_j", from shape i (row) to shape j (column).
BOOK_TABLE = (
    (0, +3, +1, -1, +2),
    (-3, 0, -2, -4, -1),
    (-1, +2, 0, -2, +1),
    (+1, +4, +2, 0, +3),
    (-2, +1, -1, -3, 0),
)
# The interval printed beside each entry of that table.
BOOK_LABELS = {
    (1, 2): "m3 down",
    (1, 3): "P5 up",
    (1, 4): "P4 up",
    (1, 5): "M2 up",
    (2, 1): "m3 up",
    (2, 3): "M2 down",
    (2, 4): "M3 down",
    (2, 5): "P4 up",
    (3, 1): "P4 up",
    (3, 2): "M2 up",
    (3, 4): "M2 down",
    (3, 5): "P5 up",
    (4, 1): "P5 up",
    (4, 2): "M3 up",
    (4, 3): "M2 up",
    (4, 5): "m3 down",
    (5, 1): "M2 down",
    (5, 2): "P5 up",
    (5, 3): "P4 up",
    (5, 4): "m3 up",
}


# --- Definition "Shapes and the anchor": p = r + D_s ---------------------------------------------


def test_a_minor_anchors():
    assert [shapes.anchor_pitch(relative_major(9), s) for s in range(1, 6)] == [
        9,
        0,
        2,
        4,
        7,
    ]  # A C D E G


@given(pitch_classes, shape_numbers)
def test_anchor_pitch_is_key_plus_degree(r, s):
    assert shapes.anchor_pitch(relative_major(r), s) == (r + D[s - 1]) % 12


@given(pitch_classes, shape_numbers)
def test_anchor_pitch_is_a_note_of_the_scale(r, s):
    assert shapes.anchor_pitch(relative_major(r), s) in pitch.minor_pentatonic(r)


def test_a_minor_anchor_frets():
    # Shape 1 at fret 5 (the overlay figure), shape 3 at fret 10 and shape 4 at fret 12, shape 5
    # at fret 3 (the five-shape figure: shape 5 frets 2-5), shape 2 at fret 8.
    assert [shapes.anchor_fret(relative_major(9), s) for s in range(1, 6)] == [5, 8, 10, 12, 3]


def test_other_anchor_frets_from_the_book():
    # Exercise 2: anchor G is at low E fret 3, for G minor shape 1 and C minor shape 4.
    assert shapes.anchor_fret(relative_major(7), 1) == 3
    assert shapes.anchor_fret(relative_major(0), 4) == 3
    assert (
        shapes.anchor_fret(relative_major(1), 4) == 4
    )  # C# minor shape 4 is anchored on G# at fret 4
    assert shapes.anchor_fret(relative_major(8), 1) == 4  # G# minor shape 1, same spot


@given(pitch_classes, shape_numbers)
def test_anchor_fret_is_the_fret_of_the_anchor_on_low_e(r, s):
    f = shapes.anchor_fret(relative_major(r), s)
    assert 1 <= f <= 12
    assert tuning.note_at(tuning.tuning("standard"), 0, f) == shapes.anchor_pitch(
        relative_major(r), s
    )


# --- Proposition "key change at a fixed spot": r = p - D_s, Delta = D_i - D_j -------------------


@given(pitch_classes, shape_numbers)
def test_key_for_anchor_inverts_anchor_pitch(r, s):
    n = relative_major(r)
    assert shapes.key_for_anchor(shapes.anchor_pitch(n, s), s) == n


def test_keys_at_the_a_anchor():
    # Chain figure: shape 1 A, 2 F#, 3 E, 4 D, 5 B.
    assert [relative_minor(shapes.key_for_anchor(9, s)) for s in range(1, 6)] == [9, 6, 4, 2, 11]


@given(pitch_classes, shape_numbers, shape_numbers)
def test_key_change_is_the_difference_of_keys_at_the_same_anchor(p, i, j):
    expected = (shapes.key_for_anchor(p, j) - shapes.key_for_anchor(p, i)) % 12
    assert shapes.key_change(i, j) == expected
    assert shapes.key_change(i, j) == (D[i - 1] - D[j - 1]) % 12


def test_key_change_depends_on_both_shapes_not_just_the_distance():
    assert shapes.key_change(1, 3) == 7  # up a fifth
    assert shapes.key_change(2, 4) == 8  # up a minor sixth


# --- The table, k = c_i - c_j --------------------------------------------------------------------


def test_the_book_table():
    assert shapes.key_change_table() == BOOK_TABLE


@pytest.mark.parametrize(("i", "j"), list(itertools.product(range(1, 6), repeat=2)))
def test_key_change_fifths_entry(i, j):
    assert shapes.key_change_fifths(i, j) == BOOK_TABLE[i - 1][j - 1]


def test_table_check_values_from_the_caption():
    assert shapes.key_change_fifths(1, 3) == +1  # A minor -> E minor
    assert shapes.key_change_fifths(2, 4) == -4  # a major third down


@given(shape_numbers, shape_numbers)
def test_fifths_are_the_semitone_change_seen_in_fifths(i, j):
    assert shapes.key_change_fifths(i, j) == fifths.fifths_moved(shapes.key_change(i, j))


@given(shape_numbers, shape_numbers, shape_numbers)
def test_table_is_antisymmetric_and_additive(i, j, m):
    assert shapes.key_change_fifths(i, j) == -shapes.key_change_fifths(j, i)
    assert shapes.key_change_fifths(i, j) + shapes.key_change_fifths(j, m) == (
        shapes.key_change_fifths(i, m)
    )


def test_c_values_are_phi_of_the_degrees():
    # c = (0, -3, -1, 1, -2): k from shape 1 to shape j is -c_j.
    assert [shapes.key_change_fifths(1, j) for j in range(1, 6)] == [0, 3, 1, -1, 2]


@pytest.mark.parametrize(("ij", "label"), sorted(BOOK_LABELS.items()))
def test_interval_labels_beside_the_table(ij, label):
    i, j = ij
    k = shapes.key_change_fifths(i, j)
    assert shapes.change_label(k) == label


def test_other_labels_from_the_cost_table():
    assert shapes.change_label(0) == "unison"
    assert shapes.change_label(5) == "m2 down"
    assert shapes.change_label(-5) == "m2 up"
    assert shapes.change_label(4) == "M3 up"
    assert shapes.change_label(-4) == "M3 down"


def test_exercise_3_exactly_three_notes_change_for_four_moves():
    moves = {
        (i, j)
        for i, j in itertools.product(range(1, 6), repeat=2)
        if abs(shapes.key_change_fifths(i, j)) == 3
    }
    assert moves == {(1, 2), (2, 1), (4, 5), (5, 4)}


# --- Proposition "five shapes at one spot": 4 -> 1 -> 3 -> 5 -> 2 --------------------------------


def _minor_keys_at_spot(anchor):
    return [(s, relative_minor(n)) for s, n in shapes.shapes_at_spot(anchor)]


def test_shapes_at_the_a_anchor():
    assert _minor_keys_at_spot(9) == [(4, 2), (1, 9), (3, 4), (5, 11), (2, 6)]  # D A E B F#


def test_shapes_at_the_g_anchor_exercise_2():
    # Keys C (shape 4), G (1), D (3), A (5), E (2): "shapes 4, 1, 3, 5, 2 again".
    assert _minor_keys_at_spot(7) == [(4, 0), (1, 7), (3, 2), (5, 9), (2, 4)]


@given(pitch_classes)
def test_shape_order_is_4_1_3_5_2_at_every_spot(p):
    assert [s for s, _ in shapes.shapes_at_spot(p)] == [4, 1, 3, 5, 2]


@given(pitch_classes)
def test_keys_at_a_spot_are_consecutive_fifths_and_contain_the_anchor(p):
    pairs = _minor_keys_at_spot(p)
    keys = [k for _, k in pairs]
    assert [(b - a) % 12 for a, b in itertools.pairwise(keys)] == [7, 7, 7, 7]
    assert all(p in pitch.minor_pentatonic(k) for k in keys)
    # Exactly the keys whose pentatonic contains the anchor, no others.
    assert set(keys) == {r for r in range(12) if p in pitch.minor_pentatonic(r)}
    for shape, key in pairs:
        assert shapes.anchor_pitch(relative_major(key), shape) == p


@given(pitch_classes, st.integers(0, 4), st.integers(0, 4))
def test_moving_n_places_along_the_list_changes_the_key_n_fifths(p, a, b):
    pairs = shapes.shapes_at_spot(p)
    (_, key_a), (_, key_b) = pairs[a], pairs[b]
    n = b - a
    assert fifths.fifths_moved((key_b - key_a) % 12) == n
    assert shapes.key_change_fifths(pairs[a][0], pairs[b][0]) == n


def test_the_seam_is_the_2_to_4_jump():
    # Up two shapes is up a fifth for 1->3, 3->5, 5->2 and 4->1; the fifth pair 2->4 is k = -4.
    for i, j in [(1, 3), (3, 5), (5, 2), (4, 1)]:
        assert shapes.key_change_fifths(i, j) == +1
    assert shapes.key_change_fifths(2, 4) == -4


# --- Positions: two notes per string, the box ---------------------------------------------------

A_MINOR_SHAPE_1_STANDARD = [
    (0, 5), (0, 8), (1, 5), (1, 7), (2, 5), (2, 7),
    (3, 5), (3, 7), (4, 5), (4, 8), (5, 5), (5, 8),
]  # fmt: skip
A_MINOR_SHAPE_1_ALL_FOURTHS = [
    (0, 5), (0, 8), (1, 5), (1, 7), (2, 5), (2, 7),
    (3, 5), (3, 7), (4, 4), (4, 7), (5, 4), (5, 7),
]  # fmt: skip


def test_a_minor_shape_1_standard():
    got = shapes.shape_positions(relative_major(9), 1, tuning.tuning("standard"))
    assert got == A_MINOR_SHAPE_1_STANDARD


def test_a_minor_shape_1_all_fourths():
    got = shapes.shape_positions(relative_major(9), 1, tuning.tuning("all-fourths"))
    assert got == A_MINOR_SHAPE_1_ALL_FOURTHS


@pytest.mark.parametrize(
    ("shape", "lo", "hi"),
    [(5, 2, 5), (1, 4, 8), (2, 7, 10), (3, 9, 12), (4, 11, 15)],
)
def test_a_minor_shapes_in_all_fourths_have_the_figure_fret_ranges(shape, lo, hi):
    pos = shapes.shape_positions(relative_major(9), shape, tuning.tuning("all-fourths"))
    frets = [f for _, f in pos]
    assert (min(frets), max(frets)) == (lo, hi)


def test_issue_observation_shape_3_of_a_minor_starts_d10_then_e12():
    pos = shapes.shape_positions(relative_major(9), 3, tuning.tuning("standard"))
    assert pos[:2] == [(0, 10), (0, 12)]


@given(pitch_classes, shape_numbers, tuning_names)
def test_shape_is_a_two_notes_per_string_box_of_the_scale(r, s, name):
    tun = tuning.tuning(name)
    pos = shapes.shape_positions(relative_major(r), s, tun)
    assert len(pos) == 12
    assert [string for string, _ in pos] == [0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5]
    assert all(f >= 0 for _, f in pos)
    notes = [tuning.note_at(tun, string, fret) for string, fret in pos]
    assert set(notes) == pitch.minor_pentatonic(r)  # all five notes, nothing else
    assert pos[0] == (0, shapes.anchor_fret(relative_major(r), s))
    assert notes[0] == shapes.anchor_pitch(relative_major(r), s)


@given(pitch_classes, shape_numbers, tuning_names)
def test_shape_notes_rise_through_the_scale_in_order(r, s, name):
    tun = tuning.tuning(name)
    offsets = tuning.open_offsets(tun)
    heights = [
        offsets[string] + fret for string, fret in shapes.shape_positions(relative_major(r), s, tun)
    ]
    gaps = [b - a for a, b in itertools.pairwise(heights)]
    # Gaps cycle through the pentatonic's 3, 2, 2, 3, 2, starting from degree s.
    cycle = [3, 2, 2, 3, 2]
    assert gaps == [cycle[(s - 1 + n) % 5] for n in range(11)]


@given(pitch_classes, shape_numbers)
def test_a_box_spans_at_most_five_frets(r, s):
    for name in ("standard", "all-fourths"):
        frets = [f for _, f in shapes.shape_positions(relative_major(r), s, tuning.tuning(name))]
        assert max(frets) - min(frets) <= 4


@given(pitch_classes, shape_numbers)
def test_main_text_holds_in_both_tunings_only_top_two_strings_differ(r, s):
    # Appendix A: the anchor is on the low E, so shapes agree on the lower four strings and sit
    # one fret lower on the top two in all-fourths.
    std = shapes.shape_positions(relative_major(r), s, tuning.tuning("standard"))
    af = shapes.shape_positions(relative_major(r), s, tuning.tuning("all-fourths"))
    assert std[:8] == af[:8]
    assert [(string, fret - 1) for string, fret in std[8:]] == af[8:]


def test_a_minor_shape_1_to_e_minor_shape_3_moves_three_dots_one_fret_each():
    std = tuning.tuning("standard")
    a1 = shapes.shape_positions(relative_major(9), 1, std)
    e3 = shapes.shape_positions(relative_major(4), 3, std)
    assert shapes.anchor_fret(relative_major(4), 3) == shapes.anchor_fret(relative_major(9), 1) == 5
    assert set(a1) - set(e3) == {(0, 8), (3, 5), (5, 8)}  # the three Cs
    assert set(e3) - set(a1) == {(0, 7), (3, 4), (5, 7)}  # now Bs, one fret lower


def test_a_minor_shape_1_to_d_minor_shape_4_raises_two_es_to_f():
    std = tuning.tuning("standard")
    a1 = shapes.shape_positions(relative_major(9), 1, std)
    d4 = shapes.shape_positions(relative_major(2), 4, std)
    assert set(a1) - set(d4) == {(1, 7), (4, 5)}  # A string 7, B string 5
    assert set(d4) - set(a1) == {(1, 8), (4, 6)}


@given(pitch_classes, shape_numbers, shape_numbers)
def test_moving_between_shapes_at_a_spot_shares_five_minus_abs_k_notes(p, i, j):
    # Same anchor, different shapes: the key change in fifths says how many notes survive.
    ni, nj = shapes.key_for_anchor(p, i), shapes.key_for_anchor(p, j)
    ki, kj = relative_minor(ni), relative_minor(nj)
    k = shapes.key_change_fifths(i, j)
    assert (kj - ki) % 12 == fifths.semitones_for_fifths(k)
    shared = pitch.minor_pentatonic(ki) & pitch.minor_pentatonic(kj)
    assert len(shared) == 5 - abs(k)


# Chapter "Moving the anchor" (stub): the anchor, the box's lowest note on the low E string,
# moves while the shape changes.
def _key_at_fret(fret, shape):
    anchor = tuning.note_at(tuning.tuning("standard"), 0, fret)
    return relative_minor(shapes.key_for_anchor(anchor, shape))


def test_a_minor_shape_1_at_fret_5_is_the_start_of_the_anchor_examples():
    assert _key_at_fret(5, 1) == 9  # A minor
    assert shapes.anchor_fret(relative_major(9), 1) == 5


def test_anchor_up_two_frets_shape_1_to_4_is_up_a_fifth():
    # A minor shape 1, anchor fret 5 -> shape 4, anchor fret 7: E minor, k = +1.
    new = _key_at_fret(7, 4)
    assert new == 4  # E minor
    assert shapes.anchor_fret(relative_major(new), 4) == 7
    k = fifths.fifths_moved(new - _key_at_fret(5, 1))
    assert k == +1
    assert shapes.change_label(k) == "P5 up"


def test_anchor_down_two_frets_shape_1_to_2_is_up_a_fifth():
    # A minor shape 1, anchor fret 5 -> shape 2, anchor fret 3: E minor, k = +1.
    new = _key_at_fret(3, 2)
    assert new == 4  # E minor
    assert shapes.anchor_fret(relative_major(new), 2) == 3
    assert fifths.fifths_moved(new - _key_at_fret(5, 1)) == +1
