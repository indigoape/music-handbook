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
