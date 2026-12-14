"""Tests for part 2, chapter 4: major-scale shapes at one spot, and the seven-note seam.

Rule: the stub paragraph of ``chapters/major-shapes.qmd``, which asks the questions of
``@sec-five-shapes``, ``@sec-moving-anchor`` and ``@sec-seam`` again for the major scale: which
keys can be played at a fixed spot, how far apart they are in fifths, what each move costs, and
where walking round the circle of fifths moves the hand.

Definition choice: THREE NOTES PER STRING, seven shapes (not CAGED)
-------------------------------------------------------------------
The pentatonic shape (``@def-shapes``) is "the n-notes-per-string box whose lowest note, on the
low E string, is the anchor": twelve consecutive scale notes going up from the anchor, two per
string. The three-notes-per-string shape is the same definition with 3 for 2: eighteen
consecutive notes of M_n going up from the anchor, three per string. It generalises the
pentatonic box exactly, so that (a) one anchor determines one box, (b) there is one shape per
scale note (seven, as there were five), and (c) "the same spot" still means "the same anchor"
and so ``@prp-delta`` carries over word for word. CAGED does not: it has five overlapping
shapes for seven notes, tied to chord forms rather than to one anchor note, so the anchor
(and with it the whole key-change arithmetic) does not determine the shape.

D2 (major-scale shapes). Write (A_1, ..., A_7) = (0, 2, 4, 5, 7, 9, 11), the steps of the
major scale. Shape d (1..7) of M_n is the box whose lowest note, on the low E string, is the
anchor ``n + A_d``, the scale degree d from the major root. The box is the 18 consecutive
notes of M_n going up from the anchor, notes 3i..3i+2 on string i. Shape numbers belong to the
set, not the mode: shape 1 of M_0 is the C box (frets 8 to 12 in standard tuning) whether it is
heard as C major, A minor or any other mode, and shape 6 of M_0 is the A box.

P7 (seven shapes at one spot). At a fixed anchor p, shape d belongs to M_n with n = p - A_d,
so exactly the seven keys that contain p can be played, one per shape. With
c_d = phi(A_d) taken in -1..5, (c_1, ..., c_7) = (0, 2, 4, -1, 1, 3, 5), the anchor of shape d
sits c_d places into the window phi(M_n) = {7n - 1, ..., 7n + 5}. Sorting by rising key gives
the shapes in order 7, 3, 6, 2, 5, 1, 4 (pentatonic: 4, 1, 3, 5, 2), each key a fifth above
the one before. Moving j places along this list is a key change of j fifths. For |j| <= 5 that
changes |j| notes, each by one semitone UP for j > 0 (P2). The two ends of the list (shapes 7
and 4, six fifths apart) are a tritone apart: they share 2 notes, 5 notes change and the
minimum total motion is 6. A move from shape i to shape j is c_i - c_j fifths.

P8 (width of a box). The lowest fret of every box is its anchor fret f (on the low E string).
In standard tuning every box fits in frets f..f+5 except shape 4 (f..f+6); in all-fourths
tuning f..f+4 except shape 4 (f..f+5). The wide shape is the one that crosses the F-to-B
tritone, the pair that is a tritone apart.

P9 (the seam, with seven notes). Walk up a fifth and up three shapes (s -> s + 3 mod 7:
1 4 7 3 6 2 5 1) each time. The hand stays put except at the step 4 -> 7, where the anchor
rises one fret (the line of seven is not a loop: 4 -> 7 is -6 fifths, not +1). After a full lap
of seven the key has risen 49 = +1 semitone, the shape number is back where it began and the
hand has moved UP one fret (pentatonic: five fifths, down one fret).

API the implementer should provide (``n`` is a major root, 0..11; shapes are 1..7):

``fretboard.shapes``
- ``M_SHAPES = (1, 2, 3, 4, 5, 6, 7)`` and ``M_FIFTHS_ORDER = (7, 3, 6, 2, 5, 1, 4)``.
- ``M_ANCHOR_OFFSETS = (0, 2, 4, 5, 7, 9, 11)`` and ``m_anchor_offset(shape) -> int``.
- ``m_c(shape) -> int``: ``phi(A_shape)`` taken in -1..5, i.e. (0, 2, 4, -1, 1, 3, 5).
- ``m_anchor_pitch(n, shape) -> int``: ``(n + A_shape) % 12``.
- ``m_anchor_fret(n, shape) -> int``: fret of that anchor on the low E string, in 1..12.
- ``m_key_for_anchor(anchor, shape) -> int``: ``(anchor - A_shape) % 12``.
- ``m_shapes_at_spot(anchor) -> list[(shape, n)]``: shapes in ``M_FIFTHS_ORDER`` with keys.
- ``m_shape_positions(n, shape, tun) -> list[(string, fret)]``: the 18 positions low to high,
  frets unreduced integers (the top frets of C major shape 1 are 13).
- ``m_key_change_fifths(i, j) -> int``: ``m_c(i) - m_c(j)``, in -6..6.

``fretboard.walk``
- ``m_walk(n, shape, steps) -> list[Stop]``: as ``p_walk`` but the shape step is
  ``(s + 2) % 7 + 1`` (up three, wrapping 7 to 1); the first fret is ``m_anchor_fret(n, shape)``;
  each next fret is the previous plus the change in anchor pitch taken in -6..5 (0 or +1),
  not wrapped into 1..12. ``Stop.key`` is a major root.

Every test of the API above is ``xfail(strict=True)`` until implemented. The brute-force tests
build the boxes from the fretboard in this module (``fretboard_box``) and never call the
implementation to build their expectation.
"""

import itertools

import pytest
from hypothesis import assume, given
from hypothesis import strategies as st

from fretboard import cost, fifths, pitch, shapes, tuning, walk

awaiting = pytest.mark.xfail(strict=True, reason="awaiting implementation")

pitch_classes = st.integers(0, 11)
shape_numbers = st.integers(1, 7)
tuning_names = st.sampled_from(["standard", "all-fourths"])
all_tunings = ["standard", "all-fourths"]

A = (0, 2, 4, 5, 7, 9, 11)  # anchor offsets from the major root, shapes 1..7
C = (0, 2, 4, -1, 1, 3, 5)  # phi(A_d) in -1..5
ORDER = (7, 3, 6, 2, 5, 1, 4)  # shapes at one spot, in order of rising key

C_MAJOR_SHAPE_1_STANDARD = [
    (0, 8), (0, 10), (0, 12), (1, 8), (1, 10), (1, 12), (2, 9), (2, 10), (2, 12),
    (3, 9), (3, 10), (3, 12), (4, 10), (4, 12), (4, 13), (5, 10), (5, 12), (5, 13),
]  # fmt: skip
C_MAJOR_SHAPE_1_ALL_FOURTHS = [
    (0, 8), (0, 10), (0, 12), (1, 8), (1, 10), (1, 12), (2, 9), (2, 10), (2, 12),
    (3, 9), (3, 10), (3, 12), (4, 9), (4, 11), (4, 12), (5, 9), (5, 11), (5, 12),
]  # fmt: skip
C_MAJOR_SHAPE_4_STANDARD = [
    (0, 1), (0, 3), (0, 5), (1, 2), (1, 3), (1, 5), (2, 2), (2, 3), (2, 5),
    (3, 2), (3, 4), (3, 5), (4, 3), (4, 5), (4, 6), (5, 3), (5, 5), (5, 7),
]  # fmt: skip


def fretboard_box(n, shape, tun):
    """Brute force from the fretboard: the 18 scale notes going up from the anchor, 3 a string.

    Scan every (string, fret) up to fret 24, keep the notes of M_n, order them by absolute height
    (open-string offset plus fret) and take the first 18 that are at or above the anchor, which
    is the lowest fret in 1..12 on the low E string sounding ``n + A_shape``.
    """
    offsets = tuning.open_offsets(tun)
    scale = pitch.major_scale(n)
    heights = sorted(
        {offsets[s] + f for s in range(6) for f in range(25) if tuning.note_at(tun, s, f) in scale}
    )
    anchor = (n + A[shape - 1]) % 12
    fret = next(f for f in range(1, 13) if tuning.note_at(tun, 0, f) == anchor)
    run = [h for h in heights if h >= fret][:18]
    return [(i // 3, h - offsets[i // 3]) for i, h in enumerate(run)]


def fretboard_keys_at_spot(fret, tun):
    """Brute force: the (shape, n) pairs whose box has its anchor at ``fret`` on the low E.

    Try all twelve keys; the key can be played at the spot iff the note at (low E, fret) is in
    it, and the shape is the scale degree of that note. Order by rising key: phi(n) - phi(p) runs
    over -5..1 for the seven keys, since phi(n) = phi(p) - c.
    """
    p = tuning.note_at(tun, 0, fret)
    keys = [n for n in range(12) if p in pitch.major_scale(n)]
    pairs = [(A.index((p - n) % 12) + 1, n) for n in keys]
    return sorted(pairs, key=lambda sn: (7 * (sn[1] - p) + 5) % 12)


# --- D2: definition -------------------------------------------------------------------------


@awaiting
def test_shape_constants():
    assert shapes.M_SHAPES == (1, 2, 3, 4, 5, 6, 7)
    assert shapes.M_FIFTHS_ORDER == ORDER
    assert shapes.M_ANCHOR_OFFSETS == A
    assert [shapes.m_anchor_offset(s) for s in range(1, 8)] == list(A)


@awaiting
@given(pitch_classes, shape_numbers)
def test_m_anchor_pitch_is_the_scale_degree_under_the_anchor(n, s):
    assert shapes.m_anchor_pitch(n, s) == (n + A[s - 1]) % 12
    assert shapes.m_anchor_pitch(n, s) in pitch.major_scale(n)
    assert (
        shapes.m_anchor_pitch(n, s)
        == sorted(pitch.major_scale(n), key=lambda x: (x - n) % 12)[s - 1]
    )


@awaiting
def test_shape_1_of_m_0_is_the_c_box_at_fret_8_and_shape_6_the_a_box():
    assert [shapes.m_anchor_fret(0, s) for s in range(1, 8)] == [8, 10, 12, 1, 3, 5, 7]
    assert shapes.m_anchor_pitch(0, 6) == 9  # A: the same box as shape 1 of the A minor pentatonic


@awaiting
@given(pitch_classes, shape_numbers)
def test_m_anchor_fret_is_the_fret_of_the_anchor_on_low_e(n, s):
    f = shapes.m_anchor_fret(n, s)
    assert 1 <= f <= 12
    assert tuning.note_at(tuning.tuning("standard"), 0, f) == shapes.m_anchor_pitch(n, s)


@awaiting
@given(pitch_classes, shape_numbers)
def test_m_key_for_anchor_inverts_m_anchor_pitch(n, s):
    assert shapes.m_key_for_anchor(shapes.m_anchor_pitch(n, s), s) == n


@awaiting
def test_shape_1_of_m_0_in_both_tunings_is_the_book_box():
    assert shapes.m_shape_positions(0, 1, tuning.tuning("standard")) == C_MAJOR_SHAPE_1_STANDARD
    assert (
        shapes.m_shape_positions(0, 1, tuning.tuning("all-fourths")) == C_MAJOR_SHAPE_1_ALL_FOURTHS
    )
    assert shapes.m_shape_positions(0, 4, tuning.tuning("standard")) == C_MAJOR_SHAPE_4_STANDARD


@awaiting
@given(pitch_classes, shape_numbers, tuning_names)
def test_m_shape_is_three_notes_a_string_all_of_the_scale_going_up(n, s, name):
    tun = tuning.tuning(name)
    pos = shapes.m_shape_positions(n, s, tun)
    assert len(pos) == 18
    assert [string for string, _ in pos] == [i // 3 for i in range(18)]
    assert {tuning.note_at(tun, string, fret) for string, fret in pos} == pitch.major_scale(n)
    offsets = tuning.open_offsets(tun)
    heights = [offsets[string] + fret for string, fret in pos]
    assert heights == sorted(set(heights))  # strictly rising: consecutive scale notes
    assert pos[0] == (0, shapes.m_anchor_fret(n, s))
    assert all(fret >= 1 for _, fret in pos)


@awaiting
@given(pitch_classes, shape_numbers, tuning_names)
def test_m_shape_notes_are_consecutive_notes_of_the_scale(n, s, name):
    tun = tuning.tuning(name)
    pos = shapes.m_shape_positions(n, s, tun)
    notes = [tuning.note_at(tun, string, fret) for string, fret in pos]
    expected = [(n + A[(s - 1 + i) % 7] + 12 * ((s - 1 + i) // 7)) % 12 for i in range(18)]
    assert notes == expected


@awaiting
@pytest.mark.parametrize("name", all_tunings)
def test_m_shape_positions_equal_the_brute_force_fretboard_box_for_every_key_and_shape(name):
    tun = tuning.tuning(name)
    for n, s in itertools.product(range(12), range(1, 8)):
        assert shapes.m_shape_positions(n, s, tun) == fretboard_box(n, s, tun), (n, s)


@pytest.mark.parametrize("name", all_tunings)
def test_the_brute_force_box_reproduces_the_book_box(name):
    # Guards the oracle itself: C major shape 1, as a guitarist reads it off the neck.
    expected = {"standard": C_MAJOR_SHAPE_1_STANDARD, "all-fourths": C_MAJOR_SHAPE_1_ALL_FOURTHS}
    assert fretboard_box(0, 1, tuning.tuning(name)) == expected[name]


# --- P8: width of a box ----------------------------------------------------------------------


@awaiting
@pytest.mark.parametrize(("name", "normal", "wide"), [("standard", 5, 6), ("all-fourths", 4, 5)])
def test_a_box_is_five_frets_wide_or_six_for_shape_4(name, normal, wide):
    tun = tuning.tuning(name)
    for n, s in itertools.product(range(12), range(1, 8)):
        frets = [f for _, f in shapes.m_shape_positions(n, s, tun)]
        assert min(frets) == shapes.m_anchor_fret(n, s)
        assert max(frets) - min(frets) == (wide if s == 4 else normal), (n, s)


@pytest.mark.parametrize(("name", "normal", "wide"), [("standard", 5, 6), ("all-fourths", 4, 5)])
def test_brute_force_boxes_have_the_same_widths(name, normal, wide):
    tun = tuning.tuning(name)
    for n, s in itertools.product(range(12), range(1, 8)):
        frets = [f for _, f in fretboard_box(n, s, tun)]
        assert max(frets) - min(frets) == (wide if s == 4 else normal), (n, s)


# --- P7: seven shapes at one spot -------------------------------------------------------------


@awaiting
def test_c_values_are_the_anchor_places_in_the_window():
    assert [shapes.m_c(s) for s in range(1, 8)] == list(C)
    assert [shapes.m_c(s) for s in range(1, 8)] == [
        (7 * a + 1) % 12 - 1 for a in A
    ]  # phi in -1..10


@awaiting
@given(pitch_classes, shape_numbers)
def test_m_c_is_the_place_of_the_anchor_in_the_window_of_m_n(n, s):
    assert fifths.phi(shapes.m_anchor_pitch(n, s)) == (7 * n + shapes.m_c(s)) % 12
    assert -1 <= shapes.m_c(s) <= 5


@awaiting
def test_the_seven_keys_at_the_c_and_a_spots():
    assert shapes.m_shapes_at_spot(0) == [(7, 1), (3, 8), (6, 3), (2, 10), (5, 5), (1, 0), (4, 7)]
    # C D♭ A♭ E♭ B♭ F G: Db, Ab, Eb, Bb, F, C, G major, each a fifth above the one before.
    assert shapes.m_shapes_at_spot(9) == [(7, 10), (3, 5), (6, 0), (2, 7), (5, 2), (1, 9), (4, 4)]


@awaiting
@given(pitch_classes)
def test_shape_order_is_7_3_6_2_5_1_4_at_every_spot(p):
    assert [s for s, _ in shapes.m_shapes_at_spot(p)] == list(ORDER)


@awaiting
@given(pitch_classes)
def test_keys_at_a_spot_are_seven_consecutive_fifths_that_contain_the_anchor(p):
    pairs = shapes.m_shapes_at_spot(p)
    keys = [n for _, n in pairs]
    assert [(b - a) % 12 for a, b in itertools.pairwise(keys)] == [7] * 6
    assert set(keys) == {n for n in range(12) if p in pitch.major_scale(n)}
    assert len(set(keys)) == 7
    for shape, n in pairs:
        assert shapes.m_anchor_pitch(n, shape) == p


@awaiting
def test_sorting_shapes_by_minus_m_c_gives_7_3_6_2_5_1_4():
    assert sorted(range(1, 8), key=lambda s: -shapes.m_c(s)) == list(ORDER)


@awaiting
@pytest.mark.parametrize("name", all_tunings)
def test_brute_force_scan_of_the_fretboard_finds_the_same_seven_keys_at_every_spot(name):
    tun = tuning.tuning(name)
    for fret in range(1, 13):
        scanned = fretboard_keys_at_spot(fret, tun)
        assert [s for s, _ in scanned] == list(ORDER), fret
        assert len(scanned) == 7
        assert scanned == shapes.m_shapes_at_spot(tuning.note_at(tun, 0, fret)), fret


@pytest.mark.parametrize("name", all_tunings)
def test_brute_force_scan_orders_the_seven_keys_as_consecutive_fifths(name):
    tun = tuning.tuning(name)
    for fret in range(1, 13):
        scanned = fretboard_keys_at_spot(fret, tun)
        assert [s for s, _ in scanned] == list(ORDER), fret
        keys = [n for _, n in scanned]
        assert [(b - a) % 12 for a, b in itertools.pairwise(keys)] == [7] * 6, fret


@awaiting
@pytest.mark.parametrize("name", all_tunings)
def test_the_seven_boxes_at_one_spot_start_at_the_same_fret_on_the_low_e(name):
    tun = tuning.tuning(name)
    for fret in range(1, 13):
        p = tuning.note_at(tun, 0, fret)
        for shape, n in shapes.m_shapes_at_spot(p):
            box = fretboard_box(n, shape, tun)
            assert box[0] == (0, fret)
            assert shapes.m_shape_positions(n, shape, tun) == box


# --- P7: the key change between shapes, and what it costs ------------------------------------


@awaiting
@given(shape_numbers, shape_numbers)
def test_key_change_in_fifths_is_m_c_i_minus_m_c_j(i, j):
    assert shapes.m_key_change_fifths(i, j) == shapes.m_c(i) - shapes.m_c(j)
    assert -6 <= shapes.m_key_change_fifths(i, j) <= 6


@awaiting
@given(pitch_classes, shape_numbers, shape_numbers)
def test_moving_between_shapes_at_a_spot_changes_the_key_by_that_many_fifths(p, i, j):
    ni, nj = shapes.m_key_for_anchor(p, i), shapes.m_key_for_anchor(p, j)
    k = shapes.m_key_change_fifths(i, j)
    assert (nj - ni) % 12 == fifths.semitones_for_fifths(k)


@awaiting
@given(st.integers(0, 6), st.integers(0, 6))
def test_moving_j_places_along_the_list_is_j_fifths(a, b):
    assert shapes.m_key_change_fifths(ORDER[a], ORDER[b]) == b - a


@awaiting
@given(pitch_classes, shape_numbers, shape_numbers)
def test_shapes_at_a_spot_share_seven_minus_abs_k_notes_except_the_tritone_pair(p, i, j):
    ni, nj = shapes.m_key_for_anchor(p, i), shapes.m_key_for_anchor(p, j)
    k = shapes.m_key_change_fifths(i, j)
    shared = cost.shared_notes(pitch.major_scale(ni), pitch.major_scale(nj))
    assert shared == (2 if abs(k) == 6 else 7 - abs(k))


@awaiting
@given(pitch_classes, shape_numbers, shape_numbers)
def test_shapes_at_a_spot_change_abs_k_notes_each_one_semitone_up_for_k_positive(p, i, j):
    k = shapes.m_key_change_fifths(i, j)
    assume(abs(k) != 6)  # the tritone pair is the subject of the next test
    ni = shapes.m_key_for_anchor(p, i)
    changes = cost.note_changes_m(ni, k)
    assert len(changes) == abs(k)
    step = 1 if k > 0 else -1
    assert all(new == (old + step) % 12 for old, new in changes)


@awaiting
@given(pitch_classes)
def test_the_two_ends_of_the_list_are_a_tritone_apart(p):
    (_, first), *_, (_, last) = shapes.m_shapes_at_spot(p)
    assert shapes.m_key_change_fifths(7, 4) == 6
    assert shapes.m_key_change_fifths(4, 7) == -6
    assert (last - first) % 12 == 6
    a, b = pitch.major_scale(first), pitch.major_scale(last)
    assert len(a - b) == 5
    assert cost.min_motion(a, b) == 6


@awaiting
def test_a_move_of_a_few_frets_between_the_c_and_g_spots():
    # Two spots a whole step apart (anchors C and D, frets 8 and 10): a key can be played at both
    # iff it contains both notes, and a whole step lies in exactly five major scales.
    at_c = {n for _, n in shapes.m_shapes_at_spot(0)}
    at_d = {n for _, n in shapes.m_shapes_at_spot(2)}
    assert at_c & at_d == {n for n in range(12) if {0, 2} <= pitch.major_scale(n)}
    assert len(at_c & at_d) == 5  # two notes a tone apart lie together in five major scales


# --- P9: the seam, with seven notes -----------------------------------------------------------


def next_shape(s):
    """Up three shapes, wrapping 7 to 1: 1 -> 4 -> 7 -> 3 -> 6 -> 2 -> 5 -> 1."""
    return (s + 2) % 7 + 1


@awaiting
def test_m_walk_from_c_major_shape_1_matches_the_seven_note_table():
    # C G D A E B F# C# major (keys M_0 M_7 M_2 M_9 M_4 M_11 M_6 M_1); shape 1 4 7 3 6 2 5 1;
    # anchor fret 8 8 9 9 9 9 9 9: the hand rises one fret at the 4 -> 7 step.
    assert [tuple(s) for s in walk.m_walk(0, 1, 7)] == [
        (0, 1, 8),
        (7, 4, 8),
        (2, 7, 9),
        (9, 3, 9),
        (4, 6, 9),
        (11, 2, 9),
        (6, 5, 9),
        (1, 1, 9),
    ]


@awaiting
def test_m_walk_stops_are_stop_tuples_and_zero_steps_is_the_start():
    stops = walk.m_walk(5, 3, 0)
    assert len(stops) == 1
    assert isinstance(stops[0], walk.Stop)
    assert tuple(stops[0]) == (5, 3, shapes.m_anchor_fret(5, 3))


@awaiting
@given(pitch_classes, shape_numbers, st.integers(0, 14))
def test_each_step_is_one_fifth_up_and_three_shapes_up(n, s, steps):
    stops = walk.m_walk(n, s, steps)
    assert len(stops) == steps + 1
    assert (stops[0].key, stops[0].shape) == (n, s)
    for a, b in itertools.pairwise(stops):
        assert b.key == (a.key + 7) % 12
        assert b.shape == next_shape(a.shape)


@awaiting
@given(pitch_classes, shape_numbers, st.integers(1, 14))
def test_the_hand_stays_put_except_at_the_4_to_7_step_where_it_rises_one_fret(n, s, steps):
    stops = walk.m_walk(n, s, steps)
    for a, b in itertools.pairwise(stops):
        assert b.anchor_fret - a.anchor_fret == (1 if (a.shape, b.shape) == (4, 7) else 0)


@awaiting
@given(pitch_classes, shape_numbers)
def test_every_stop_is_a_real_anchor_up_to_unwrapping_the_frets(n, s):
    for stop in walk.m_walk(n, s, 14):
        assert (stop.anchor_fret - shapes.m_anchor_fret(stop.key, stop.shape)) % 12 == 0


@awaiting
@given(pitch_classes, shape_numbers)
def test_after_a_lap_of_seven_the_key_is_one_semitone_up_and_the_hand_one_fret_up(n, s):
    first, *_, last = walk.m_walk(n, s, 7)
    assert last.shape == first.shape
    assert last.key == (first.key + 1) % 12  # 7 x 7 = 49 = +1
    assert last.anchor_fret == first.anchor_fret + 1


@awaiting
@given(pitch_classes, shape_numbers)
def test_a_lap_of_seven_crosses_the_seam_exactly_once(n, s):
    stops = walk.m_walk(n, s, 7)
    jumps = [
        (a.shape, b.shape) for a, b in itertools.pairwise(stops) if b.anchor_fret > a.anchor_fret
    ]
    assert jumps == [(4, 7)]


@awaiting
def test_walking_up_three_shapes_is_up_one_fifth_at_a_spot_except_across_the_seam():
    # 1 -> 4 -> 7 -> 3 -> 6 -> 2 -> 5 -> 1 are all +1 fifth except 4 -> 7, which is -6.
    steps = [(s, next_shape(s)) for s in range(1, 8)]
    assert {(i, j): shapes.m_key_change_fifths(i, j) for i, j in steps} == {
        (1, 4): 1,
        (4, 7): -6,
        (7, 3): 1,
        (3, 6): 1,
        (6, 2): 1,
        (2, 5): 1,
        (5, 1): 1,
    }
