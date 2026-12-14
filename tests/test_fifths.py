"""Tests for ``fretboard.fifths``: fifths coordinates, phi(x) = 7x mod 12.

Rule: "One fretboard, every key", section "Fifths coordinates": phi is an involutive automorphism of
Z_12; phi(P(r)) is five consecutive integers; transposing by t semitones moves the window k =
7t mod 12 fifths (representative in -6..6).

API under test:

- ``phi(x) -> int``: ``7x mod 12``.
- ``phi_set(notes) -> frozenset[int]``: phi of each pitch class.
- ``fifths_moved(t) -> int``: k for a transposition of t semitones, in -5..5 (the tritone,
  t = 6, is unspecified).
- ``semitones_for_fifths(k) -> int``: ``7k mod 12``, in 0..11.
"""

import pytest
from hypothesis import given
from hypothesis import strategies as st

from fretboard import fifths, pitch

pitch_classes = st.integers(0, 11)
not_tritone = st.integers(-1000, 1000).filter(lambda t: t % 12 != 6)


@given(st.integers(-1000, 1000))
def test_phi_is_7x_mod_12(x):
    assert fifths.phi(x) == (7 * x) % 12


@given(pitch_classes)
def test_phi_is_its_own_inverse(x):
    # 7 * 7 = 49 = 1 (mod 12)
    assert fifths.phi(fifths.phi(x)) == x


@given(pitch_classes, pitch_classes)
def test_phi_is_additive(x, y):
    assert fifths.phi((x + y) % 12) == (fifths.phi(x) + fifths.phi(y)) % 12


def test_phi_is_a_bijection_on_z12():
    assert sorted(fifths.phi(x) for x in range(12)) == list(range(12))


@given(pitch_classes)
def test_a_fifth_up_is_one_step_in_phi(x):
    # phi(x + 7) = phi(x) + 49 = phi(x) + 1
    assert fifths.phi((x + 7) % 12) == (fifths.phi(x) + 1) % 12


def test_phi_of_d_is_minus3_to_1():
    # phi(D) = {0, 21, 35, 49, 70} = {0, 9, 11, 1, 10} = {-3, -2, -1, 0, 1}
    assert fifths.phi_set(pitch.minor_pentatonic_degrees()) == frozenset({0, 9, 11, 1, 10})
    assert fifths.phi_set(pitch.minor_pentatonic_degrees()) == frozenset(
        x % 12 for x in range(-3, 2)
    )


@given(pitch_classes)
def test_pentatonic_scale_is_five_consecutive_integers(r):
    # Proposition "A pentatonic scale is an interval".
    expected = frozenset((7 * r + j) % 12 for j in range(-3, 2))
    assert fifths.phi_set(pitch.minor_pentatonic(r)) == expected


def test_a_minor_is_the_window_0_to_4():
    # P(9) = A C D E G, "the window {0,1,2,3,4} = C G D A E".
    assert fifths.phi_set(pitch.minor_pentatonic(9)) == frozenset({0, 1, 2, 3, 4})
    assert [fifths.phi(x) for x in (0, 7, 2, 9, 4)] == [0, 1, 2, 3, 4]  # C G D A E


def test_e_minor_is_the_window_1_to_5():
    # Figure "circle": E minor pentatonic is G D A E B, one step clockwise of A minor.
    assert fifths.phi_set(pitch.minor_pentatonic(4)) == frozenset({1, 2, 3, 4, 5})


@pytest.mark.parametrize(
    ("t", "k"),
    [
        (0, 0),
        (7, 1),  # up a fifth
        (5, -1),  # up a fourth
        (2, 2),  # up a whole step
        (10, -2),  # down a whole step
        (9, 3),  # down a minor third
        (3, -3),  # up a minor third
        (4, 4),  # up a major third
        (8, -4),  # down a major third
        (11, 5),  # down a semitone
        (1, -5),  # up a semitone
    ],
)
def test_fifths_moved_matches_the_cost_table(t, k):
    assert fifths.fifths_moved(t) == k


@given(not_tritone)
def test_fifths_moved_is_7t_in_the_small_range(t):
    k = fifths.fifths_moved(t)
    assert -5 <= k <= 5
    assert (k - 7 * t) % 12 == 0


@given(not_tritone)
def test_semitones_for_fifths_inverts_fifths_moved(t):
    assert fifths.semitones_for_fifths(fifths.fifths_moved(t)) == t % 12


@given(st.integers(-100, 100))
def test_semitones_for_fifths_is_7k_mod_12(k):
    assert fifths.semitones_for_fifths(k) == (7 * k) % 12


def test_five_fifths_up_is_one_semitone_down():
    # The identity 5 x 7 = 35 = -1 (mod 12).
    assert fifths.semitones_for_fifths(5) == 11
    assert fifths.semitones_for_fifths(-5) == 1
    assert fifths.phi(5) == 11


def test_seven_sevens_is_one_and_five_sevens_is_minus_one():
    # Chapters "What a key change costs" and its seven-note stub: 7 x 7 = 49 = +1 and
    # 5 x 7 = 35 = -1 (mod 12).
    assert (7 * 7) % 12 == 1
    assert (5 * 7) % 12 == 12 - 1
    assert fifths.phi(7) == 1
    assert fifths.phi(5) == 11


def test_diminished_seventh_is_a_square_on_the_circle_of_fifths():
    # Chapter "The diminished seventh as a square" (stub): B D F Ab = {11, 2, 5, 8}, notes three
    # semitones apart, map under phi to four classes three apart.
    dim7 = frozenset({11, 2, 5, 8})
    image = fifths.phi_set(dim7)
    assert image == frozenset({5, 2, 11, 8})
    low = min(image)
    assert image == frozenset((low + 3 * n) % 12 for n in range(4))


@given(pitch_classes)
def test_every_diminished_seventh_is_a_square_on_the_circle_of_fifths(x):
    # 7 x 3 = 21 = 9 = -3 (mod 12), so a square of minor thirds maps to a square.
    dim7 = frozenset((x + 3 * n) % 12 for n in range(4))
    image = fifths.phi_set(dim7)
    assert image == frozenset((fifths.phi(x) + 3 * n) % 12 for n in range(4))
