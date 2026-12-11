"""Pentatonic shapes, fifths coordinates and key-change arithmetic.

Modules (see ``tests/test_*.py`` for the contract each one must meet):

- ``pitch``: pitch classes mod 12, note names, scales.
- ``tuning``: open strings and fret arithmetic.
- ``fifths``: the map x -> 7x (fifths coordinates).
- ``cost``: what a key change costs (shared notes, changed notes, motion).
- ``shapes``: the five shapes, anchors and the key-change table at a fixed spot.
- ``walk``: walking round the circle of fifths, and sliding to a new root.
"""

__version__ = "0.1.0"
