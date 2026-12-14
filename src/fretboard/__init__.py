"""Pentatonic shapes, fifths coordinates and key-change arithmetic.

Modules (see ``tests/test_*.py`` for the contract each one must meet):

- ``pitch``: pitch classes mod 12, note names, scales; pentatonics P_n by major root.
- ``tuning``: open strings and fret arithmetic.
- ``fifths``: the map x -> 7x (fifths coordinates).
- ``cost``: what a key change costs (shared notes, changed notes, motion).
- ``shapes``: the five shapes, anchors and the key-change table at a fixed spot.
- ``walk``: walking round the circle of fifths, and sliding to a new root.
- ``figures``: the book's figures, as SVG strings.
- ``tables``: the book's computed tables, as Markdown.
- ``display``: show a figure in a Quarto code cell (needs the ``book`` dependency group).
- ``song``: one song read from an ABC score: its window, chords and chord-change costs (``load``
  and ``chord_pcs`` need music21, from the ``book`` group; nothing else imports it).
"""

__version__ = "3.0.0"
