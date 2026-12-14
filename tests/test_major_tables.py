"""Tests for the tables, figures and note spellings of part 2 (the major scale and its modes).

Rule: the propositions in ``tests/test_major_scale.py`` and ``tests/test_major_shapes.py``.
Each table here prints facts those tests prove (P2 the cost of a key change, P3 the key
signatures, P4 and P5 the modes, P7 the seven keys at one spot, P9 the seam), so these tests
pin the printed rows. Spelling follows P3: the key with k sharps or flats spells each note with
the letter whose natural the signature alters, so every key uses each letter once.
"""

import xml.etree.ElementTree as ET

import pytest

from fretboard import figures, pitch, tables

# --- Spelling (P3) ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("x", "k", "name"),
    [(6, 1, "F♯"), (6, 6, "F♯"), (6, -6, "G♭"), (11, -7, "C♭"), (5, 7, "E♯"),
     (1, -5, "D♭"), (1, 2, "C♯"), (0, 0, "C"), (10, -2, "B♭"), (4, -7, "F♭")],
)  # fmt: skip
def test_spell_names_a_note_by_the_key_signature(x, k, name):
    assert figures.spell(x, k) == name


def test_spell_refuses_a_note_outside_the_key():
    with pytest.raises(ValueError, match=r".+"):
        figures.spell(1, 0)  # C sharp is not in C major


def test_spelling_a_key_uses_each_letter_once():
    for k in range(-7, 8):
        root = (7 * k) % 12
        letters = [figures.spell(x, k)[0] for x in pitch.major_scale(root)]
        assert sorted(letters) == sorted("ABCDEFG"), k


def test_key_names_from_seven_flats_to_seven_sharps():
    majors = [figures.key_name(k) for k in range(-7, 8)]
    assert majors == [
        "C♭", "G♭", "D♭", "A♭", "E♭", "B♭", "F", "C", "G", "D", "A", "E", "B", "F♯", "C♯",
    ]  # fmt: skip


# --- P2: the cost table ----------------------------------------------------------------------


def test_major_cost_table_rows():
    assert tables.major_cost().splitlines() == [
        "| $k$ | interval | from $M_0$ | key | shared | changed | motion |",
        "|--:|:--|:--|:--|:-:|:-:|:-:|",
        "| $0$ | unison | $M_0$ | C | 7 | 0 | 0 |",
        "| $\\pm1$ | up a fifth / up a fourth | $M_7 / M_5$ | G / F | 6 | 1 | 1 |",
        "| $\\pm2$ | up / down a whole step | $M_2 / M_{10}$ | D / B♭ | 5 | 2 | 2 |",
        "| $\\pm3$ | down / up a minor third | $M_9 / M_3$ | A / E♭ | 4 | 3 | 3 |",
        "| $\\pm4$ | up / down a major third | $M_4 / M_8$ | E / A♭ | 3 | 4 | 4 |",
        "| $\\pm5$ | down / up a semitone | $M_{11} / M_1$ | B / D♭ | 2 | 5 | 5 |",
        "| $6$ | a tritone | $M_6$ | F♯ / G♭ | 2 | 5 | 6 |",
    ]


# --- P3: key signatures ----------------------------------------------------------------------


def test_key_signature_table_rows():
    rows = tables.key_signatures().splitlines()
    assert rows[0] == "| $k$ | major | minor | sharps or flats |"
    assert len(rows) == 2 + 15
    assert rows[2] == "| $-7$ | C♭ | A♭ | B♭ E♭ A♭ D♭ G♭ C♭ F♭ |"
    assert rows[9] == "| $0$ | C | A | none |"
    assert rows[12] == "| $+3$ | A | F♯ | F♯ C♯ G♯ |"
    assert rows[-1] == "| $+7$ | C♯ | A♯ | F♯ C♯ G♯ D♯ A♯ E♯ B♯ |"


# --- P4 and P5: modes ------------------------------------------------------------------------


def test_modes_of_c_major_table_reads_the_window_left_to_right():
    rows = tables.modes_of().splitlines()
    assert rows[0] == "| mode | home | degree | place | steps above home |"
    assert rows[2:] == [
        "| Lydian | F | 4 | $-1$ | 0 2 4 6 7 9 11 |",
        "| Ionian | C | 1 | $0$ | 0 2 4 5 7 9 11 |",
        "| Mixolydian | G | 5 | $1$ | 0 2 4 5 7 9 10 |",
        "| Dorian | D | 2 | $2$ | 0 2 3 5 7 9 10 |",
        "| Aeolian | A | 6 | $3$ | 0 2 3 5 7 8 10 |",
        "| Phrygian | E | 3 | $4$ | 0 1 3 5 7 8 10 |",
        "| Locrian | B | 7 | $5$ | 0 1 3 5 6 8 10 |",
    ]


def test_modes_on_c_table_lowers_one_note_per_row():
    rows = tables.modes_on().splitlines()
    assert rows[0] == "| mode on C | set | major key | notes | lowered |"
    assert rows[2:] == [
        "| Lydian | $M_7$ | G | C D E F♯ G A B | |",
        "| Ionian | $M_0$ | C | C D E F G A B | ♯4 $\\to$ 4 |",
        "| Mixolydian | $M_5$ | F | C D E F G A B♭ | 7 $\\to$ ♭7 |",
        "| Dorian | $M_{10}$ | B♭ | C D E♭ F G A B♭ | 3 $\\to$ ♭3 |",
        "| Aeolian | $M_3$ | E♭ | C D E♭ F G A♭ B♭ | 6 $\\to$ ♭6 |",
        "| Phrygian | $M_8$ | A♭ | C D♭ E♭ F G A♭ B♭ | 2 $\\to$ ♭2 |",
        "| Locrian | $M_1$ | D♭ | C D♭ E♭ F G♭ A♭ B♭ | 5 $\\to$ ♭5 |",
    ]


def test_modes_on_needs_a_natural_home():
    with pytest.raises(ValueError, match=r".+"):
        tables.modes_on(1)


# --- P7: the seven keys at one spot ----------------------------------------------------------


def test_major_spot_table_at_the_c_anchor():
    rows = tables.major_spot().splitlines()
    assert rows[0] == "| shape | set | major key | mode from C | place $c_d$ | $k$ from shape 1 |"
    assert rows[2:] == [
        "| 7 | $M_1$ | D♭ | Locrian | $5$ | $-5$ |",
        "| 3 | $M_8$ | A♭ | Phrygian | $4$ | $-4$ |",
        "| 6 | $M_3$ | E♭ | Aeolian | $3$ | $-3$ |",
        "| 2 | $M_{10}$ | B♭ | Dorian | $2$ | $-2$ |",
        "| 5 | $M_5$ | F | Mixolydian | $1$ | $-1$ |",
        "| 1 | $M_0$ | C | Ionian | $0$ | $0$ |",
        "| 4 | $M_7$ | G | Lydian | $-1$ | $+1$ |",
    ]


def test_major_key_change_matrix_is_seven_by_seven_with_the_tritone_marked():
    rows = tables.major_key_change_matrix().splitlines()
    assert len(rows) == 2 + 7
    assert rows[2] == "| **1** | $\\cdot$ | $-2$ | $-4$ | $+1$ | $-1$ | $-3$ | $-5$ |"
    assert rows[5] == "| **4** | $-1$ | $-3$ | $-5$ | $\\cdot$ | $-2$ | $-4$ | **$-6$** |"
    assert rows[8].endswith("| **$+6$** | $+4$ | $+2$ | $\\cdot$ |")
    assert all(len(row) <= 72 for row in rows)


# --- P9: the seam ----------------------------------------------------------------------------


def test_major_circle_walk_table_rises_one_fret_at_4_to_7():
    rows = tables.major_circle_walk().splitlines()
    assert rows == [
        "| set | $M_0$ | $M_7$ | $M_2$ | $M_9$ | $M_4$ | $M_{11}$ | $M_6$ | $M_1$ |",
        "|:--|" + ":-:|" * 8,
        "| major key | C | G | D | A | E | B | F♯ | C♯ |",
        "| shape | 1 | 4 | 7 | 3 | 6 | 2 | 5 | 1 |",
        "| anchor fret | 8 | 8 | **9** | 9 | 9 | 9 | 9 | 9 |",
    ]


@pytest.mark.parametrize(
    "make",
    [
        tables.major_cost,
        tables.key_signatures,
        tables.modes_of,
        tables.modes_on,
        tables.major_spot,
        tables.major_circle_walk,
    ],
    ids=lambda f: f.__name__,
)
def test_part_2_tables_keep_natural_width_in_the_pdf(make):
    # Pipe-table rows over 72 columns make Pandoc wrap the cells.
    assert all(len(row) <= 72 for row in make().splitlines())


# --- Figures ---------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "make",
    [figures.major_circle, figures.major_move, figures.major_box, figures.major_chain],
    ids=lambda f: f.__name__,
)
def test_part_2_figure_is_well_formed_svg(make):
    root = ET.fromstring(make())
    assert root.tag == "{http://www.w3.org/2000/svg}svg"
    assert root.get("viewBox")


def test_set_name_takes_the_letter_of_the_scale():
    assert figures.set_name(11) == "P₁₁"
    assert figures.set_name(1, "M") == "M₁"


def test_the_circle_of_fifths_is_unchanged_by_the_shared_drawing_code():
    svg = figures.circle()
    assert svg.count("<circle ") == 13  # twelve notes and the guide circle
    assert 'stroke="#E8A33D" stroke-width="22"' in svg
