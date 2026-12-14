"""Smoke tests for ``fretboard.figures`` and ``fretboard.tables``: every figure is well-formed SVG.

These are not rule tests (the rules are in the other modules); they stop a broken figure from
reaching ``quarto render``.
"""

import xml.etree.ElementTree as ET

import pytest

from fretboard import figures, tables

FIGURES = [
    figures.overlay,
    figures.chain,
    figures.circle,
    figures.staircase,
    figures.moved_anchor,
    figures.standard_vs_all_fourths,
    figures.all_fourths_shapes,
    figures.all_fourths_neck,
    figures.sd_circles,
    figures.diminished_squares,
    figures.sd_position,
    figures.sd_moves,
]


@pytest.mark.parametrize("make", FIGURES, ids=lambda f: f.__name__)
def test_figure_is_well_formed_svg(make):
    root = ET.fromstring(make())
    assert root.tag == "{http://www.w3.org/2000/svg}svg"
    assert root.get("viewBox")


def test_tables_are_pipe_tables():
    matrix = tables.key_change_matrix().splitlines()
    assert len(matrix) == 7  # header, rule, five rows
    walk = tables.circle_walk().splitlines()
    assert walk[-1].endswith("| 5 | 5 | 5 | 5 | **4** | 4 | 4 |")


@pytest.mark.parametrize("minor", [False, True])
def test_part3_minor_figures_are_well_formed_svg(minor):
    for svg in (figures.sd_circles(minor=minor), figures.sd_position(minor=minor)):
        assert ET.fromstring(svg).tag == "{http://www.w3.org/2000/svg}svg"


@pytest.mark.parametrize("minor", [False, True])
def test_part3_tables_are_pipe_tables(minor):
    assert len(tables.sd_cost(minor=minor).splitlines()) == 9  # header, rule, |k| = 0..6
    assert len(tables.sd_keys_at_spot(minor=minor).splitlines()) == 10  # header, rule, 8 keys
    matrix = tables.sd_shape_matrix(minor=minor).splitlines()
    assert len(matrix) == 10
    bold = sum(row.count("**") for row in matrix[2:]) // 2
    assert bold == 8 + (18 if minor else 24)  # row heads, then 9 or 12 pairs sharing six notes
