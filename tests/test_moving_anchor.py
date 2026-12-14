"""Tests for the chapter "Moving the anchor": the key change when the anchor moves.

Rule: chapters/moving-anchor.qmd (stub), extending Proposition "key change at a fixed spot"
(@prp-delta: n = p - a_s, Delta_{i->j} = a_i - a_j) from a fixed anchor to a moving one. Notation
is the major-root one: shape s of P_n has its anchor on the pitch class n + a_s, with
a = (-3, 0, 2, 4, 7), and c_s = phi(a_s) = (3, 0, 2, 4, 1), phi(x) = 7x mod 12.

Proposition the chapter should prove ("moving the anchor")
----------------------------------------------------------
Play shape i of P_n, with its anchor at pitch p = n + a_i. Move the anchor d frets (d > 0 up the
neck, d < 0 down, any integer) and play shape j there. The box is shape j of the set P_{n'} with

    n' = n + a_i - a_j + d   (mod 12),

so the key changes by Delta_{i->j}(d) = a_i - a_j + d = Delta_{i->j} + d semitones. In fifths
coordinates the key change is the integer k in -5..6 with

    k  =  c_i - c_j + 7d  =  c_i - c_j - 5d   (mod 12),

so phi(n') = phi(n) + k. Hence: (1) d = 0 is @prp-delta; (2) only d mod 12 matters, so d = +-12
changes nothing; (3) each fret up is a further +7 fifths (equivalently -5), each fret down -7
(equivalently +5); (4) for fixed i, j the twelve values d = 0..11 give each of the twelve keys
exactly once; (5) the sets P_n and P_{n'} share max(0, 5 - |k|) notes (@prp-cost).
Proof: the new anchor pitch is p + d, and it must equal n' + a_j; solve for n'. Then apply phi.

(The tritone, 6 fifths, is its own negative; it is reported as +6, as ``fifths.fifths_moved``
does.)

API under test (shapes 1..5, keys are major roots 0..11, ``d`` any int, string 0 is the low E)
---------------------------------------------------------------------------------------------

``fretboard.shapes``

- ``p_key_after_move(n, from_shape, to_shape, d) -> int``: ``(n + a_i - a_j + d) mod 12``, in
  0..11: the major root of the set whose ``to_shape`` has its anchor ``d`` frets from the anchor
  of ``from_shape`` of P_n (up for positive d).
- ``move_key_change(i, j, d) -> int``: ``(a_i - a_j + d) mod 12``, semitones, 0..11. At d = 0 it
  is ``key_change(i, j)``.
- ``move_key_change_fifths(i, j, d) -> int``: the key change as fifths, ``fifths.fifths_moved``
  of ``move_key_change(i, j, d)``: the representative of ``c_i - c_j + 7d`` (mod 12) in -5..6.
  At d = 0 it is ``key_change_fifths(i, j)``.
- ``move_key_change_table(d) -> tuple[tuple[int, ...], ...]``: 5x5,
  ``table[i - 1][j - 1] == move_key_change_fifths(i, j, d)``. At d = 0 it is
  ``key_change_table()``.

``fretboard.tables``

- ``moving_anchor_table(d: int) -> str``: pipe table (Markdown) of ``move_key_change_table(d)``,
  laid out exactly as ``key_change_matrix()`` (same header and rule lines, rows ``**i**``, one
  cell per shape j). A cell is ``$\\cdot$`` for k = 0, and otherwise the signed k in math mode,
  a space, the interval name and an arrow, as in ``key_change_matrix()``: for example
  ``$+1$ P5$\\uparrow$``. For the tritone (k = +6, which has no ``change_label``) the cell starts
  with ``$+6$``. ``moving_anchor_table(0) == key_change_matrix()``.
"""

import itertools

import pytest
from hypothesis import given
from hypothesis import strategies as st

from fretboard import cost, fifths, pitch, shapes, tables, tuning

pytestmark = pytest.mark.xfail(strict=True, reason="awaiting implementation: moving anchor")

A = (-3, 0, 2, 4, 7)  # a_1..a_5: anchor offset from the major root
C = (3, 0, 2, 4, 1)  # c_1..c_5 = phi(a_s)

pitch_classes = st.integers(0, 11)
shape_numbers = st.integers(1, 5)
moves = st.integers(-40, 40)
tuning_names = st.sampled_from(["standard", "all-fourths"])
PAIRS = list(itertools.product(range(1, 6), repeat=2))


def semitones(i, j, d):
    """Independent statement of the rule: a_i - a_j + d, mod 12."""
    return (A[i - 1] - A[j - 1] + d) % 12


def fifths_rep(i, j, d):
    """k in -5..6 with k = c_i - c_j + 7d (mod 12), computed without the package."""
    k = (C[i - 1] - C[j - 1] + 7 * d) % 12
    return k - 12 if k > 6 else k


def brute_force_key(n, i, j, d, tun):
    """Major root n' found on the fretboard: put the anchor of shape i of P_n d frets away.

    Look at which set P_m has its shape j box anchored there on the low E string. Uses only
    ``p_shape_positions`` and ``note_at``, not the proposition.
    """
    string, fret = shapes.p_shape_positions(n, i, tun)[0]
    assert string == 0
    target = fret + d
    hits = [
        m
        for m in range(12)
        if (box := shapes.p_shape_positions(m, j, tun)[0])[0] == 0 and (box[1] - target) % 12 == 0
    ]
    assert len(hits) == 1, "exactly one set has shape j anchored at that fret"
    assert shapes.p_anchor_pitch(hits[0], j) == tuning.note_at(tun, 0, target)
    return hits[0]


# --- The stub's examples: A minor shape 1 at fret 5 is P_0 ----------------------------------------


@pytest.mark.parametrize("name", ["standard", "all-fourths"])
def test_stub_example_shape_4_two_frets_up_is_e_minor_up_a_fifth(name):
    tun = tuning.tuning(name)
    assert shapes.p_shape_positions(0, 1, tun)[0] == (0, 5)  # A minor shape 1, anchor fret 5
    assert shapes.p_shape_positions(7, 4, tun)[0] == (0, 7)  # shape 4 of P_7 at fret 7
    assert shapes.p_key_after_move(0, 1, 4, +2) == 7
    assert pitch.relative_minor(shapes.p_key_after_move(0, 1, 4, +2)) == pitch.parse_note("E")
    assert shapes.move_key_change(1, 4, +2) == 7
    assert shapes.move_key_change_fifths(1, 4, +2) == +1


@pytest.mark.parametrize("name", ["standard", "all-fourths"])
def test_stub_example_shape_2_two_frets_down_is_also_e_minor(name):
    tun = tuning.tuning(name)
    assert shapes.p_shape_positions(7, 2, tun)[0] == (0, 3)  # shape 2 of P_7 at fret 3
    assert shapes.p_key_after_move(0, 1, 2, -2) == 7
    assert pitch.relative_minor(shapes.p_key_after_move(0, 1, 2, -2)) == pitch.parse_note("E")
    assert shapes.move_key_change(1, 2, -2) == 7
    assert shapes.move_key_change_fifths(1, 2, -2) == +1


def test_stub_examples_go_down_a_fifth_when_the_move_is_reversed():
    # Shape 4 at fret 7 (P_7) back to shape 1, anchor two frets down: A minor again, k = -1.
    assert shapes.p_key_after_move(7, 4, 1, -2) == 0
    assert shapes.move_key_change_fifths(4, 1, -2) == -1
    assert shapes.p_key_after_move(7, 2, 1, +2) == 0
    assert shapes.move_key_change_fifths(2, 1, +2) == -1


def test_a_further_example_shape_1_to_4_two_frets_down_is_c_minor_down_three_fifths():
    # K = a_1 - a_4 - 2 = -9 = 3: P_3 (C minor). Fifths: c_1 - c_4 - 14 = -15 = -3 (mod 12).
    assert shapes.p_key_after_move(0, 1, 4, -2) == 3
    assert pitch.relative_minor(3) == pitch.parse_note("C")
    assert shapes.move_key_change_fifths(1, 4, -2) == -3


# --- Brute force on the fretboard: every shape pair, every move d in -12..12 ----------------------


@pytest.mark.parametrize("name", ["standard", "all-fourths"])
@pytest.mark.parametrize(("i", "j"), PAIRS)
def test_p_key_after_move_matches_the_fretboard_for_every_n_and_d(i, j, name):
    tun = tuning.tuning(name)
    for n in range(12):
        for d in range(-12, 13):
            assert shapes.p_key_after_move(n, i, j, d) == brute_force_key(n, i, j, d, tun), (n, d)


@pytest.mark.parametrize(("i", "j"), PAIRS)
def test_move_key_change_is_a_i_minus_a_j_plus_d_for_d_in_minus_12_to_12(i, j):
    for d in range(-12, 13):
        assert shapes.move_key_change(i, j, d) == semitones(i, j, d)
        assert shapes.move_key_change_fifths(i, j, d) == fifths_rep(i, j, d)


@pytest.mark.parametrize("name", ["standard", "all-fourths"])
@pytest.mark.parametrize(("i", "j"), PAIRS)
def test_fifths_change_on_the_fretboard_is_the_change_in_phi_of_the_root(i, j, name):
    tun = tuning.tuning(name)
    for n in range(12):
        for d in range(-12, 13):
            new = brute_force_key(n, i, j, d, tun)
            k = shapes.move_key_change_fifths(i, j, d)
            assert -5 <= k <= 6
            assert (fifths.phi(new) - fifths.phi(n)) % 12 == k % 12


# --- Hypothesis: the rule and its consequences ----------------------------------------------------


@given(pitch_classes, shape_numbers, shape_numbers, moves)
def test_new_root_is_n_plus_a_i_minus_a_j_plus_d(n, i, j, d):
    assert shapes.p_key_after_move(n, i, j, d) == (n + A[i - 1] - A[j - 1] + d) % 12


@given(pitch_classes, shape_numbers, shape_numbers, moves)
def test_new_anchor_is_the_old_anchor_moved_d_semitones(n, i, j, d):
    n2 = shapes.p_key_after_move(n, i, j, d)
    assert shapes.p_anchor_pitch(n2, j) == (shapes.p_anchor_pitch(n, i) + d) % 12


@given(pitch_classes, shape_numbers, shape_numbers, moves)
def test_key_change_is_the_difference_of_the_roots(n, i, j, d):
    n2 = shapes.p_key_after_move(n, i, j, d)
    assert (n2 - n) % 12 == shapes.move_key_change(i, j, d)


@given(pitch_classes, shape_numbers, shape_numbers)
def test_d_zero_is_the_fixed_anchor_proposition_prp_delta(n, i, j):
    p = shapes.p_anchor_pitch(n, i)
    assert shapes.p_key_after_move(n, i, j, 0) == shapes.p_key_for_anchor(p, j)
    assert shapes.move_key_change(i, j, 0) == shapes.key_change(i, j)
    assert shapes.move_key_change_fifths(i, j, 0) == shapes.key_change_fifths(i, j)


def test_d_zero_table_is_the_fixed_anchor_table():
    assert shapes.move_key_change_table(0) == shapes.key_change_table()


@given(pitch_classes, shape_numbers, shape_numbers, moves)
def test_a_move_of_twelve_frets_gives_the_same_key(n, i, j, d):
    assert shapes.p_key_after_move(n, i, j, d + 12) == shapes.p_key_after_move(n, i, j, d)
    assert shapes.p_key_after_move(n, i, j, d - 12) == shapes.p_key_after_move(n, i, j, d)
    assert shapes.p_key_after_move(n, i, j, 12) == shapes.p_key_after_move(n, i, j, 0)
    assert shapes.move_key_change_fifths(i, j, d + 12) == shapes.move_key_change_fifths(i, j, d)


@given(shape_numbers, shape_numbers, moves)
def test_fifths_change_is_c_i_minus_c_j_plus_7d_mod_12(i, j, d):
    k = shapes.move_key_change_fifths(i, j, d)
    assert -5 <= k <= 6
    assert k % 12 == (C[i - 1] - C[j - 1] + 7 * d) % 12
    assert k % 12 == (shapes.p_c(i) - shapes.p_c(j) - 5 * d) % 12  # one fret up is -5 fifths
    assert k == fifths.fifths_moved(shapes.move_key_change(i, j, d))


@given(shape_numbers, shape_numbers, moves)
def test_each_fret_up_adds_seven_fifths_mod_12(i, j, d):
    k0 = shapes.move_key_change_fifths(i, j, d)
    k1 = shapes.move_key_change_fifths(i, j, d + 1)
    assert (k1 - k0) % 12 == 7
    assert shapes.move_key_change(i, j, d + 1) == (shapes.move_key_change(i, j, d) + 1) % 12


@given(shape_numbers, shape_numbers)
def test_for_fixed_shapes_the_twelve_moves_reach_each_key_exactly_once(i, j):
    assert {shapes.move_key_change(i, j, d) for d in range(12)} == set(range(12))
    assert {shapes.move_key_change_fifths(i, j, d) % 12 for d in range(12)} == set(range(12))


@given(shape_numbers, moves)
def test_same_shape_moved_d_frets_changes_the_key_by_d_semitones(s, d):
    assert shapes.move_key_change(s, s, d) == d % 12
    assert shapes.move_key_change_fifths(s, s, d) % 12 == (7 * d) % 12
    assert shapes.move_key_change_fifths(s, s, 0) == 0
    assert shapes.move_key_change_fifths(s, s, 1) == -5  # one fret up the neck, the same shape


@given(shape_numbers, shape_numbers, moves)
def test_going_back_reverses_the_key_change(i, j, d):
    assert (shapes.move_key_change(i, j, d) + shapes.move_key_change(j, i, -d)) % 12 == 0
    k, back = shapes.move_key_change_fifths(i, j, d), shapes.move_key_change_fifths(j, i, -d)
    assert (k + back) % 12 == 0
    if abs(k) < 6:  # not the tritone, which is its own negative
        assert back == -k


@given(pitch_classes, shape_numbers, shape_numbers, moves)
def test_moving_there_and_back_returns_to_the_start_key(n, i, j, d):
    m = shapes.p_key_after_move(n, i, j, d)
    assert shapes.p_key_after_move(m, j, i, -d) == n


@given(pitch_classes, shape_numbers, shape_numbers, shape_numbers, moves, moves)
def test_two_moves_compose_to_one_move_of_the_total_distance(n, i, j, h, d1, d2):
    first = shapes.p_key_after_move(n, i, j, d1)
    assert shapes.p_key_after_move(first, j, h, d2) == shapes.p_key_after_move(n, i, h, d1 + d2)


@given(shape_numbers, shape_numbers, moves)
def test_key_change_is_the_fixed_anchor_change_plus_d(i, j, d):
    assert shapes.move_key_change(i, j, d) == (shapes.key_change(i, j) + d) % 12


@given(pitch_classes, shape_numbers, shape_numbers, moves)
def test_moved_sets_share_five_minus_abs_k_notes(n, i, j, d):
    n2 = shapes.p_key_after_move(n, i, j, d)
    k = shapes.move_key_change_fifths(i, j, d)
    shared = cost.shared_notes(pitch.pentatonic(n), pitch.pentatonic(n2))
    assert shared == max(0, 5 - abs(k))


@given(pitch_classes, shape_numbers, shape_numbers, moves, tuning_names)
def test_the_moved_box_is_a_shape_of_the_new_set_anchored_at_the_moved_fret(n, i, j, d, name):
    tun = tuning.tuning(name)
    n2 = shapes.p_key_after_move(n, i, j, d)
    old_fret = shapes.p_shape_positions(n, i, tun)[0][1]
    box = shapes.p_shape_positions(n2, j, tun)
    assert (box[0][1] - (old_fret + d)) % 12 == 0
    assert {tuning.note_at(tun, s, f) for s, f in box} == pitch.pentatonic(n2)


# --- The tables -----------------------------------------------------------------------------------


@given(moves)
def test_table_entries_are_the_moving_key_change_in_fifths(d):
    table = shapes.move_key_change_table(d)
    assert len(table) == 5
    for i, row in zip(shapes.SHAPES, table, strict=True):
        assert len(row) == 5
        for j, k in zip(shapes.SHAPES, row, strict=True):
            assert k == shapes.move_key_change_fifths(i, j, d)


@given(moves)
def test_table_is_periodic_in_d_with_period_12(d):
    assert shapes.move_key_change_table(d + 12) == shapes.move_key_change_table(d)


def test_table_for_d_plus_2_row_1_matches_the_stub_examples():
    table = shapes.move_key_change_table(+2)
    assert table[0] == (2, 5, 3, 1, 4)  # row 1: c_1 - c_j + 14; entry for j = 4 is +1 (E minor)
    assert table[0][3] == +1
    assert shapes.move_key_change_table(-2)[0][1] == +1  # 1 -> 2, two frets down


def test_table_for_d_plus_1_is_every_entry_five_fifths_down_from_the_fixed_table():
    fixed = shapes.key_change_table()
    for i in range(5):
        for j in range(5):
            assert (shapes.move_key_change_table(1)[i][j] - fixed[i][j]) % 12 == 7


def test_markdown_table_for_d_zero_is_the_fixed_anchor_matrix():
    assert tables.moving_anchor_table(0) == tables.key_change_matrix()


def test_markdown_table_has_the_layout_of_the_key_change_matrix():
    for d in (-3, 2, 5):
        lines = tables.moving_anchor_table(d).splitlines()
        ref = tables.key_change_matrix().splitlines()
        assert len(lines) == len(ref) == 7
        assert lines[:2] == ref[:2]  # header and alignment rule
        for i, line in enumerate(lines[2:], start=1):
            assert line.startswith(f"| **{i}** | ")
            assert line.endswith(" |")
            assert len(line.split(" | ")) == 6


def test_markdown_table_d_plus_2_row_1_is_written_out():
    row = tables.moving_anchor_table(+2).splitlines()[2]
    assert row == (
        "| **1** | $+2$ M2$\\uparrow$ | $+5$ m2$\\downarrow$ | $+3$ m3$\\downarrow$ "
        "| $+1$ P5$\\uparrow$ | $+4$ M3$\\uparrow$ |"
    )


@pytest.mark.parametrize("d", range(-12, 13))
def test_markdown_cells_follow_the_fifths_table(d):
    lines = tables.moving_anchor_table(d).splitlines()[2:]
    for i, line in enumerate(lines, start=1):
        cells = line.split(" | ")[1:]
        cells[-1] = cells[-1].removesuffix(" |")
        for j, cell in enumerate(cells, start=1):
            k = shapes.move_key_change_fifths(i, j, d)
            if k == 0:
                assert cell == "$\\cdot$"
            elif k == 6:
                assert cell.startswith("$+6$")
            else:
                name, direction = shapes.change_label(k).split()
                arrow = "\\uparrow" if direction == "up" else "\\downarrow"
                assert cell == f"${k:+d}$ {name}${arrow}$"


@pytest.mark.parametrize("d", [-12, 12, 24])
def test_markdown_table_for_a_whole_octave_is_the_fixed_anchor_matrix(d):
    assert tables.moving_anchor_table(d) == tables.key_change_matrix()
