"""Tests for ``fretboard.walk``: the walk round the circle, the seam, and sliding to a new root.

Rule: "One fretboard, every key", section "The seam, and why your hand drifts": moving up a fifth
and
up two shapes each time, the hand stays in place for four steps and drops exactly one fret at
the 2 -> 4 seam; after a full lap of five shapes the key has risen five fifths (one semitone
down) and the hand has moved down one fret. Also the planned chapter on sliding to a new root:
shape s of key r has its second low-E note at r + D_(s+1); reading that note as a root gives
shape 1 of key r + D_(s+1) (shape 5 gives the same key, D_6 = 12).

Keys are major roots n (the set P_n); the book's minor keys r are turned into sets with
``relative_major(r) = r + 3``. The slide moves the key by D_(s+1) however the key is named.

API under test:

- ``Stop(key, shape, anchor_fret)``: a ``NamedTuple``; ``key`` is a major root.
- ``walk(n, shape, steps) -> list[Stop]``: ``steps + 1`` stops. Each step is key + 7 semitones
  and shape + 2 wrapping 5 -> 1. The first fret is ``shapes.anchor_fret(n, shape)``; each next
  fret is the previous plus the change in anchor pitch (0 or -1), never wrapped into 1..12.
- ``slide_new_key(n, shape) -> int``: ``(n + D_(shape+1)) mod 12`` with ``D_6 = 12``.
"""

import itertools

from hypothesis import given
from hypothesis import strategies as st

from fretboard import cost, shapes, tuning, walk
from fretboard.pitch import relative_major, relative_minor

D = (0, 3, 5, 7, 10)
pitch_classes = st.integers(0, 11)
shape_numbers = st.integers(1, 5)


def next_shape(s):
    """Up two shapes, wrapping 5 to 1: 1 -> 3 -> 5 -> 2 -> 4 -> 1."""
    return (s + 1) % 5 + 1


# --- The walk table from the book ----------------------------------------------------------------


def test_walk_from_a_minor_shape_1_matches_the_book_table():
    # key A E B F# C# G# Eb; shape 1 3 5 2 4 1 3; anchor fret 5 5 5 5 4 4 4.
    stops = walk.walk(relative_major(9), 1, 6)
    assert [(relative_minor(k), s, f) for k, s, f in stops] == [
        (9, 1, 5),
        (4, 3, 5),
        (11, 5, 5),
        (6, 2, 5),
        (1, 4, 4),
        (8, 1, 4),
        (3, 3, 4),
    ]


def test_walk_stops_are_stop_tuples():
    first = walk.walk(relative_major(9), 1, 1)[0]
    assert isinstance(first, walk.Stop)
    assert (first.key, first.shape, first.anchor_fret) == (relative_major(9), 1, 5)


def test_walk_with_zero_steps_is_the_start():
    n = relative_major(9)
    assert [tuple(s) for s in walk.walk(n, 3, 0)] == [(n, 3, shapes.anchor_fret(n, 3))]


def test_the_shape_cycle_is_1_3_5_2_4():
    shapes_seen = [s.shape for s in walk.walk(0, 1, 5)]
    assert shapes_seen == [1, 3, 5, 2, 4, 1]


# --- Proposition (the seam): four steps stay, one drops, a lap drops one fret --------------------


@given(pitch_classes, shape_numbers, st.integers(0, 30))
def test_each_step_is_a_fifth_up_two_shapes_up(key, shape, steps):
    stops = walk.walk(key, shape, steps)
    assert len(stops) == steps + 1
    assert (stops[0].key, stops[0].shape) == (key, shape)
    for a, b in itertools.pairwise(stops):
        assert b.key == (a.key + 7) % 12
        assert b.shape == next_shape(a.shape)


@given(pitch_classes, shape_numbers, st.integers(1, 30))
def test_the_hand_stays_or_drops_one_fret_and_drops_only_at_the_2_to_4_seam(key, shape, steps):
    stops = walk.walk(key, shape, steps)
    for a, b in itertools.pairwise(stops):
        drop = a.anchor_fret - b.anchor_fret
        assert drop == (1 if a.shape == 2 else 0)


@given(pitch_classes, shape_numbers, st.integers(0, 30))
def test_the_anchor_fret_always_matches_the_anchor_pitch(key, shape, steps):
    # Low E is 4, so fret f sounds 4 + f (mod 12), whatever the unwrapped fret is.
    for stop in walk.walk(key, shape, steps):
        assert (4 + stop.anchor_fret) % 12 == shapes.anchor_pitch(stop.key, stop.shape)


@given(pitch_classes, shape_numbers, st.integers(0, 5))
def test_after_a_full_lap_the_key_is_a_semitone_down_and_the_hand_a_fret_down(key, shape, laps):
    stops = walk.walk(key, shape, 5 * laps)
    last, first = stops[-1], stops[0]
    assert last.shape == first.shape
    assert last.key == (first.key - laps) % 12  # five fifths = 35 = -1 semitone per lap
    assert last.anchor_fret == first.anchor_fret - laps


@given(pitch_classes, shape_numbers, st.integers(0, 20))
def test_four_steps_in_five_stay_and_one_drops(key, shape, start):
    stops = walk.walk(key, shape, start + 5)[start:]
    drops = [a.anchor_fret - b.anchor_fret for a, b in itertools.pairwise(stops)]
    assert sorted(drops) == [0, 0, 0, 0, 1]


def test_c_sharp_minor_cannot_be_played_at_the_a_anchor():
    keys_at_a = [n for _, n in shapes.shapes_at_spot(9)]
    assert relative_major(1) not in keys_at_a  # C# minor does not contain A


# --- Sliding to a new root -----------------------------------------------------------------------


def test_slide_from_a_minor_matches_the_issue_table():
    # Shapes 1..5 -> C, D, E, G, A: up 3, 5, 7, 10, 12 semitones.
    new = [walk.slide_new_key(relative_major(9), s) for s in range(1, 6)]
    assert [relative_minor(n) for n in new] == [0, 2, 4, 7, 9]


@given(pitch_classes, shape_numbers)
def test_slide_key_is_key_plus_next_degree(key, shape):
    next_degree = D[shape] if shape < 5 else 12
    assert walk.slide_new_key(key, shape) == (key + next_degree) % 12


@given(pitch_classes)
def test_sliding_from_shape_5_stays_in_the_same_key(key):
    assert walk.slide_new_key(key, 5) == key


@given(pitch_classes, shape_numbers, st.sampled_from(["standard", "all-fourths"]))
def test_the_second_low_e_note_is_the_anchor_of_shape_1_of_the_new_key(key, shape, name):
    # Shape 1 is anchored on the minor home note, relative_minor(new_key).
    tun = tuning.tuning(name)
    new_key = walk.slide_new_key(key, shape)
    second = shapes.shape_positions(key, shape, tun)[1]
    assert second[0] == 0
    note = tuning.note_at(tun, 0, second[1])
    assert note == shapes.anchor_pitch(new_key, 1) == relative_minor(new_key)
    assert (second[1] - shapes.anchor_fret(new_key, 1)) % 12 == 0


def test_a_minor_shape_3_slides_to_e_minor_shape_1_at_the_12th_fret():
    std = tuning.tuning("standard")
    a3 = shapes.shape_positions(relative_major(9), 3, std)
    e1 = shapes.shape_positions(relative_major(4), 1, std)
    assert walk.slide_new_key(relative_major(9), 3) == relative_major(4)
    assert a3[:2] == [(0, 10), (0, 12)]  # D then E on the low E string
    assert e1[0] == (0, 12)
    overlap = set(a3) & set(e1)
    assert (0, 12) in overlap
    assert len(overlap) >= 4


def test_the_fifth_slide_is_the_cheapest_a_to_e_changes_only_c_to_b():
    new_key = walk.slide_new_key(relative_major(9), 3)
    assert relative_minor(new_key) == 4
    assert cost.note_changes(relative_major(9), 1) == frozenset({(0, 11)})
