"""Tests for part 3, "Eight notes: the sixth-diminished scales", and the Afterword.

Rule: the stub paragraphs of chapters/sixth-diminished.qmd, diminished-square.qmd,
sixth-diminished-keys.qmd, minor-sixth-diminished.qmd and afterword.qmd, built on the major scale
of part 2 (M_n = n + {0, 2, 4, 5, 7, 9, 11}, a run of seven in fifths). Every scale fact below is
also checked against brute force over Z_12 written out in this file, so a wrong rule shows up as a
disagreement between the API and the arithmetic. Pitch classes are 0..11 with C = 0; phi(x) = 7x.

Propositions the tests enforce (names are the test-name stems):

- Definition, major sixth-diminished: S_n = M_n + {n + 8}, i.e. n + {0, 2, 4, 5, 7, 8, 9, 11}.
  C D E F G Ab A B for n = 0. Twelve different scales, eight notes each.
- Proposition "alternation": in order, the notes alternate between the sixth chord n + {0, 4, 7, 9}
  (C E G A) and the diminished seventh n + {11, 2, 5, 8} (B D F Ab); each note is in exactly one.
- Proposition "fifths coordinates": phi(S_n) = {7n - 1, ..., 7n + 5} + {7n + 8}: the seven-run of
  M_n plus one note, coordinate 7n + 8 (= 7n - 4). It is the middle of the five coordinates
  7n + {6..10} that the window leaves out, and 6 places from the window's centre 7n + 2 (the tritone
  of the second degree). It is not itself a run: the longest run in S_n is 7, not 8.
- Proposition "the diminished seventh is a square": D_x = x + {0, 3, 6, 9} is invariant under +3, so
  there are 3 different diminished sevenths and they partition Z_12; phi(D_x) = D_{phi(x)} is again
  a square. The diminished seventh inside S_n is D_{n+11}.
- Proposition "scales sharing a diminished seventh": each of the 3 chords lies inside exactly 4 of
  the 12 scales S_n, namely n, n + 3, n + 6, n + 9; no scale S_m with m not = n mod 3 contains it.
- Proposition "shared notes of a key change": the number of notes S_n and S_{n+t} share is
  (8, 4, 5, 6, 5, 6, 4, 6, 5, 6, 5, 4) for t = 0..11. In fifths (t = 7k mod 12):
  8, 6, 5, 6, 5, 4, 4 shared for |k| = 0..6. The rule
  "shared = size - |k|" of @prp-cost does NOT carry over (k = 2 shares 5, not 6, and k = 3 shares
  more than k = 2); the cheapest key changes by notes are t = 3, 5, 7, 9 (two notes change).
  Judgement call: by total semitone motion only t = 3 and 9 (the minor third, the square) cost 2;
  every other change costs 4, including one fifth (2 notes change but each by 2 semitones).
- Proposition "keys at one spot": the 8 scales S_n that contain a note p are n = p - d for the
  degrees d in (0, 2, 4, 5, 7, 8, 9, 11); their fifths coordinates are again a seven-run plus one.
  Moving from degree d_i to d_j is a key change of d_i - d_j semitones.
- Definition, minor sixth-diminished: m_n = n + {0, 2, 3, 5, 7, 8, 9, 11} = minor sixth chord
  n + {0, 3, 7, 9} (Cm6) + the same diminished seventh D_{n+11}; alternation as for S_n. It differs
  from S_n in one note (n + 3 for n + 4). Relative to the natural minor on n (= M_{n+3}) it drops
  n + 10 and adds n + 9 and n + 11; it is the harmonic minor plus n + 9. Twenty-four different
  scales in all (12 major, 12 minor). Stub claim that turns out FALSE: it is not "the seven-run plus
  one" in fifths coordinates; its longest run is 5 (it contains P_{n+5} as that run).
- Proposition "afterword": the whole-tone scale has 2 transpositions and the octatonic (diminished)
  scale 3 (the harmonic minor, the sixth-diminished scales, M_n and P_n have 12); none of
  whole-tone, octatonic, harmonic minor is a run of neighbours in fifths coordinates, while P_n,
  M_n and the natural minor are; transposing by t moves phi of every scale by 7t.

API the implementer should provide (``n``, ``x`` are pitch classes 0..11):

``fretboard.pitch``
- ``sixth_diminished(n) -> frozenset[int]``: S_n = ``major_scale(n) | {(n + 8) % 12}``.
- ``sixth_diminished_notes(n) -> tuple[int, ...]``: the eight notes of S_n in scale order from n.
- ``sixth_chord(n) -> frozenset[int]``: n + {0, 4, 7, 9}.
- ``diminished_seventh(x) -> frozenset[int]``: D_x = x + {0, 3, 6, 9} (any of its notes names it).
- ``minor_sixth_diminished(n)``, ``minor_sixth_diminished_notes(n)``, ``minor_sixth_chord(n)``
  (n + {0, 3, 7, 9}): the minor versions, same types as above.
- ``whole_tone(n)`` = n + {0, 2, ..., 10}; ``octatonic(n)`` = n + {0, 2, 3, 5, 6, 8, 9, 11}
  (whole step first; the half-step-first scale is ``octatonic(n + 1)``);
  ``harmonic_minor(n)`` = n + {0, 2, 3, 5, 7, 8, 11}: all ``frozenset[int]``.

``fretboard.fifths``
- ``longest_run(notes) -> int``: the length of the longest block of neighbouring coordinates
  (cyclic, mod 12) in ``phi_set(notes)``. A scale is a run of neighbours iff
  ``longest_run(scale) == len(scale)``.

``fretboard.shapes``
- ``sd_keys_at_spot(anchor, *, minor=False) -> list[tuple[int, int]]``: pairs (degree d, key n) for
  the eight scales containing the anchor note, degrees ascending, n = (anchor - d) % 12; the
  degrees are (0, 2, 4, 5, 7, 8, 9, 11), or (0, 2, 3, 5, 7, 8, 9, 11) with ``minor=True``.

Existing ``cost.shared_notes`` and ``cost.min_motion`` are reused unchanged.
"""

import itertools

import pytest
from hypothesis import given
from hypothesis import strategies as st

pytestmark = pytest.mark.xfail(strict=True, reason="awaiting implementation")

pitch_classes = st.integers(0, 11)
semitones = st.integers(0, 11)
fifths_moves = st.integers(-6, 6)

MAJOR = (0, 2, 4, 5, 7, 9, 11)
SIXTH_DIM = (0, 2, 4, 5, 7, 8, 9, 11)
MINOR_SIXTH_DIM = (0, 2, 3, 5, 7, 8, 9, 11)
HARMONIC_MINOR = (0, 2, 3, 5, 7, 8, 11)
WHOLE_TONE = (0, 2, 4, 6, 8, 10)
OCTATONIC = (0, 2, 3, 5, 6, 8, 9, 11)
PENTATONIC = (0, 2, 4, 7, 9)

SHARED_BY_SEMITONES = (8, 4, 5, 6, 5, 6, 4, 6, 5, 6, 5, 4)
MINOR_SHARED_BY_SEMITONES = (8, 4, 5, 6, 5, 5, 6, 5, 5, 6, 5, 4)
SHARED_BY_ABS_FIFTHS = {0: 8, 1: 6, 2: 5, 3: 6, 4: 5, 5: 4, 6: 4}


def _scale(steps, n):
    return frozenset((n + d) % 12 for d in steps)


def _phi_set(notes):
    return frozenset(7 * x % 12 for x in notes)


def _longest_run(coords):
    """Brute-force longest block of consecutive residues mod 12 inside ``coords``."""
    coords = set(coords)
    if len(coords) == 12:
        return 12
    best = 0
    for start in coords:
        length = 0
        while (start + length) % 12 in coords:
            length += 1
        best = max(best, length)
    return best


# --- Definition: S_n = M_n + {n + 8} -------------------------------------------------------------


@given(pitch_classes)
def test_sixth_diminished_is_the_major_scale_plus_n_plus_8(n):
    from fretboard import pitch

    assert pitch.sixth_diminished(n) == _scale(SIXTH_DIM, n)
    assert pitch.sixth_diminished(n) == pitch.major_scale(n) | {(n + 8) % 12}
    assert (n + 8) % 12 not in pitch.major_scale(n)


def test_c_sixth_diminished_is_c_d_e_f_g_ab_a_b():
    from fretboard import pitch

    assert pitch.sixth_diminished(0) == frozenset({0, 2, 4, 5, 7, 8, 9, 11})
    assert pitch.sixth_diminished_notes(0) == (0, 2, 4, 5, 7, 8, 9, 11)


@given(pitch_classes)
def test_sixth_diminished_has_eight_notes_and_its_root(n):
    from fretboard import pitch

    assert len(pitch.sixth_diminished(n)) == 8
    assert n in pitch.sixth_diminished(n)


def test_twelve_roots_give_twelve_different_sixth_diminished_scales():
    from fretboard import pitch

    assert len({pitch.sixth_diminished(n) for n in range(12)}) == 12


@given(pitch_classes)
def test_sixth_diminished_notes_are_in_scale_order_from_the_root(n):
    from fretboard import pitch

    notes = pitch.sixth_diminished_notes(n)
    assert notes == tuple((n + d) % 12 for d in SIXTH_DIM)
    assert frozenset(notes) == pitch.sixth_diminished(n)
    assert [(b - a) % 12 for a, b in itertools.pairwise(notes)] == [2, 2, 1, 2, 1, 1, 2]


# --- Proposition "alternation": sixth chord and diminished seventh --------------------------------


def test_c6_is_c_e_g_a_and_b_d_f_ab_is_the_diminished_seventh():
    from fretboard import pitch

    assert pitch.sixth_chord(0) == frozenset({0, 4, 7, 9})  # C E G A
    assert pitch.diminished_seventh(11) == frozenset({11, 2, 5, 8})  # B D F Ab


@given(pitch_classes)
def test_sixth_chord_is_n_plus_0_4_7_9(n):
    from fretboard import pitch

    assert pitch.sixth_chord(n) == _scale((0, 4, 7, 9), n)


@given(pitch_classes)
def test_sixth_diminished_notes_alternate_between_the_two_chords(n):
    from fretboard import pitch

    notes = pitch.sixth_diminished_notes(n)
    six, dim = pitch.sixth_chord(n), pitch.diminished_seventh((n + 11) % 12)
    assert dim == _scale((11, 2, 5, 8), n)
    assert all(note in six for note in notes[0::2])
    assert all(note in dim for note in notes[1::2])


@given(pitch_classes)
def test_each_note_of_sixth_diminished_is_in_exactly_one_of_the_two_chords(n):
    from fretboard import pitch

    six, dim = pitch.sixth_chord(n), pitch.diminished_seventh((n + 11) % 12)
    assert six & dim == frozenset()
    assert six | dim == pitch.sixth_diminished(n)
    for note in pitch.sixth_diminished(n):
        assert (note in six) != (note in dim)


# --- Proposition "fifths coordinates": the seven-run plus one -------------------------------------


@given(pitch_classes)
def test_phi_of_sixth_diminished_is_the_window_of_seven_plus_coordinate_7n_plus_8(n):
    from fretboard import fifths, pitch

    window = frozenset((7 * n + j) % 12 for j in range(-1, 6))
    expected = window | {(7 * n + 8) % 12}
    assert fifths.phi_set(pitch.sixth_diminished(n)) == expected
    assert fifths.phi_set(pitch.sixth_diminished(n)) == _phi_set(_scale(SIXTH_DIM, n))
    assert fifths.phi_set(pitch.major_scale(n)) == window
    assert fifths.phi((n + 8) % 12) == (7 * n + 8) % 12


def test_c_sixth_diminished_in_fifths_is_11_to_5_plus_8():
    from fretboard import fifths, pitch

    assert fifths.phi_set(pitch.sixth_diminished(0)) == frozenset({11, 0, 1, 2, 3, 4, 5, 8})
    # F C G D A E B are 11..5; the extra note Ab is 8 (not a neighbour of either end).
    assert [fifths.phi(x) for x in (5, 0, 7, 2, 9, 4, 11)] == [11, 0, 1, 2, 3, 4, 5]
    assert fifths.phi(8) == 8


@given(pitch_classes)
def test_the_added_note_is_the_middle_of_the_five_coordinates_the_window_leaves_out(n):
    from fretboard import fifths, pitch

    missing = {(7 * n + j) % 12 for j in range(6, 11)}
    assert missing == set(range(12)) - fifths.phi_set(pitch.major_scale(n))
    (extra,) = fifths.phi_set(pitch.sixth_diminished(n)) - fifths.phi_set(pitch.major_scale(n))
    assert extra == (7 * n + 8) % 12
    assert (extra - (7 * n + 6)) % 12 == 2  # the middle of the five absent coordinates 6..10
    assert (extra - (7 * n + 2)) % 12 == 6  # opposite the window centre, the second degree
    assert (extra - (7 * n + 5)) % 12 == 3  # three places past the sharp end of the window
    assert (7 * n - 1 - extra) % 12 == 3  # three places before the flat end


@given(pitch_classes)
def test_sixth_diminished_is_a_run_of_seven_but_not_of_eight(n):
    from fretboard import fifths, pitch

    assert fifths.longest_run(pitch.major_scale(n)) == 7 == len(pitch.major_scale(n))
    assert fifths.longest_run(pitch.sixth_diminished(n)) == 7
    assert len(pitch.sixth_diminished(n)) == 8
    assert _longest_run(_phi_set(pitch.sixth_diminished(n))) == 7


@given(pitch_classes, semitones)
def test_transposing_sixth_diminished_slides_its_fifths_coordinates_by_7t(n, t):
    from fretboard import fifths, pitch

    moved = frozenset((c + 7 * t) % 12 for c in fifths.phi_set(pitch.sixth_diminished(n)))
    assert fifths.phi_set(pitch.sixth_diminished((n + t) % 12)) == moved
    assert pitch.sixth_diminished((n + t) % 12) == frozenset(
        (x + t) % 12 for x in pitch.sixth_diminished(n)
    )


# --- Proposition "the diminished seventh is a square" --------------------------------------------


@given(pitch_classes)
def test_diminished_seventh_is_x_plus_0_3_6_9(x):
    from fretboard import pitch

    assert pitch.diminished_seventh(x) == _scale((0, 3, 6, 9), x)
    assert len(pitch.diminished_seventh(x)) == 4
    assert x in pitch.diminished_seventh(x)


@given(pitch_classes)
def test_diminished_seventh_is_invariant_under_plus_three(x):
    from fretboard import pitch

    chord = pitch.diminished_seventh(x)
    assert frozenset((y + 3) % 12 for y in chord) == chord
    assert pitch.diminished_seventh((x + 3) % 12) == chord


def test_there_are_only_three_different_diminished_sevenths():
    from fretboard import pitch

    assert len({pitch.diminished_seventh(x) for x in range(12)}) == 3


def test_the_three_diminished_sevenths_partition_the_twelve_pitch_classes():
    from fretboard import pitch

    chords = {pitch.diminished_seventh(x) for x in range(12)}
    assert sorted(x for chord in chords for x in chord) == list(range(12))
    assert all(a.isdisjoint(b) for a, b in itertools.combinations(chords, 2))


@given(pitch_classes)
def test_two_notes_share_a_diminished_seventh_iff_they_agree_mod_three(x):
    from fretboard import pitch

    for y in range(12):
        assert (y in pitch.diminished_seventh(x)) == ((y - x) % 3 == 0)


@given(pitch_classes)
def test_diminished_seventh_is_also_a_square_in_fifths_coordinates(x):
    from fretboard import fifths, pitch

    image = fifths.phi_set(pitch.diminished_seventh(x))
    assert image == pitch.diminished_seventh(fifths.phi(x))
    assert image == _scale((0, 3, 6, 9), 7 * x % 12)
    assert frozenset((c + 3) % 12 for c in image) == image


def test_b_diminished_seventh_in_fifths_is_a_square_at_5_8_11_2():
    from fretboard import fifths, pitch

    assert fifths.phi_set(pitch.diminished_seventh(11)) == frozenset({5, 8, 11, 2})


# --- Proposition "scales sharing a diminished seventh" -------------------------------------------


@pytest.mark.parametrize("x", [0, 1, 2])
def test_each_diminished_seventh_lies_in_exactly_four_sixth_diminished_scales(x):
    from fretboard import pitch

    chord = pitch.diminished_seventh(x)
    holders = sorted(n for n in range(12) if chord <= pitch.sixth_diminished(n))
    assert len(holders) == 4
    assert holders == sorted((n0 + 3 * j) % 12 for n0 in holders[:1] for j in range(4))
    assert {(n + 2) % 3 for n in holders} == {
        x
    }  # the chord inside S_n is D_{n+11}, n+11 = n+2 mod 3


@given(pitch_classes)
def test_the_diminished_seventh_of_s_n_is_shared_exactly_with_n_plus_a_multiple_of_three(n):
    from fretboard import pitch

    chord = pitch.diminished_seventh((n + 11) % 12)
    for t in range(12):
        inside = chord <= pitch.sixth_diminished((n + t) % 12)
        assert inside == (t % 3 == 0)


@given(pitch_classes)
def test_scales_sharing_a_diminished_seventh_share_four_or_six_notes(n):
    from fretboard import cost, pitch

    s = pitch.sixth_diminished
    assert cost.shared_notes(s(n), s((n + 3) % 12)) == 6
    assert cost.shared_notes(s(n), s((n + 9) % 12)) == 6
    assert cost.shared_notes(s(n), s((n + 6) % 12)) == 4
    assert s(n) & s((n + 6) % 12) == pitch.diminished_seventh((n + 11) % 12)


# --- Proposition "shared notes of a key change" --------------------------------------------------


@given(pitch_classes, semitones)
def test_sixth_diminished_scales_t_semitones_apart_share_the_tabulated_notes(n, t):
    from fretboard import cost, pitch

    a, b = pitch.sixth_diminished(n), pitch.sixth_diminished((n + t) % 12)
    assert cost.shared_notes(a, b) == SHARED_BY_SEMITONES[t]
    assert SHARED_BY_SEMITONES[t] == len(_scale(SIXTH_DIM, n) & _scale(SIXTH_DIM, n + t))


@given(pitch_classes, fifths_moves)
def test_sixth_diminished_scales_k_fifths_apart_share_the_tabulated_notes(n, k):
    from fretboard import cost, fifths, pitch

    n2 = pitch.transpose(n, fifths.semitones_for_fifths(k))
    shared = cost.shared_notes(pitch.sixth_diminished(n), pitch.sixth_diminished(n2))
    assert shared == SHARED_BY_ABS_FIFTHS[abs(k)]


def test_the_five_notes_rule_of_prp_cost_does_not_carry_over_to_eight_notes():
    from fretboard import cost, fifths, pitch

    def shared(k):
        n2 = pitch.transpose(0, fifths.semitones_for_fifths(k))
        return cost.shared_notes(pitch.sixth_diminished(0), pitch.sixth_diminished(n2))

    assert [shared(k) for k in range(7)] == [8, 6, 5, 6, 5, 4, 4]
    assert shared(2) != 8 - 2  # the window rule "size - |k|" would give 6
    assert shared(3) > shared(2)  # not monotone in |k|
    assert shared(6) != 8 - 6


@given(pitch_classes, st.integers(1, 11))
def test_a_key_change_of_sixth_diminished_changes_at_least_two_notes(n, t):
    from fretboard import cost, pitch

    shared = cost.shared_notes(pitch.sixth_diminished(n), pitch.sixth_diminished((n + t) % 12))
    assert shared <= 6
    assert (shared == 6) == (t in (3, 5, 7, 9))  # i.e. k = +-1 or +-3 fifths: two notes change


@pytest.mark.parametrize("t", range(1, 12))
def test_min_motion_of_a_key_change_is_two_for_the_minor_third_and_four_otherwise(t):
    from fretboard import cost, pitch

    motion = cost.min_motion(pitch.sixth_diminished(0), pitch.sixth_diminished(t))
    assert motion == (2 if t in (3, 9) else 4)


def test_one_fifth_changes_two_notes_f_and_ab_become_f_sharp_and_e_flat():
    from fretboard import pitch

    old, new = pitch.sixth_diminished(0), pitch.sixth_diminished(7)  # C -> G
    assert old - new == frozenset({5, 8})  # F, Ab
    assert new - old == frozenset({6, 3})  # F#, Eb


def test_a_minor_third_up_keeps_the_diminished_seventh_and_moves_two_notes_a_semitone():
    from fretboard import pitch

    old, new = pitch.sixth_diminished(0), pitch.sixth_diminished(3)  # C -> Eb
    assert pitch.diminished_seventh(11) <= old
    assert pitch.diminished_seventh(11) <= new
    assert old - new == frozenset({4, 9})  # E, A
    assert new - old == frozenset({3, 10})  # Eb, Bb: E down to Eb, A up to Bb


# --- Proposition "keys at one spot" --------------------------------------------------------------


@given(pitch_classes)
def test_eight_sixth_diminished_keys_contain_each_note(p):
    from fretboard import pitch, shapes

    pairs = shapes.sd_keys_at_spot(p)
    assert [d for d, _ in pairs] == list(SIXTH_DIM)
    assert [n for _, n in pairs] == [(p - d) % 12 for d in SIXTH_DIM]
    assert len({n for _, n in pairs}) == 8
    assert {n for _, n in pairs} == {n for n in range(12) if p in _scale(SIXTH_DIM, n)}
    for _, n in pairs:
        assert p in pitch.sixth_diminished(n)


@given(pitch_classes)
def test_the_keys_at_a_spot_are_a_seven_run_plus_one_in_fifths_coordinates(p):
    from fretboard import fifths, shapes

    keys = [n for _, n in shapes.sd_keys_at_spot(p)]
    assert len(fifths.phi_set(keys)) == 8
    assert fifths.longest_run(keys) == 7
    assert _longest_run(_phi_set(keys)) == 7


@given(pitch_classes, st.integers(0, 7), st.integers(0, 7))
def test_moving_between_two_shapes_at_a_spot_shifts_the_key_by_d_i_minus_d_j(p, i, j):
    from fretboard import cost, pitch, shapes

    (di, ni), (dj, nj) = shapes.sd_keys_at_spot(p)[i], shapes.sd_keys_at_spot(p)[j]
    assert (nj - ni) % 12 == (di - dj) % 12
    shared = cost.shared_notes(pitch.sixth_diminished(ni), pitch.sixth_diminished(nj))
    assert shared == SHARED_BY_SEMITONES[(di - dj) % 12]


@given(pitch_classes)
def test_twelve_of_the_28_pairs_of_keys_at_a_spot_share_six_notes_and_none_more(p):
    from fretboard import cost, pitch, shapes

    keys = [n for _, n in shapes.sd_keys_at_spot(p)]
    shared = [
        cost.shared_notes(pitch.sixth_diminished(a), pitch.sixth_diminished(b))
        for a, b in itertools.combinations(keys, 2)
    ]
    assert len(shared) == 28
    assert max(shared) == 6
    assert shared.count(6) == 12  # degree pairs (0,5) (0,7) (0,9) (2,5) (2,7) (2,9) (2,11) ...


# --- Definition and propositions: the minor sixth-diminished scale -------------------------------


@given(pitch_classes)
def test_minor_sixth_diminished_is_n_plus_0_2_3_5_7_8_9_11(n):
    from fretboard import pitch

    assert pitch.minor_sixth_diminished(n) == _scale(MINOR_SIXTH_DIM, n)
    assert pitch.minor_sixth_diminished_notes(n) == tuple((n + d) % 12 for d in MINOR_SIXTH_DIM)
    assert len(pitch.minor_sixth_diminished(n)) == 8


def test_c_minor_sixth_diminished_is_c_d_eb_f_g_ab_a_b():
    from fretboard import pitch

    assert pitch.minor_sixth_diminished(0) == frozenset({0, 2, 3, 5, 7, 8, 9, 11})
    assert pitch.minor_sixth_chord(0) == frozenset({0, 3, 7, 9})  # Cm6: C Eb G A


@given(pitch_classes)
def test_minor_sixth_diminished_alternates_minor_sixth_chord_and_diminished_seventh(n):
    from fretboard import pitch

    notes = pitch.minor_sixth_diminished_notes(n)
    six, dim = pitch.minor_sixth_chord(n), pitch.diminished_seventh((n + 11) % 12)
    assert six == _scale((0, 3, 7, 9), n)
    assert all(note in six for note in notes[0::2])
    assert all(note in dim for note in notes[1::2])
    assert six & dim == frozenset()
    assert six | dim == pitch.minor_sixth_diminished(n)


@given(pitch_classes)
def test_minor_and_major_sixth_diminished_differ_in_one_note_the_third(n):
    from fretboard import pitch

    major, minor = pitch.sixth_diminished(n), pitch.minor_sixth_diminished(n)
    assert major - minor == frozenset({(n + 4) % 12})
    assert minor - major == frozenset({(n + 3) % 12})
    assert len(major & minor) == 7
    assert pitch.diminished_seventh((n + 11) % 12) <= major & minor  # same diminished seventh


def test_there_are_twenty_four_different_sixth_diminished_scales_twelve_each():
    from fretboard import pitch

    scales = {pitch.sixth_diminished(n) for n in range(12)}
    scales |= {pitch.minor_sixth_diminished(n) for n in range(12)}
    assert len(scales) == 24


@given(pitch_classes)
def test_minor_sixth_diminished_against_the_natural_minor_and_the_harmonic_minor(n):
    from fretboard import pitch

    natural = pitch.major_scale((n + 3) % 12)  # natural minor on n is the major scale on n + 3
    minor = pitch.minor_sixth_diminished(n)
    assert len(minor & natural) == 6
    assert minor - natural == frozenset({(n + 9) % 12, (n + 11) % 12})
    assert natural - minor == frozenset({(n + 10) % 12})
    assert minor == pitch.harmonic_minor(n) | {(n + 9) % 12}
    assert pitch.harmonic_minor(n) == _scale(HARMONIC_MINOR, n)


@given(pitch_classes)
def test_phi_of_minor_sixth_diminished_is_not_a_seven_run_plus_one(n):
    from fretboard import fifths, pitch

    scale = pitch.minor_sixth_diminished(n)
    expected = frozenset((7 * n + j) % 12 for j in (0, 1, 2, 3, 5, 8, 9, 11))
    assert fifths.phi_set(scale) == expected
    assert fifths.longest_run(scale) == 5
    assert _longest_run(_phi_set(scale)) == 5
    # The five-run is the window of P_{n+5} = n + {5, 7, 9, 0, 2}, which sits inside the scale.
    assert pitch.pentatonic((n + 5) % 12) <= scale
    window = frozenset((7 * n + j) % 12 for j in (11, 0, 1, 2, 3))
    assert window == fifths.phi_set(pitch.pentatonic((n + 5) % 12))


@given(pitch_classes, semitones)
def test_minor_sixth_diminished_scales_t_semitones_apart_share_the_tabulated_notes(n, t):
    from fretboard import cost, pitch

    a, b = pitch.minor_sixth_diminished(n), pitch.minor_sixth_diminished((n + t) % 12)
    assert cost.shared_notes(a, b) == MINOR_SHARED_BY_SEMITONES[t]
    assert MINOR_SHARED_BY_SEMITONES[t] == len(
        _scale(MINOR_SIXTH_DIM, n) & _scale(MINOR_SIXTH_DIM, n + t)
    )


@given(pitch_classes)
def test_eight_minor_sixth_diminished_keys_contain_each_note(p):
    from fretboard import pitch, shapes

    pairs = shapes.sd_keys_at_spot(p, minor=True)
    assert [d for d, _ in pairs] == list(MINOR_SIXTH_DIM)
    assert [n for _, n in pairs] == [(p - d) % 12 for d in MINOR_SIXTH_DIM]
    assert len({n for _, n in pairs}) == 8
    for _, n in pairs:
        assert p in pitch.minor_sixth_diminished(n)


# --- Afterword -----------------------------------------------------------------------------------


@given(pitch_classes)
def test_whole_tone_scale_is_n_plus_the_even_steps_and_has_six_notes(n):
    from fretboard import pitch

    assert pitch.whole_tone(n) == _scale(WHOLE_TONE, n)
    assert len(pitch.whole_tone(n)) == 6


def test_whole_tone_has_two_different_transpositions():
    from fretboard import pitch

    assert len({pitch.whole_tone(n) for n in range(12)}) == 2
    assert [t for t in range(12) if pitch.whole_tone(t) == pitch.whole_tone(0)] == [
        0,
        2,
        4,
        6,
        8,
        10,
    ]


@given(pitch_classes)
def test_octatonic_scale_is_n_plus_whole_half_steps_and_has_eight_notes(n):
    from fretboard import pitch

    assert pitch.octatonic(n) == _scale(OCTATONIC, n)
    assert len(pitch.octatonic(n)) == 8
    assert pitch.octatonic(n) == pitch.diminished_seventh(n) | pitch.diminished_seventh(
        (n + 2) % 12
    )


def test_octatonic_scale_has_three_different_transpositions():
    from fretboard import pitch

    assert len({pitch.octatonic(n) for n in range(12)}) == 3
    assert [t for t in range(12) if pitch.octatonic(t) == pitch.octatonic(0)] == [0, 3, 6, 9]


def test_the_half_step_first_octatonic_is_the_whole_step_first_one_a_semitone_up():
    from fretboard import pitch

    assert pitch.octatonic(1) == _scale((0, 1, 3, 4, 6, 7, 9, 10), 0)


def test_the_other_scales_of_the_book_have_twelve_transpositions():
    from fretboard import pitch

    families = {
        "pentatonic": pitch.pentatonic,
        "major": pitch.major_scale,
        "harmonic minor": pitch.harmonic_minor,
        "sixth-diminished": pitch.sixth_diminished,
        "minor sixth-diminished": pitch.minor_sixth_diminished,
    }
    for name, scale in families.items():
        assert len({scale(n) for n in range(12)}) == 12, name


@given(pitch_classes)
def test_whole_tone_octatonic_and_harmonic_minor_are_not_runs_of_neighbouring_fifths(n):
    from fretboard import fifths, pitch

    for scale, longest in (
        (pitch.whole_tone(n), 1),
        (pitch.octatonic(n), 2),
        (pitch.harmonic_minor(n), 4),
    ):
        assert fifths.longest_run(scale) == longest
        assert _longest_run(_phi_set(scale)) == longest
        assert fifths.longest_run(scale) < len(scale)


@given(pitch_classes)
def test_pentatonic_major_and_natural_minor_are_runs_of_neighbouring_fifths(n):
    from fretboard import fifths, pitch

    for scale in (pitch.pentatonic(n), pitch.major_scale(n), pitch.major_scale((n + 3) % 12)):
        assert fifths.longest_run(scale) == len(scale)
        assert _longest_run(_phi_set(scale)) == len(scale)


@given(pitch_classes)
def test_the_whole_tone_scale_is_the_same_set_in_fifths_coordinates(n):
    from fretboard import fifths, pitch

    # phi keeps the parity of x, so it maps each whole-tone scale to itself: no run, no slide.
    assert fifths.phi_set(pitch.whole_tone(n)) == pitch.whole_tone(n)


@given(pitch_classes, semitones)
def test_transposing_any_scale_of_the_book_slides_its_fifths_coordinates_by_7t(n, t):
    from fretboard import fifths, pitch

    for scale in (
        pitch.pentatonic,
        pitch.major_scale,
        pitch.harmonic_minor,
        pitch.minor_sixth_diminished,
        pitch.octatonic,
        pitch.whole_tone,
    ):
        moved = frozenset((c + 7 * t) % 12 for c in fifths.phi_set(scale(n)))
        assert fifths.phi_set(scale((n + t) % 12)) == moved


@given(pitch_classes)
def test_the_sixth_diminished_scale_is_the_seven_run_with_one_note_added_the_afterword_summary(n):
    from fretboard import fifths, pitch

    run = pitch.major_scale(n)
    assert fifths.longest_run(run) == len(run) == 7
    added = pitch.sixth_diminished(n) - run
    assert len(added) == 1
    assert fifths.longest_run(pitch.sixth_diminished(n) - added) == 7
    # ... and the pentatonic is the same run with one fewer note at each end (part 1).
    assert pitch.pentatonic(n) == run - {(n + 5) % 12, (n + 11) % 12}
