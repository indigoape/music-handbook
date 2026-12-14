"""Further facts that the part 3 chapters and the Afterword state, beyond ``test_sixth_diminished``.

Each test names the proposition (Quarto id) whose proof or commentary uses the fact. They use the
part 3 API only; brute force over Z_12 is written out where the fact is a count.
"""

import itertools

import pytest
from hypothesis import given
from hypothesis import strategies as st

from fretboard import cost, fifths, pitch, shapes

pitch_classes = st.integers(0, 11)


def _dist(x, y):
    d = (y - x) % 12
    return min(d, 12 - d)


# --- @prp-dim-square ------------------------------------------------------------------------------


@given(pitch_classes)
def test_phi_maps_each_diminished_seventh_to_itself(x):
    assert fifths.phi_set(pitch.diminished_seventh(x)) == pitch.diminished_seventh(x)


# --- @prp-sd-minor-third and the comparison with a fifth -----------------------------------------


def test_a_fifth_costs_four_by_moving_f_and_ab_two_semitones_each():
    # F -> Eb and Ab -> F#, every other note stays: a pairing that reaches min_motion.
    assert (
        _dist(5, 3) + _dist(8, 6)
        == 4
        == cost.min_motion(pitch.sixth_diminished(0), pitch.sixth_diminished(7))
    )
    # Pairing each changed note with its nearest arrival instead costs more: F -> F#, Ab -> Eb.
    assert _dist(5, 6) + _dist(8, 3) == 6


@given(pitch_classes)
def test_a_tritone_moves_each_note_of_the_sixth_chord_one_semitone(n):
    old, new = pitch.sixth_chord(n), pitch.sixth_chord(n + 6)
    assert pitch.sixth_diminished(n) - old == pitch.sixth_diminished(n + 6) - new
    assert all(sum(_dist(x, y) == 1 for y in new) == 1 for x in old)
    assert cost.min_motion(old, new) == 4


# --- @prp-sd-shared: the real pattern behind 8, 6, 5, 6, 5, 4, 4 ---------------------------------


@given(pitch_classes, st.integers(-6, 6).filter(lambda k: k != 0))
def test_shared_notes_are_the_major_overlap_plus_both_added_notes_from_three_fifths(n, k):
    m = (n + fifths.semitones_for_fifths(k)) % 12
    major = cost.shared_notes(pitch.major_scale(n), pitch.major_scale(m))
    assert major == (7 - abs(k) if abs(k) <= 5 else 2)
    added_in_other = int((n + 8) % 12 in pitch.major_scale(m)) + int(
        (m + 8) % 12 in pitch.major_scale(n)
    )
    assert added_in_other == (2 if abs(k) >= 3 else 0)
    shared = cost.shared_notes(pitch.sixth_diminished(n), pitch.sixth_diminished(m))
    assert shared == major + added_in_other


# --- @prp-sd-spot ---------------------------------------------------------------------------------


@given(pitch_classes)
def test_the_keys_at_a_spot_are_phi_p_minus_5_to_plus_1_and_phi_p_plus_4(p):
    keys = [n for _, n in shapes.sd_keys_at_spot(p)]
    run = {(fifths.phi(p) + j) % 12 for j in range(-5, 2)}
    assert fifths.phi_set(keys) == frozenset(run | {(fifths.phi(p) + 4) % 12})


@given(pitch_classes, st.integers(0, 11), st.integers(0, 7), st.integers(0, 7))
def test_moving_the_anchor_m_frets_adds_m_to_the_key_change(p, m, i, j):
    di, ni = shapes.sd_keys_at_spot(p)[i]
    dj, nj = shapes.sd_keys_at_spot((p + m) % 12)[j]
    assert (nj - ni) % 12 == (m + di - dj) % 12


def test_six_shape_moves_at_a_spot_cost_two_semitones_the_minor_thirds():
    keys = shapes.sd_keys_at_spot(9)
    cheap = sorted(
        (di, dj)
        for (di, ni), (dj, nj) in itertools.combinations(keys, 2)
        if cost.min_motion(pitch.sixth_diminished(ni), pitch.sixth_diminished(nj)) == 2
    )
    assert cheap == [(0, 9), (2, 5), (2, 11), (4, 7), (5, 8), (8, 11)]
    assert all((dj - di) % 12 in (3, 9) for di, dj in cheap)


# --- @prp-msd and @prp-msd-fifths -----------------------------------------------------------------


@given(pitch_classes)
def test_minor_sixth_diminished_is_the_melodic_minor_plus_n_plus_8(n):
    melodic = frozenset((n + d) % 12 for d in (0, 2, 3, 5, 7, 9, 11))
    assert pitch.minor_sixth_diminished(n) == melodic | {(n + 8) % 12}


@given(pitch_classes)
def test_minor_sixth_diminished_is_the_octatonic_with_n_plus_6_raised_to_n_plus_7(n):
    octatonic = pitch.octatonic(n)
    assert pitch.minor_sixth_diminished(n) == (octatonic - {(n + 6) % 12}) | {(n + 7) % 12}


@given(pitch_classes)
def test_lowering_the_third_moves_its_fifths_coordinate_five_places_into_the_gap(n):
    assert (fifths.phi(n + 3) - fifths.phi(n + 4)) % 12 == 5
    assert fifths.phi(n + 4) == (7 * n + 4) % 12
    assert fifths.phi(n + 3) == (7 * n + 9) % 12


@pytest.mark.parametrize("t", range(1, 12))
def test_minor_key_changes_cost_two_exactly_when_they_keep_the_diminished_seventh(t):
    a, b = pitch.minor_sixth_diminished(0), pitch.minor_sixth_diminished(t)
    keeps = pitch.diminished_seventh(11) <= b
    assert keeps == (t % 3 == 0)
    assert cost.min_motion(a, b) == (2 if keeps else 4)


def test_nine_of_the_28_minor_shape_pairs_at_a_spot_share_six_notes():
    keys = [n for _, n in shapes.sd_keys_at_spot(9, minor=True)]
    shared = [
        cost.shared_notes(pitch.minor_sixth_diminished(a), pitch.minor_sixth_diminished(b))
        for a, b in itertools.combinations(keys, 2)
    ]
    assert shared.count(6) == 9
    assert max(shared) == 6


# --- Afterword -----------------------------------------------------------------------------------


@given(pitch_classes)
def test_the_octatonic_is_two_diminished_sevenths_and_s_n_is_one_and_a_sixth_chord(n):
    assert pitch.octatonic(n) == pitch.diminished_seventh(n) | pitch.diminished_seventh(n + 2)
    assert pitch.sixth_diminished(n) == pitch.diminished_seventh(n + 2) | pitch.sixth_chord(n)
