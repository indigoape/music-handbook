"""Shared pytest and Hypothesis settings.

The ``fretboard`` API is documented in the docstring of each ``tests/test_*.py`` module, one
module per ``src/fretboard`` module:

- ``test_pitch.py``    -> ``fretboard.pitch``
- ``test_tuning.py``   -> ``fretboard.tuning``
- ``test_fifths.py``   -> ``fretboard.fifths``
- ``test_cost.py``     -> ``fretboard.cost``
- ``test_shapes.py``   -> ``fretboard.shapes``
- ``test_walk.py``     -> ``fretboard.walk``

Conventions shared by every module:

- A pitch class is an ``int`` in 0..11 with C = 0 (so A = 9). A key is the pitch class of its
  minor pentatonic root.
- Shapes are numbered 1..5 (the book's s); string 0 is the low E, string 5 the high string.
- Pure functions, no I/O, no global state.
"""

from hypothesis import HealthCheck, settings

settings.register_profile(
    "ci",
    derandomize=True,
    max_examples=200,
    suppress_health_check=[HealthCheck.too_slow],
)
settings.load_profile("ci")
