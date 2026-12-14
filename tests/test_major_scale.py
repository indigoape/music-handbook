"""Tests for part 2, "Seven notes: the major scale and its modes", chapters 1 to 3.

Rule: the stub paragraphs of ``chapters/major-window.qmd`` (the major scale as a window of
seven), ``chapters/major-cost.qmd`` (what a key change costs with seven notes, the answer to
``@exr-major``) and ``chapters/relative-minor-modes.qmd`` (the relative minor and the modes),
plus standard theory. The shapes and the seam of the fourth chapter are in
``tests/test_major_shapes.py``.

Definitions and propositions the chapters should state (M_n is ``pitch.major_scale(n)``):

- D1 (major scale). M_n = n + {0, 2, 4, 5, 7, 9, 11}; twelve distinct sets, one per major root.
- P1 (window of seven). phi(M_n) = {7n - 1, ..., 7n + 5}: seven neighbours on the circle of
  fifths. It is the window {7n, ..., 7n + 4} of P_n with one more fifth at each end, the notes
  n + 5 (F in C major) at 7n - 1 and n + 11 (B in C major) at 7n + 5. Conversely, a seven-note
  set is a major scale exactly when phi of it is seven consecutive values (12 such sets).
- P2 (key change by k fifths). M_n and M_{n + 7k} share 7 - |k| notes for |k| <= 5, and
  exactly |k| notes change, each by one semitone, UP for k > 0 and DOWN for k < 0, because the
  note leaving the window and the note entering it are 7 places apart in fifths and
  7 x 7 = 49 = +1 (mod 12). The pentatonic case of ``@prp-cost`` is 5 x 7 = 35 = -1, so
  there the changed notes moved down.
  CORRECTION to the brief: "7 - |k| for |k| <= 7" does not survive reduction mod 12. A move of
  7 fifths is a move of -5 fifths, which shares 2 notes, not 0. The true statement is: shared
  = 7 - |k| for |k| <= 5, and the tritone (k = 6) also shares 2 notes (C major and F# major
  share F and B), where 5 notes change and the minimum total motion is 6 semitones (not every
  changed note moves one semitone). The minimum total motion is |k| for |k| <= 6.
- P3 (key signatures). The key M_{7k}, k in -7..7, is C major with the first |k| notes of the
  signature order altered by one semitone: sharps F C G D A E B (k > 0, raised), flats
  B E A D G C F (k < 0, lowered). Each is a run of the circle of fifths, and each step of the
  circle adds exactly the change of P2.
- P4 (modes). The seven modes are the seven choices of home note in M_n, named by the home
  note: Lydian, Ionian, Mixolydian, Dorian, Aeolian, Phrygian, Locrian are the homes
  n + 5, n, n + 7, n + 2, n + 9, n + 4, n + 11 (the scale degrees 4, 1, 5, 2, 6, 3, 7). The
  relative minor is the Aeolian mode on n + 9 = n - 3: A minor and C major are one set. In
  fifths coordinates the home sits at 7n + (i - 1) for the i-th mode in the list above, so the
  list is the window read left to right, F to B for C major.
- P5 (modes on one root). On a fixed home note r the mode order is Lydian, Ionian, Mixolydian,
  Dorian, Aeolian, Phrygian, Locrian; the set behind them is M_{r + 7}, M_r, M_{r - 7}, ...,
  M_{r - 35}, one fifth down each step, so (P2 with k = -1) each mode has exactly one note one
  semitone lower than the mode before: degrees 4, 7, 3, 6, 2, 5 in turn (#4, b7, b3, b6, b2,
  b5 against the major scale).
- P6 (tie to part 1). P_n = M_n minus {n + 5, n + 11}, the two ends of the window; with the
  home at n + 9 this says A minor pentatonic is A natural minor without its 2nd and 6th.

API the implementer should provide (``n`` and ``r`` are pitch classes 0..11, ``k`` is a number
of fifths, ``mode`` is one of ``pitch.MODE_NAMES``):

``fretboard.pitch`` (``major_scale``, ``MAJOR``, ``relative_minor`` already exist)
- ``MODE_NAMES: tuple[str, ...]`` = ("Lydian", "Ionian", "Mixolydian", "Dorian", "Aeolian",
  "Phrygian", "Locrian"), brightest to darkest, the order along the circle of fifths.
- ``mode_intervals(mode) -> tuple[int, ...]``: the seven semitone steps above the home note,
  sorted, e.g. Dorian is (0, 2, 3, 5, 7, 9, 10).
- ``mode_home(n, mode) -> int``: the home note of ``mode`` inside M_n.
- ``mode_major_root(home, mode) -> int``: the major root n of the set that ``mode`` on
  ``home`` plays; the inverse of ``mode_home`` in n.
- ``mode_scale(home, mode) -> frozenset[int]``: ``home + mode_intervals(mode)``, the same set
  as ``major_scale(mode_major_root(home, mode))``.
- ``mode_name(n, home) -> str``: the mode with home note ``home`` in M_n; ``ValueError`` if
  ``home`` is not in M_n.
- ``signature_notes(k) -> tuple[int, ...]``: for -7 <= k <= 7 the naturals that carry an
  accidental in the key M_{7k}, in signature order (k > 0: F C G D A E B, k < 0: B E A D G C
  F, first |k| of them); ``ValueError`` for |k| > 7.

``fretboard.fifths``
- ``run_start(notes) -> int | None``: for 1 to 11 pitch classes, ``s`` if phi(notes) is exactly
  {s, s + 1, ..., s + len - 1} (mod 12), else ``None``.

``fretboard.cost``
- ``note_changes_m(n, k) -> frozenset[(old, new)]``: as ``note_changes_p`` for M_n moved k
  fifths, 1 <= |k| <= 5 (``k = 0`` gives empty); ``new = old + 1`` if k > 0, ``old - 1`` if
  k < 0. ``ValueError`` for |k| > 5 (the tritone is not one-note-per-step).

Tests that use only existing API (they pass today and guard the facts the chapters state) are
unmarked; every test of new API is ``xfail(strict=True)`` until implemented.
"""

import itertools

import pytest
from hypothesis import given
from hypothesis import strategies as st

from fretboard import cost, fifths, pitch

awaiting = pytest.mark.xfail(strict=True, reason="awaiting implementation")

pitch_classes = st.integers(0, 11)
fifths_moves = st.integers(-5, 5)

MAJOR_STEPS = (0, 2, 4, 5, 7, 9, 11)
# (name, home above the major root, steps above home), in order along the circle of fifths.
MODES = [
    ("Lydian", 5, (0, 2, 4, 6, 7, 9, 11)),
    ("Ionian", 0, (0, 2, 4, 5, 7, 9, 11)),
    ("Mixolydian", 7, (0, 2, 4, 5, 7, 9, 10)),
    ("Dorian", 2, (0, 2, 3, 5, 7, 9, 10)),
    ("Aeolian", 9, (0, 2, 3, 5, 7, 8, 10)),
    ("Phrygian", 4, (0, 1, 3, 5, 7, 8, 10)),
    ("Locrian", 11, (0, 1, 3, 5, 6, 8, 10)),
]
SHARPS = (5, 0, 7, 2, 9, 4, 11)  # F C G D A E B
FLATS = (11, 4, 9, 2, 7, 0, 5)  # B E A D G C F


def is_run(values):
    """True if ``values`` (mod 12) is a block of consecutive integers on the 12-cycle."""
    vals = set(values)
    return any(all((s + j) % 12 in vals for j in range(len(vals))) for s in vals)


# --- D1 and P1: the major scale as a window of seven -----------------------------------------


@given(pitch_classes)
def test_major_scale_is_n_plus_0_2_4_5_7_9_11(n):
    assert pitch.major_scale(n) == frozenset((n + d) % 12 for d in MAJOR_STEPS)
    assert pitch.MAJOR == MAJOR_STEPS


def test_c_major_is_the_white_keys():
    assert pitch.major_scale(0) == frozenset({0, 2, 4, 5, 7, 9, 11})  # C D E F G A B


def test_twelve_roots_give_twelve_distinct_seven_note_sets():
    assert len({pitch.major_scale(n) for n in range(12)}) == 12
    assert all(len(pitch.major_scale(n)) == 7 for n in range(12))


@given(pitch_classes)
def test_phi_of_m_n_is_seven_neighbours_from_7n_minus_1(n):
    # Proposition P1.
    assert fifths.phi_set(pitch.major_scale(n)) == frozenset((7 * n + j) % 12 for j in range(-1, 6))


def test_c_major_in_fifths_is_f_c_g_d_a_e_b():
    assert [fifths.phi(x) for x in (5, 0, 7, 2, 9, 4, 11)] == [11, 0, 1, 2, 3, 4, 5]
    assert fifths.phi_set(pitch.major_scale(0)) == frozenset({11, 0, 1, 2, 3, 4, 5})


@given(pitch_classes)
def test_the_ends_of_the_window_are_the_fourth_and_the_seventh_degree(n):
    # Proposition P1: F and B for C major, at 7n - 1 and 7n + 5.
    assert fifths.phi((n + 5) % 12) == (7 * n - 1) % 12
    assert fifths.phi((n + 11) % 12) == (7 * n + 5) % 12


@given(pitch_classes)
def test_the_window_of_m_n_contains_the_window_of_p_n_plus_one_note_each_end(n):
    p_window = fifths.phi_set(pitch.pentatonic(n))
    m_window = fifths.phi_set(pitch.major_scale(n))
    assert p_window < m_window
    assert m_window - p_window == {(7 * n - 1) % 12, (7 * n + 5) % 12}
    assert pitch.major_scale(n) - pitch.pentatonic(n) == {(n + 5) % 12, (n + 11) % 12}


@given(pitch_classes, st.integers(0, 11))
def test_transposing_a_major_scale_translates_its_window(n, t):
    moved = frozenset((x + 7 * t) % 12 for x in fifths.phi_set(pitch.major_scale(n)))
    assert fifths.phi_set(pitch.major_scale(pitch.transpose(n, t))) == moved


def test_a_seven_note_set_is_a_major_scale_iff_its_fifths_are_consecutive():
    # Answer of @exr-major: "a diatonic scale is seven consecutive values in fifths coordinates".
    found = {
        frozenset(c) for c in itertools.combinations(range(12), 7) if is_run(fifths.phi_set(c))
    }
    assert found == {pitch.major_scale(n) for n in range(12)}


@awaiting
@given(pitch_classes)
def test_run_start_of_the_pentatonic_and_major_windows(n):
    assert fifths.run_start(pitch.pentatonic(n)) == (7 * n) % 12
    assert fifths.run_start(pitch.major_scale(n)) == (7 * n - 1) % 12


@awaiting
def test_run_start_is_none_for_a_set_that_is_not_a_block_of_fifths():
    assert fifths.run_start({0, 1, 2, 3, 4, 5, 6}) is None  # a chromatic cluster
    assert fifths.run_start({0, 2, 4, 6, 8, 10}) is None  # the whole-tone scale


@awaiting
def test_run_start_finds_exactly_the_twelve_major_scales_among_seven_note_sets():
    starts = {
        frozenset(c): fifths.run_start(c)
        for c in itertools.combinations(range(12), 7)
        if fifths.run_start(c) is not None
    }
    assert set(starts) == {pitch.major_scale(n) for n in range(12)}
    assert all(starts[pitch.major_scale(n)] == (7 * n - 1) % 12 for n in range(12))


# --- P2: what a key change costs, with seven notes -------------------------------------------


@given(pitch_classes, fifths_moves)
def test_major_scales_k_fifths_apart_share_seven_minus_abs_k_notes(n, k):
    n2 = pitch.transpose(n, fifths.semitones_for_fifths(k))
    assert cost.shared_notes(pitch.major_scale(n), pitch.major_scale(n2)) == 7 - abs(k)


def test_seven_fifths_is_five_fifths_the_other_way_and_shares_two_not_zero():
    # Correction to the brief: 7 - |k| fails past |k| = 5 because k is only defined mod 12.
    n7 = fifths.semitones_for_fifths(7)
    assert n7 == fifths.semitones_for_fifths(-5)
    assert cost.shared_notes(pitch.major_scale(0), pitch.major_scale(n7)) == 2


@given(pitch_classes)
def test_the_tritone_pair_shares_two_notes_the_f_and_the_b(n):
    other = pitch.transpose(n, 6)
    shared = pitch.major_scale(n) & pitch.major_scale(other)
    assert shared == {(n + 5) % 12, (n + 11) % 12}


@pytest.mark.parametrize("n", [0, 3])
@pytest.mark.parametrize("k", range(-6, 7))
def test_min_motion_between_keys_k_fifths_apart_is_abs_k(n, k):
    n2 = pitch.transpose(n, fifths.semitones_for_fifths(k))
    assert cost.min_motion(pitch.major_scale(n), pitch.major_scale(n2)) == abs(k)


@pytest.mark.parametrize(
    ("k", "n", "shared", "motion"),
    [
        (0, 0, 7, 0),
        (1, 7, 6, 1),
        (-1, 5, 6, 1),
        (2, 2, 5, 2),
        (-2, 10, 5, 2),
        (3, 9, 4, 3),
        (-3, 3, 4, 3),
        (4, 4, 3, 4),
        (-4, 8, 3, 4),
        (5, 11, 2, 5),
        (-5, 1, 2, 5),
        (6, 6, 2, 6),
    ],
)
def test_cost_table_from_c_major(k, n, shared, motion):
    # The table the chapter gives, as @tbl-cost does for five notes: C major to M_{7k}.
    assert fifths.semitones_for_fifths(k) == n
    assert cost.shared_notes(pitch.major_scale(0), pitch.major_scale(n)) == shared
    assert cost.min_motion(pitch.major_scale(0), pitch.major_scale(n)) == motion


def test_seven_times_seven_is_plus_one_and_five_times_seven_is_minus_one():
    assert (7 * 7) % 12 == 1
    assert (5 * 7) % 12 == 11  # -1: the pentatonic direction


@awaiting
def test_note_changes_m_book_examples():
    assert cost.note_changes_m(0, 1) == frozenset({(5, 6)})  # C -> G major: F -> F#
    assert cost.note_changes_m(0, -1) == frozenset({(11, 10)})  # C -> F major: B -> Bb
    assert cost.note_changes_m(0, 2) == frozenset({(5, 6), (0, 1)})  # C -> D: F, C sharpened
    assert cost.note_changes_m(0, 0) == frozenset()


@awaiting
@given(pitch_classes, st.integers(-5, 5).filter(lambda k: k != 0))
def test_changed_notes_move_one_semitone_up_for_k_positive_down_for_k_negative(n, k):
    n2 = pitch.transpose(n, fifths.semitones_for_fifths(k))
    old_scale, new_scale = pitch.major_scale(n), pitch.major_scale(n2)
    changes = cost.note_changes_m(n, k)
    assert len(changes) == abs(k)
    assert {old for old, _ in changes} == old_scale - new_scale
    assert {new for _, new in changes} == new_scale - old_scale
    step = 1 if k > 0 else -1
    assert all(new == (old + step) % 12 for old, new in changes)


@awaiting
@given(pitch_classes, st.integers(1, 5))
def test_changed_notes_are_seven_places_apart_in_fifths_which_is_why_they_move_up(n, k):
    # Proof of P2: leaving and entering notes are the window length 7 apart, and 7 x 7 = +1.
    for old, new in cost.note_changes_m(n, k):
        assert (fifths.phi(new) - fifths.phi(old)) % 12 == 7
    for old, new in cost.note_changes_m(n, -k):
        assert (fifths.phi(new) - fifths.phi(old)) % 12 == 5  # -7


@awaiting
@given(pitch_classes, st.sampled_from([6, -6, 7, -7, 12]))
def test_note_changes_m_refuses_the_tritone_and_beyond(n, k):
    with pytest.raises(ValueError, match=r".+"):
        cost.note_changes_m(n, k)


@given(pitch_classes)
def test_the_tritone_changes_five_notes_with_total_motion_six_so_not_all_by_one(n):
    other = pitch.transpose(n, 6)
    a, b = pitch.major_scale(n), pitch.major_scale(other)
    assert len(a - b) == 5
    assert cost.min_motion(a, b) == 6


@awaiting
@given(pitch_classes, fifths_moves)
def test_note_changes_m_is_the_inverse_of_the_reverse_move(n, k):
    n2 = pitch.transpose(n, fifths.semitones_for_fifths(k))
    forward = cost.note_changes_m(n, k)
    back = cost.note_changes_m(n2, -k)
    assert back == frozenset((new, old) for old, new in forward)


# --- P3: key signatures ------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("name", "k"),
    [("C", 0), ("G", 1), ("D", 2), ("A", 3), ("E", 4), ("B", 5),
     ("F", -1), ("Bb", -2), ("Eb", -3), ("Ab", -4), ("Db", -5)],
)  # fmt: skip
def test_key_signature_count_is_the_fifths_moved_from_c(name, k):
    # Sharps counted positive, flats negative (7 x 7 = 1 makes "k fifths up" the key 7k).
    assert fifths.fifths_moved(pitch.parse_note(name)) == k


@awaiting
def test_signature_notes_examples():
    assert pitch.signature_notes(0) == ()
    assert pitch.signature_notes(1) == (5,)  # G major: F#
    assert pitch.signature_notes(3) == (5, 0, 7)  # A major: F# C# G#
    assert pitch.signature_notes(-1) == (11,)  # F major: Bb
    assert pitch.signature_notes(-2) == (11, 4)  # Bb major: Bb Eb


@awaiting
def test_the_order_of_sharps_and_flats_is_the_circle_of_fifths_run():
    assert pitch.signature_notes(7) == SHARPS
    assert pitch.signature_notes(-7) == FLATS
    assert [fifths.phi(x) for x in pitch.signature_notes(7)] == [11, 0, 1, 2, 3, 4, 5]
    assert [fifths.phi(x) for x in pitch.signature_notes(-7)] == [5, 4, 3, 2, 1, 0, 11]


@awaiting
@given(st.integers(-7, 7))
def test_signature_notes_is_the_first_abs_k_sharps_or_flats(k):
    order = SHARPS if k >= 0 else FLATS
    assert pitch.signature_notes(k) == order[: abs(k)]


@awaiting
@given(st.integers(-7, 7))
def test_major_key_7k_is_c_major_with_the_signature_notes_moved_a_semitone(k):
    step = 1 if k >= 0 else -1
    altered = set(pitch.signature_notes(k))
    expected = frozenset((x + step) % 12 if x in altered else x for x in pitch.major_scale(0))
    assert pitch.major_scale(fifths.semitones_for_fifths(k)) == expected


@awaiting
@pytest.mark.parametrize("k", [8, -8, 12])
def test_signature_notes_rejects_more_than_seven(k):
    with pytest.raises(ValueError, match=r".+"):
        pitch.signature_notes(k)


@awaiting
@given(st.integers(0, 6))
def test_each_new_sharp_is_the_change_of_one_fifth_up(j):
    # From the key with j sharps to j + 1: the note signature_notes(j + 1)[-1] rises a semitone.
    x = pitch.signature_notes(j + 1)[-1]
    assert cost.note_changes_m(fifths.semitones_for_fifths(j), 1) == frozenset({(x, (x + 1) % 12)})


@awaiting
@given(st.integers(0, 6))
def test_each_new_flat_is_the_change_of_one_fifth_down(j):
    x = pitch.signature_notes(-(j + 1))[-1]
    assert cost.note_changes_m(fifths.semitones_for_fifths(-j), -1) == frozenset(
        {(x, (x - 1) % 12)}
    )


# --- P4: the modes are the seven choices of home note ------------------------------------------


@awaiting
def test_mode_names_run_from_lydian_to_locrian_along_the_circle_of_fifths():
    assert tuple(name for name, _, _ in MODES) == pitch.MODE_NAMES


@awaiting
@pytest.mark.parametrize(("mode", "offset", "steps"), MODES)
def test_mode_intervals_are_standard_theory(mode, offset, steps):
    assert pitch.mode_intervals(mode) == steps


@awaiting
@given(n=pitch_classes)
@pytest.mark.parametrize(("mode", "offset"), [(m, o) for m, o, _ in MODES])
def test_mode_home_is_the_note_of_the_scale_named_by_the_mode(n, mode, offset):
    assert pitch.mode_home(n, mode) == (n + offset) % 12
    assert pitch.mode_home(n, mode) in pitch.major_scale(n)


@awaiting
@given(pitch_classes)
def test_the_seven_homes_of_a_set_are_its_seven_notes_one_per_mode(n):
    homes = [pitch.mode_home(n, mode) for mode in pitch.MODE_NAMES]
    assert set(homes) == pitch.major_scale(n)
    assert len(set(homes)) == 7


@awaiting
@given(n=pitch_classes)
@pytest.mark.parametrize("mode", [m[0] for m in MODES])
def test_a_mode_is_the_same_set_from_another_home_note(n, mode):
    home = pitch.mode_home(n, mode)
    assert pitch.mode_scale(home, mode) == pitch.major_scale(n)
    assert pitch.mode_major_root(home, mode) == n
    assert pitch.mode_scale(home, mode) == frozenset(
        (home + d) % 12 for d in pitch.mode_intervals(mode)
    )


@awaiting
@given(pitch_classes, st.integers(0, 6))
def test_mode_name_inverts_mode_home(n, i):
    mode = pitch.MODE_NAMES[i]
    assert pitch.mode_name(n, pitch.mode_home(n, mode)) == mode


@awaiting
def test_mode_name_examples_and_a_home_outside_the_scale():
    assert pitch.mode_name(0, 2) == "Dorian"  # D in C major
    assert pitch.mode_name(0, 9) == "Aeolian"  # A in C major
    assert pitch.mode_name(0, 11) == "Locrian"
    with pytest.raises(ValueError, match=r".+"):
        pitch.mode_name(0, 1)  # C# is not in C major


@awaiting
def test_c_major_and_a_minor_are_one_set_with_one_window():
    assert pitch.mode_scale(9, "Aeolian") == pitch.major_scale(0)
    assert pitch.mode_home(0, "Aeolian") == 9 == pitch.relative_minor(0)
    # the same seven notes in fifths coordinates: F C G D A E B, two different roots
    assert fifths.phi_set(pitch.mode_scale(9, "Aeolian")) == fifths.phi_set(pitch.major_scale(0))
    assert fifths.phi_set(pitch.major_scale(0)) == frozenset({11, 0, 1, 2, 3, 4, 5})


@awaiting
@given(pitch_classes)
def test_the_relative_minor_is_the_aeolian_home_a_minor_third_below(n):
    assert pitch.mode_home(n, "Aeolian") == pitch.relative_minor(n) == (n - 3) % 12
    assert pitch.mode_scale(pitch.relative_minor(n), "Aeolian") == pitch.major_scale(n)


@awaiting
@given(pitch_classes)
def test_the_home_of_the_ith_mode_sits_at_place_i_minus_one_of_the_window(n):
    # Proposition P4: Lydian at 7n - 1, Ionian at 7n, ..., Locrian at 7n + 5.
    for i, mode in enumerate(pitch.MODE_NAMES):
        assert fifths.phi(pitch.mode_home(n, mode)) == (7 * n + i - 1) % 12


# --- P5: the modes on one root, Lydian to Locrian ----------------------------------------------


@awaiting
@given(pitch_classes)
def test_modes_on_one_root_are_sets_one_fifth_further_down_each_step(r):
    roots = [pitch.mode_major_root(r, mode) for mode in pitch.MODE_NAMES]
    assert roots == [(r + 7 * (1 - i)) % 12 for i in range(7)]
    assert [(b - a) % 12 for a, b in itertools.pairwise(roots)] == [5] * 6  # a fifth down


@awaiting
@given(pitch_classes)
def test_each_mode_has_one_note_a_semitone_lower_than_the_mode_before(r):
    scales = [pitch.mode_scale(r, mode) for mode in pitch.MODE_NAMES]
    for brighter, darker in itertools.pairwise(scales):
        (high,) = brighter - darker
        (low,) = darker - brighter
        assert low == (high - 1) % 12


@awaiting
@given(pitch_classes)
def test_the_lowered_degrees_from_lydian_to_locrian_are_4_7_3_6_2_5(r):
    scales = [pitch.mode_scale(r, mode) for mode in pitch.MODE_NAMES]
    lowered = [next(iter(a - b)) for a, b in itertools.pairwise(scales)]
    # The note each mode loses, in semitones above the home note: #4, b7, b3, b6, b2, b5 are
    # lowered in turn, so the brighter mode has 6, 11, 4, 9, 2, 7 where the darker has one less.
    assert [(x - r) % 12 for x in lowered] == [6, 11, 4, 9, 2, 7]


@awaiting
@given(pitch_classes)
def test_brightness_falls_by_one_semitone_per_mode(r):
    totals = [sum(pitch.mode_intervals(mode)) for mode in pitch.MODE_NAMES]
    assert totals == [39 - i for i in range(7)]  # Lydian 39 ... Locrian 33


@awaiting
@given(pitch_classes, st.integers(0, 5))
def test_the_mode_step_is_the_one_note_change_of_proposition_cost_with_k_minus_one(r, i):
    brighter = pitch.mode_major_root(r, pitch.MODE_NAMES[i])
    darker = pitch.mode_major_root(r, pitch.MODE_NAMES[i + 1])
    assert darker == pitch.transpose(brighter, fifths.semitones_for_fifths(-1))
    (high,) = pitch.mode_scale(r, pitch.MODE_NAMES[i]) - pitch.mode_scale(
        r, pitch.MODE_NAMES[i + 1]
    )
    assert cost.note_changes_m(brighter, -1) == frozenset({(high, (high - 1) % 12)})


@awaiting
def test_c_modes_from_lydian_to_locrian_are_the_book_scales():
    # Lydian on C = G major, Ionian = C major, ..., Locrian on C = Db major (C D♭ E♭ F G♭ A♭ B♭).
    sets = {mode: pitch.mode_scale(0, mode) for mode in pitch.MODE_NAMES}
    assert sets["Lydian"] == pitch.major_scale(7)
    assert sets["Mixolydian"] == pitch.major_scale(5)  # F major
    assert sets["Dorian"] == pitch.major_scale(10)  # Bb major
    assert sets["Aeolian"] == pitch.major_scale(3)  # Eb major
    assert sets["Phrygian"] == pitch.major_scale(8)  # Ab major
    assert sets["Locrian"] == pitch.major_scale(1)  # Db major


# --- P6: back to part 1 ------------------------------------------------------------------------


@given(pitch_classes)
def test_p_n_is_the_major_scale_without_the_two_ends_of_its_window(n):
    ends = {(n + 5) % 12, (n + 11) % 12}
    assert pitch.pentatonic(n) == pitch.major_scale(n) - ends


@awaiting
def test_p_0_is_c_major_or_a_natural_minor_with_f_and_b_left_out():
    f, b = pitch.parse_note("F"), pitch.parse_note("B")
    assert pitch.pentatonic(0) == pitch.mode_scale(0, "Ionian") - {f, b}
    assert pitch.pentatonic(0) == pitch.mode_scale(9, "Aeolian") - {f, b}


@awaiting
@given(pitch_classes)
def test_minor_pentatonic_is_natural_minor_without_its_second_and_sixth(m):
    assert pitch.minor_pentatonic(m) == pitch.mode_scale(m, "Aeolian") - {
        (m + 2) % 12,
        (m + 8) % 12,
    }
