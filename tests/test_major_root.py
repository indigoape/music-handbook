"""Tests for issue #5: pentatonics indexed by their major root, P_n.

Rule: issue indigoape/music-handbook#5, "Notation: index pentatonics by major root (P_n), state
the mode separately". Definition: P_n = n + {0, 2, 4, 7, 9}, the pentatonic set whose major root
is n. The minor pentatonic on m is the same set, P_{m+3}. Fifths window: phi(P_n) = {7n, 7n+1,
..., 7n+4} (mod 12). Shape numbering, the key-change cost k and the shared-note count 5 - |k|
are unchanged by the re-indexing.

Since fretboard 3.0.0 the major-root API is the only one: the ``shapes``, ``cost`` and ``walk``
functions take the major root n. ``pitch.minor_pentatonic(m)`` and ``pitch.relative_major(m)``
stay, because the book states the relation; the facts once checked through minor-root functions
are checked here through ``relative_major`` (minor key m is the set P_{m+3}).

API under test (``n`` is a major root, ``m`` a minor root, both 0..11):

``fretboard.pitch``
- ``pentatonic(n) -> frozenset[int]``: P_n = ``{(n + d) % 12 for d in (0, 2, 4, 7, 9)}``.
- ``relative_major(m) -> int``: ``(m + 3) % 12``, the major root of the minor pentatonic on m.
- ``relative_minor(n) -> int``: ``(n - 3) % 12``, the minor home note of P_n.
- ``minor_pentatonic(m)`` (existing, unchanged): equals ``pentatonic(relative_major(m))``.

``fretboard.shapes`` (the key is the major root n)
- ``anchor_pitch(n, shape) -> int``: ``(n + E_shape) % 12`` with E = (-3, 0, 2, 4, 7).
- ``anchor_fret(n, shape) -> int``: fret of that anchor on the low E string, in 1..12.
- ``key_for_anchor(anchor, shape) -> int``: ``(anchor - E_shape) % 12``.
- ``shapes_at_spot(anchor) -> list[(shape, n)]``: shapes 4, 1, 3, 5, 2 with major roots.
- ``shape_positions(n, shape, tun) -> list[(string, fret)]``: the 12-note box of shape s of P_n.
- ``c(shape) -> int``: c_shape = phi(E_shape) = (3, 0, 2, 4, 1), the anchor's place in the window.

``fretboard.walk``
- ``walk(n, shape, steps) -> list[Stop]``: the seam walk, with ``Stop.key`` a major root.

``fretboard.cost``
- ``note_changes(n, k) -> frozenset[(old, new)]``: the notes that change when P_n moves k fifths.
"""

import itertools

import pytest
from hypothesis import given
from hypothesis import strategies as st

from fretboard import cost, fifths, pitch, shapes, tables, tuning, walk

pitch_classes = st.integers(0, 11)
shape_numbers = st.integers(1, 5)
tuning_names = st.sampled_from(["standard", "all-fourths"])
fifths_moves = st.integers(-5, 5)

MAJOR_PENTATONIC_STEPS = (0, 2, 4, 7, 9)
E = (-3, 0, 2, 4, 7)  # anchor offset from the major root, shapes 1..5

A_MINOR_SHAPE_1_STANDARD = [
    (0, 5), (0, 8), (1, 5), (1, 7), (2, 5), (2, 7),
    (3, 5), (3, 7), (4, 5), (4, 8), (5, 5), (5, 8),
]  # fmt: skip
A_MINOR_SHAPE_1_ALL_FOURTHS = [
    (0, 5), (0, 8), (1, 5), (1, 7), (2, 5), (2, 7),
    (3, 5), (3, 7), (4, 4), (4, 7), (5, 4), (5, 7),
]  # fmt: skip


# --- Definition: P_n = n + {0, 2, 4, 7, 9} --------------------------------------------------------


@given(pitch_classes)
def test_p_n_is_n_plus_0_2_4_7_9(n):
    assert pitch.pentatonic(n) == frozenset((n + d) % 12 for d in MAJOR_PENTATONIC_STEPS)


def test_p_0_is_c_major_pentatonic():
    assert pitch.pentatonic(0) == frozenset({0, 2, 4, 7, 9})  # C D E G A


def test_twelve_roots_give_twelve_distinct_sets_one_name_per_scale():
    assert len({pitch.pentatonic(n) for n in range(12)}) == 12


@given(pitch_classes)
def test_p_n_has_five_notes_and_contains_its_major_root(n):
    assert len(pitch.pentatonic(n)) == 5
    assert n in pitch.pentatonic(n)


# --- Minor is the same set from another home note: minor on m = P_{m+3} -------------------------


@given(pitch_classes)
def test_minor_pentatonic_on_m_is_p_m_plus_3(m):
    assert pitch.minor_pentatonic(m) == pitch.pentatonic((m + 3) % 12)


@given(pitch_classes)
def test_relative_major_is_three_semitones_up(m):
    assert pitch.relative_major(m) == (m + 3) % 12
    assert pitch.minor_pentatonic(m) == pitch.pentatonic(pitch.relative_major(m))


@pytest.mark.parametrize(
    ("m", "n"),
    [(9, 0), (2, 5), (4, 7)],  # A minor = P_0, D minor = P_5, E minor = P_7
)
def test_book_examples_of_minor_as_p_n(m, n):
    assert pitch.relative_major(m) == n
    assert pitch.minor_pentatonic(m) == pitch.pentatonic(n)


# --- Fifths coordinates: phi(P_n) = {7n, ..., 7n + 4} --------------------------------------------


@given(pitch_classes)
def test_phi_of_p_n_is_the_window_starting_at_7n(n):
    expected = frozenset((7 * n + j) % 12 for j in range(5))
    assert fifths.phi_set(pitch.pentatonic(n)) == expected


def test_c_major_pentatonic_is_fifths_0_to_4_with_c_at_0_and_a_at_3():
    assert fifths.phi_set(pitch.pentatonic(0)) == frozenset({0, 1, 2, 3, 4})
    assert fifths.phi(0) == 0  # C
    assert fifths.phi(9) == 3  # A
    assert [fifths.phi(x) for x in (0, 7, 2, 9, 4)] == [0, 1, 2, 3, 4]  # C G D A E


@given(pitch_classes)
def test_major_root_is_where_the_fifths_run_starts(n):
    window = [(7 * n + j) % 12 for j in range(5)]
    assert fifths.phi(n) == window[0]
    assert {fifths.phi(x) for x in pitch.pentatonic(n)} == set(window)


# --- Shape numbering unchanged, keys indexed by major root --------------------------------------


def test_p_0_anchors_are_the_a_minor_anchors():
    assert [shapes.anchor_pitch(0, s) for s in range(1, 6)] == [9, 0, 2, 4, 7]  # A C D E G


@given(pitch_classes, shape_numbers)
def test_anchor_pitch_is_major_root_plus_offset(n, s):
    assert shapes.anchor_pitch(n, s) == (n + E[s - 1]) % 12
    assert shapes.anchor_pitch(n, s) in pitch.pentatonic(n)


@given(pitch_classes, shape_numbers)
def test_anchor_of_minor_key_m_is_m_plus_its_minor_pentatonic_degree(n, s):
    # The anchor of shape s of the minor key m is m + D_s, D = (0, 3, 5, 7, 10).
    m = pitch.relative_minor(n)
    assert (
        shapes.anchor_pitch(pitch.relative_major(m), s)
        == (m + pitch.minor_pentatonic_degrees()[s - 1]) % 12
    )


def test_shape_1_of_p_0_is_at_fret_5():
    assert shapes.anchor_fret(0, 1) == 5
    assert [shapes.anchor_fret(0, s) for s in range(1, 6)] == [5, 8, 10, 12, 3]


@given(pitch_classes, shape_numbers)
def test_anchor_fret_is_the_fret_of_the_anchor_on_low_e(n, s):
    f = shapes.anchor_fret(n, s)
    assert 1 <= f <= 12
    assert tuning.note_at(tuning.tuning("standard"), 0, f) == shapes.anchor_pitch(n, s)


@given(pitch_classes, shape_numbers)
def test_key_for_anchor_inverts_anchor_pitch(n, s):
    assert shapes.key_for_anchor(shapes.anchor_pitch(n, s), s) == n


def test_shape_1_of_p_0_is_the_box_at_frets_5_to_8():
    std = shapes.shape_positions(0, 1, tuning.tuning("standard"))
    assert std == A_MINOR_SHAPE_1_STANDARD
    assert (min(f for _, f in std), max(f for _, f in std)) == (5, 8)
    af = shapes.shape_positions(0, 1, tuning.tuning("all-fourths"))
    assert af == A_MINOR_SHAPE_1_ALL_FOURTHS


@given(pitch_classes, shape_numbers, tuning_names)
def test_shape_of_minor_key_m_is_a_box_of_the_minor_pentatonic_on_m(m, s, name):
    tun = tuning.tuning(name)
    pos = shapes.shape_positions(pitch.relative_major(m), s, tun)
    assert {tuning.note_at(tun, string, fret) for string, fret in pos} == pitch.minor_pentatonic(m)


@given(pitch_classes, shape_numbers, tuning_names)
def test_p_shape_is_a_box_of_the_scale_p_n(n, s, name):
    tun = tuning.tuning(name)
    pos = shapes.shape_positions(n, s, tun)
    assert len(pos) == 12
    notes = {tuning.note_at(tun, string, fret) for string, fret in pos}
    assert notes == pitch.pentatonic(n)


# --- Proposition "five shapes at one spot": 4, 1, 3, 5, 2 with major roots ----------------------


def test_the_five_keys_at_the_a_spot_are_p5_p0_p7_p2_p9():
    # Issue #5: "now P_5, P_0, P_7, P_2, P_9 for shapes 4, 1, 3, 5, 2".
    assert shapes.shapes_at_spot(9) == [(4, 5), (1, 0), (3, 7), (5, 2), (2, 9)]


def test_the_five_keys_at_the_g_spot_exercise_2():
    # Minor keys C, G, D, A, E are P_3, P_10, P_5, P_0, P_7.
    assert shapes.shapes_at_spot(7) == [(4, 3), (1, 10), (3, 5), (5, 0), (2, 7)]


@given(pitch_classes)
def test_shape_order_is_4_1_3_5_2_at_every_spot_by_major_root(p):
    assert [s for s, _ in shapes.shapes_at_spot(p)] == [4, 1, 3, 5, 2]


@given(pitch_classes)
def test_keys_at_a_spot_by_major_root_are_consecutive_fifths_and_contain_the_anchor(p):
    pairs = shapes.shapes_at_spot(p)
    keys = [n for _, n in pairs]
    assert [(b - a) % 12 for a, b in itertools.pairwise(keys)] == [7, 7, 7, 7]
    assert set(keys) == {n for n in range(12) if p in pitch.pentatonic(n)}
    for shape, n in pairs:
        assert shapes.anchor_pitch(n, shape) == p


@given(pitch_classes)
def test_minor_keys_at_a_spot_are_the_major_roots_shifted_down_three(p):
    for shape, n in shapes.shapes_at_spot(p):
        m = pitch.relative_minor(n)
        assert m == (n - 3) % 12
        assert (m + pitch.minor_pentatonic_degrees()[shape - 1]) % 12 == p


# --- Key-change cost unchanged: k fifths, 5 - |k| shared notes, |k| changes ---------------------


@given(pitch_classes, fifths_moves)
def test_p_scales_k_fifths_apart_share_five_minus_abs_k_notes(n, k):
    n2 = pitch.transpose(n, fifths.semitones_for_fifths(k))
    shared = cost.shared_notes(pitch.pentatonic(n), pitch.pentatonic(n2))
    assert shared == 5 - abs(k)


@given(pitch_classes, fifths_moves)
def test_p_min_motion_is_abs_k(n, k):
    n2 = pitch.transpose(n, fifths.semitones_for_fifths(k))
    assert cost.min_motion(pitch.pentatonic(n), pitch.pentatonic(n2)) == abs(k)


@given(pitch_classes, fifths_moves)
def test_p_window_moves_k_places_under_phi(n, k):
    n2 = pitch.transpose(n, fifths.semitones_for_fifths(k))
    moved = frozenset((x + k) % 12 for x in fifths.phi_set(pitch.pentatonic(n)))
    assert fifths.phi_set(pitch.pentatonic(n2)) == moved


@given(pitch_classes, st.integers(-5, 5).filter(lambda k: k != 0))
def test_p_changed_notes_move_one_semitone_down_for_k_positive(n, k):
    n2 = pitch.transpose(n, fifths.semitones_for_fifths(k))
    old_scale, new_scale = pitch.pentatonic(n), pitch.pentatonic(n2)
    changes = cost.note_changes(n, k)
    assert len(changes) == abs(k)
    assert {old for old, _ in changes} == old_scale - new_scale
    assert {new for _, new in changes} == new_scale - old_scale
    step = -1 if k > 0 else 1
    assert all(new == (old + step) % 12 for old, new in changes)


def test_note_changes_book_examples():
    assert cost.note_changes(0, 1) == frozenset({(0, 11)})  # C major -> G major: C -> B
    assert cost.note_changes(0, 0) == frozenset()


@given(pitch_classes, fifths_moves)
def test_note_changes_of_minor_key_m_are_those_of_its_set(m, k):
    # Minor key m and its set P_{m+3} are the same notes, so the same notes change.
    m2 = pitch.transpose(m, fifths.semitones_for_fifths(k))
    old, new = pitch.minor_pentatonic(m), pitch.minor_pentatonic(m2)
    changes = cost.note_changes(pitch.relative_major(m), k)
    assert {x for x, _ in changes} == old - new
    assert {y for _, y in changes} == new - old


@given(pitch_classes, shape_numbers, shape_numbers)
def test_moving_between_shapes_at_a_spot_shares_five_minus_abs_k_by_major_root(p, i, j):
    ni, nj = shapes.key_for_anchor(p, i), shapes.key_for_anchor(p, j)
    k = shapes.key_change_fifths(i, j)
    assert (nj - ni) % 12 == fifths.semitones_for_fifths(k)
    assert cost.shared_notes(pitch.pentatonic(ni), pitch.pentatonic(nj)) == 5 - abs(k)


# --- Helpers the book's re-indexed text and tables use -------------------------------------------
# relative_minor(n) = n - 3 (the minor home note of P_n); c_s = phi(a_s) = (3, 0, 2, 4, 1), the
# place of the anchor in the window {7n, ..., 7n + 4} (Proposition "five shapes at one spot");
# walk is the seam walk with keys given as major roots (table in "The seam").


@given(pitch_classes)
def test_relative_minor_is_three_semitones_down_and_inverts_relative_major(n):
    assert pitch.relative_minor(n) == (n - 3) % 12
    assert pitch.relative_major(pitch.relative_minor(n)) == n
    assert pitch.pentatonic(n) == pitch.minor_pentatonic(pitch.relative_minor(n))


def test_c_is_phi_of_the_anchor_offsets():
    assert [shapes.c(s) for s in range(1, 6)] == [3, 0, 2, 4, 1]
    assert [shapes.c(s) for s in range(1, 6)] == [fifths.phi(a) for a in E]


@given(pitch_classes, shape_numbers)
def test_c_is_the_place_of_the_anchor_in_the_window_of_p_n(n, s):
    assert fifths.phi(shapes.anchor_pitch(n, s)) == (7 * n + shapes.c(s)) % 12


@given(shape_numbers, shape_numbers)
def test_key_change_in_fifths_is_c_i_minus_c_j(i, j):
    assert shapes.key_change_fifths(i, j) == shapes.c(i) - shapes.c(j)


def test_sorting_shapes_by_minus_c_gives_4_1_3_5_2():
    assert sorted(range(1, 6), key=lambda s: -shapes.c(s)) == [4, 1, 3, 5, 2]


def test_walk_from_p_0_shape_1_matches_the_book_table():
    # P_0 P_7 P_2 P_9 P_4 P_11 P_6 (A E B F# C# G# Eb minor); frets 5 5 5 5 4 4 4.
    assert [tuple(s) for s in walk.walk(0, 1, 6)] == [
        (0, 1, 5),
        (7, 3, 5),
        (2, 5, 5),
        (9, 2, 5),
        (4, 4, 4),
        (11, 1, 4),
        (6, 3, 4),
    ]


@given(pitch_classes, shape_numbers, st.integers(0, 12))
def test_walk_from_minor_key_m_steps_its_minor_key_up_a_fifth(m, s, steps):
    stops = walk.walk(pitch.relative_major(m), s, steps)
    assert [pitch.relative_minor(stop.key) for stop in stops] == [
        (m + 7 * i) % 12 for i in range(steps + 1)
    ]


def test_the_walk_table_names_each_stop_by_its_set_and_its_minor_key():
    rows = tables.circle_walk().splitlines()
    assert rows[0] == "| set | $P_0$ | $P_7$ | $P_2$ | $P_9$ | $P_4$ | $P_{11}$ | $P_6$ |"
    assert rows[2].endswith("| A | E | B | F♯ | C♯ | G♯ | E♭ |")


# --- Facts the re-indexed book text states -------------------------------------------------------


@given(pitch_classes)
def test_minor_home_note_sits_at_7n_plus_3_in_the_window(n):
    # Proposition "A pentatonic scale is an interval": the minor home note n - 3 is at 7n + 3.
    assert fifths.phi(pitch.relative_minor(n)) == (7 * n + 3) % 12


def test_cost_table_sets_from_p_0():
    # Table "Cost of transposing a pentatonic set by k fifths": P_0 to P_{7k}, with minor keys.
    expected = {
        1: (7, "E"), -1: (5, "D"), 2: (2, "B"), -2: (10, "G"), 3: (9, "F#"), -3: (3, "C"),
        4: (4, "C#"), -4: (8, "F"), 5: (11, "G#"), -5: (1, "Bb"),
    }  # fmt: skip
    for k, (n, minor) in expected.items():
        assert pitch.transpose(0, fifths.semitones_for_fifths(k)) == n
        assert pitch.relative_minor(n) == pitch.parse_note(minor)


def test_appendix_b_name_the_set():
    # Drill "Name the set": E minor, G major, F# minor, C minor, Bb major, D minor.
    minors = {"E": 7, "F#": 9, "C": 3, "D": 5}
    majors = {"G": 7, "Bb": 10}
    for name, n in minors.items():
        assert pitch.relative_major(pitch.parse_note(name)) == n
    for name, n in majors.items():
        assert pitch.parse_note(name) == n
    assert pitch.minor_pentatonic(pitch.parse_note("E")) == pitch.pentatonic(pitch.parse_note("G"))
    assert pitch.relative_minor(2) == pitch.parse_note("B")
    assert pitch.relative_minor(10) == pitch.parse_note("G")


def test_appendix_b_d_minor_is_p_5_and_differs_from_p_0_by_e_to_f():
    assert pitch.minor_pentatonic(2) == pitch.pentatonic(5) == frozenset({5, 7, 9, 0, 2})
    assert cost.note_changes(0, -1) == frozenset({(4, 5)})


@given(pitch_classes)
def test_major_scale_is_the_window_of_p_n_with_one_more_fifth_each_end(n):
    # Stub "The major scale as a window of seven": phi(major on n) = {7n - 1, ..., 7n + 5}.
    assert fifths.phi_set(pitch.major_scale(n)) == frozenset((7 * n + j) % 12 for j in range(-1, 6))
    assert pitch.pentatonic(n) == pitch.major_scale(n) - {(n + 5) % 12, (n + 11) % 12}
