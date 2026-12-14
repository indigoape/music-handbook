"""The book's figures, drawn as SVG from the rest of the package.

Every function returns an SVG document as a string. Nothing here is a rule of the book; the
notes drawn come from ``shapes``, ``tuning`` and ``pitch``, so a figure cannot disagree with
the facts the tests check.
"""

from __future__ import annotations

import math
import re
from collections.abc import Callable, Iterable, Sequence

from . import pitch, shapes
from .fifths import phi, run_start
from .tuning import Tuning, midi_at, note_at, tuning

STANDARD = tuning("standard")
ALL_FOURTHS = tuning("all-fourths")

PALETTE = {
    "board": "#F4EFE6",
    "string": "#8C7F6B",
    "fret": "#BDB19E",
    "nut": "#2E2822",
    "inlay": "#E3DACB",
    "note": "#FFFFFF",
    "noteText": "#1F1A15",
    "noteStroke": "#5A5046",
    "root": "#E8A33D",
    "shared": "#4E8FD6",
    "dim": "#E6DFD3",
    "dimText": "#9A8E7C",
    "label": "#5A5046",
    "band": "#2E2822",
    "band2": "#A06A12",
    "arrow": "#C77D12",
}
"""Colours: orange for roots, blue for new notes, grey for notes that are dropped."""

NAMES = ("C", "C♯", "D", "E♭", "E", "F", "F♯", "G", "A♭", "A", "B♭", "B")
"""Display names (with real sharp and flat signs) for figure labels."""

_SUBSCRIPTS = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")


def set_name(n: int, letter: str = "P") -> str:
    """Display name of the set P_n (or M_n) with a Unicode subscript, e.g. ``"P₁₁"``, ``"M₁"``."""
    return letter + str(n % 12).translate(_SUBSCRIPTS)


_LETTERS = (("C", 0), ("D", 2), ("E", 4), ("F", 5), ("G", 7), ("A", 9), ("B", 11))


def spell(x: int, k: int) -> str:
    """Name note ``x`` as the key with ``k`` sharps (k > 0) or flats (k < 0) spells it.

    The key is M_{7k}; its signature (``pitch.signature_notes``) alters each of those naturals
    one semitone, so every key uses each letter once. ``ValueError`` if ``x`` is not in the key.
    """
    altered = set(pitch.signature_notes(k))
    step = 1 if k > 0 else -1
    for letter, natural in _LETTERS:
        if natural not in altered:
            if natural == x % 12:
                return letter
        elif (natural + step) % 12 == x % 12:
            return letter + ("♯" if step > 0 else "♭")
    raise ValueError(f"{x} is not a note of the key with signature {k:+d}")


def key_name(k: int) -> str:
    """Name of the major key with ``k`` sharps or flats, -7..7: ``key_name(-1)`` is ``"F"``."""
    return spell(7 * k, k)


def key_fifths(n: int) -> int:
    """The signature used to spell M_n: its fifths from C taken in -5..6 (F sharp, not G flat)."""
    return (7 * n + 5) % 12 - 5


MONO = "DejaVu Sans Mono, monospace"
SANS = "DejaVu Sans, sans-serif"

Note = tuple[int, int, str]
"""``(string, fret, style)`` with style one of ``note root shared dim``."""

Band = tuple[int, int, str]
"""``(first fret, last fret, label)``: a dashed outline round a range of frets."""


def fretboard(
    notes: Iterable[Note],
    lo: int,
    hi: int,
    *,
    tun: Tuning = STANDARD,
    width: int = 1200,
    label: str = "",
    bands: Sequence[Band] = (),
    arrows: Iterable[tuple[tuple[int, int], tuple[int, int]]] = (),
    fret_numbers: bool = True,
) -> str:
    """Draw frets ``lo..hi`` with the given notes; each dot shows its pitch class.

    Strings are drawn with the high string at the top. ``lo == 0`` draws the nut and open
    strings. ``arrows`` join pairs of ``(string, fret)`` positions.
    """
    c = PALETTE
    string_gap, top_pad = 52, 64 + (34 if bands else 0)
    left = 70 if lo == 0 else 24
    nfrets = hi - lo + (0 if lo == 0 else 1)
    fw = (width - left - 24) / max(nfrets, 1)
    height = top_pad + string_gap * 5 + 70

    def x(f: int) -> float:
        if lo == 0:
            return left / 2 if f == 0 else left + (f - 0.5) * fw
        return left + (f - lo + 0.5) * fw

    def y(s: int) -> float:
        return top_pad + string_gap * (5 - s)

    y0, y1 = top_pad - 22, top_pad + string_gap * 5 + 22
    p = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" role="img" aria-label="{label}" '
        f'font-family="{MONO}">',
        f'<rect x="{left}" y="{y0}" width="{width - 24 - left}" height="{y1 - y0}" rx="6" '
        f'fill="{c["board"]}"/>',
    ]
    first = 1 if lo == 0 else lo
    cy = (y0 + y1) / 2
    for f in range(first, hi + 1):
        if f % 12 == 0:
            for dy in (-0.9, 0.9):
                p.append(
                    f'<circle cx="{x(f):.1f}" cy="{cy + dy * string_gap:.1f}" r="9" '
                    f'fill="{c["inlay"]}"/>'
                )
        elif f % 12 in (3, 5, 7, 9):
            p.append(f'<circle cx="{x(f):.1f}" cy="{cy:.1f}" r="9" fill="{c["inlay"]}"/>')
    # Bands alternate colour, dash and label row so overlapping shapes stay readable.
    for i, (f0, f1, text) in enumerate(bands):
        odd = i % 2 == 1
        col = c["band2"] if odd else c["band"]
        inset = 10 if odd else -6
        bx0 = x(f0) - fw / 2 + 4 + (6 if odd else 0)
        bx1 = x(f1) + fw / 2 - 4 - (6 if odd else 0)
        dash = "4 6" if odd else "10 6"
        p.append(
            f'<rect x="{bx0:.1f}" y="{y0 + inset}" width="{bx1 - bx0:.1f}" '
            f'height="{y1 - y0 - 2 * inset}" rx="10" fill="none" stroke="{col}" '
            f'stroke-opacity=".75" stroke-width="3" stroke-dasharray="{dash}"/>'
        )
        p.append(
            f'<text x="{(bx0 + bx1) / 2:.1f}" y="{y0 - (46 if odd else 14)}" '
            f'text-anchor="middle" font-size="24" font-weight="600" fill="{col}" '
            f'font-family="{SANS}">{text}</text>'
        )
    if lo == 0:
        p.append(f'<rect x="{left - 5}" y="{y0}" width="10" height="{y1 - y0}" fill="{c["nut"]}"/>')
        wires = range(1, hi + 1)
    else:
        wires = range(lo - 1, hi + 1)
    for f in wires:
        fx = left + (f - (0 if lo == 0 else lo - 1)) * fw
        p.append(
            f'<line x1="{fx:.1f}" y1="{y0}" x2="{fx:.1f}" y2="{y1}" stroke="{c["fret"]}" '
            f'stroke-width="3"/>'
        )
    for s in range(6):
        p.append(
            f'<line x1="{left}" y1="{y(s)}" x2="{width - 24}" y2="{y(s)}" '
            f'stroke="{c["string"]}" stroke-width="{1.6 + (5 - s) * 0.45:.1f}"/>'
        )
    if fret_numbers:
        for f in range(first, hi + 1):
            if f % 12 in (0, 3, 5, 7, 9) or f in (lo, hi):
                p.append(
                    f'<text x="{x(f):.1f}" y="{y1 + 40}" text-anchor="middle" font-size="22" '
                    f'fill="{c["label"]}">{f}</text>'
                )
    for (s0, f0), (s1, f1) in arrows:
        p.append(
            f'<line x1="{x(f0):.1f}" y1="{y(s0)}" x2="{x(f1):.1f}" y2="{y(s1)}" '
            f'stroke="{c["arrow"]}" stroke-width="5" stroke-linecap="round" opacity=".9"/>'
        )
    fills = {"note": c["note"], "root": c["root"], "shared": c["shared"], "dim": c["dim"]}
    for s, f, style in notes:
        ring = (
            f' stroke="{c["note"]}" stroke-width="3"'
            if style == "root"
            else f' stroke="{c["noteStroke"]}" stroke-width="2"'
        )
        text_col = c["dimText"] if style == "dim" else c["noteText"]
        p.append(f'<circle cx="{x(f):.1f}" cy="{y(s)}" r="21" fill="{fills[style]}"{ring}/>')
        p.append(
            f'<text x="{x(f):.1f}" y="{y(s) + 8}" text-anchor="middle" font-size="21" '
            f'font-weight="600" fill="{text_col}">{note_at(tun, s, f)}</text>'
        )
    p.append("</svg>")
    return "".join(p)


def _size(svg: str) -> tuple[float, float]:
    m = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg)
    if m is None:
        raise ValueError("SVG has no viewBox")
    return float(m.group(1)), float(m.group(2))


def _place(svg: str, x: float, y: float) -> str:
    return svg.replace("<svg ", f'<svg x="{x:.1f}" y="{y:.1f}" ', 1)


def grid(panels: Sequence[tuple[str, str]], *, columns: int = 1, label_left: bool = False) -> str:
    """Arrange ``(svg, caption)`` panels in a grid, one SVG; captions above or to the left.

    A left caption may have several lines, split at newlines; they are centred on the panel.
    """
    w, h = _size(panels[0][0])
    gap, cap_h = 24, 0 if label_left else 44
    cap_w = 330 if label_left else 0
    rows = math.ceil(len(panels) / columns)
    cell_w, cell_h = cap_w + w, cap_h + h
    total_w = columns * cell_w + (columns - 1) * gap
    total_h = rows * cell_h + (rows - 1) * gap
    p = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {total_w:.0f} {total_h:.0f}" '
        f'width="{total_w:.0f}" height="{total_h:.0f}" font-family="{SANS}">'
    ]
    for i, (svg, caption) in enumerate(panels):
        col, row = i % columns, i // columns
        px, py = col * (cell_w + gap), row * (cell_h + gap)
        if label_left:
            lines = caption.split("\n")
            top = py + h / 2 + 10 - 19 * (len(lines) - 1)
            for j, line in enumerate(lines):
                p.append(
                    f'<text x="{px + cap_w - 16:.1f}" y="{top + 38 * j:.1f}" text-anchor="end" '
                    f'font-size="30" font-weight="700" fill="#2E2822">{line}</text>'
                )
        else:
            p.append(
                f'<text x="{px + cell_w / 2:.1f}" y="{py + 32:.1f}" text-anchor="middle" '
                f'font-size="30" fill="#2E2822">{caption}</text>'
            )
        p.append(_place(svg, px + cap_w, py + cap_h))
    p.append("</svg>")
    return "".join(p)


def _style(home: int, s: int, f: int, tun: Tuning = STANDARD) -> str:
    return "root" if note_at(tun, s, f) == home else "note"


# --- Main text -----------------------------------------------------------------------------------


def overlay() -> str:
    """Shape 1 of P_0 (A minor) against shape 3 of P_7 (E minor); the dropped Cs move to B."""
    a = shapes.p_shape_positions(0, 1, STANDARD)
    e = shapes.p_shape_positions(7, 3, STANDARD)
    lost = [q for q in a if q not in e]
    gained = [q for q in e if q not in a]
    notes = (
        [(s, f, "note") for s, f in sorted(set(a) & set(e))]
        + [(s, f, "dim") for s, f in lost]
        + [(s, f, "shared") for s, f in gained]
    )
    arrows = [((s, f), (s, f - 1)) for s, f in lost]
    return fretboard(
        notes,
        4,
        9,
        arrows=arrows,
        label="Shape 1 of P₀ (A minor) and shape 3 of P₇ (E minor) at frets 4 to 9",
    )


def chain(anchor: int = 9) -> str:
    """The five sets playable at one anchor, in fifths order, each against the one before.

    Orange marks each set's minor home note.
    """
    panels = []
    prev = None
    pairs = shapes.p_shapes_at_spot(anchor)
    for i, (shape, n) in enumerate(pairs):
        home = pitch.relative_minor(n)
        notes = []
        for s, f in shapes.p_shape_positions(n, shape, STANDARD):
            x = note_at(STANDARD, s, f)
            if x == home:
                style = "root"
            elif prev is not None and x not in pitch.pentatonic(prev):
                style = "shared"
            else:
                style = "note"
            notes.append((s, f, style))
        board = fretboard(
            notes,
            2,
            10,
            label=f"{set_name(n)}, {NAMES[home]} minor, shape {shape}",
            fret_numbers=i == len(pairs) - 1,
        )
        panels.append((board, f"{set_name(n)}, shape {shape}\n{NAMES[home]} minor"))
        prev = n
    return grid(panels, label_left=True)


def _fifths_circle(n: int, size: int, scale: Callable[[int], frozenset[int]], label: str) -> str:
    """The circle of fifths with the windows of ``scale(n)`` and ``scale(n + 7)``.

    The window of ``scale(n)`` is a solid orange arc and the one a fifth up a dashed blue arc;
    the note dropped is grey and the note added is blue.
    """
    order = [(7 * i) % 12 for i in range(12)]
    side, cx, cy, r = 900, 450, 450, 280
    old, new = scale(n), scale(n + 7)
    first = run_start(old)
    if first is None:
        raise ValueError("the scale is not a run of fifths")

    def pt(i: float, rad: float) -> tuple[float, float]:
        a = -math.pi / 2 + 2 * math.pi * i / 12
        return cx + rad * math.cos(a), cy + rad * math.sin(a)

    def arc(i0: int, i1: int, rad: int, col: str, width: int, dash: str = "") -> str:
        x0, y0 = pt(i0 - 0.42, rad)
        x1, y1 = pt(i1 + 0.42, rad)
        large = 1 if (i1 - i0 + 0.84) / 12 > 0.5 else 0
        return (
            f'<path d="M{x0:.1f} {y0:.1f} A{rad} {rad} 0 {large} 1 {x1:.1f} {y1:.1f}" '
            f'fill="none" stroke="{col}" stroke-width="{width}" stroke-linecap="round" {dash}/>'
        )

    p = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {side} {side}" width="{side}" '
        f'height="{side}" role="img" aria-label="{label}" font-family="{SANS}">',
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#D8CFBF" stroke-width="2"/>',
        arc(first, first + size - 1, r + 62, "#E8A33D", 22),
        arc(first + 1, first + size, r + 98, "#4E8FD6", 10, 'stroke-dasharray="14 10"'),
    ]
    for i, x in enumerate(order):
        px, py = pt(i, r)
        fill = "#FFFFFF"
        if x in old - new:
            fill = "#E6DFD3"
        if x in new - old:
            fill = "#4E8FD6"
        text_col = "#FFFFFF" if fill == "#4E8FD6" else "#1F1A15"
        p.append(
            f'<circle cx="{px:.1f}" cy="{py:.1f}" r="38" fill="{fill}" stroke="#5A5046" '
            f'stroke-width="2"/>'
        )
        p.append(
            f'<text x="{px:.1f}" y="{py - 2:.1f}" text-anchor="middle" font-size="26" '
            f'font-weight="700" fill="{text_col}">{NAMES[x]}</text>'
        )
        p.append(
            f'<text x="{px:.1f}" y="{py + 24:.1f}" text-anchor="middle" font-size="20" '
            f'fill="{text_col}" font-family="{MONO}">{x}</text>'
        )
    p.append(
        f'<text x="{cx}" y="{cy - 14}" text-anchor="middle" font-size="26" fill="#2E2822" '
        f'font-weight="600">clockwise = up a fifth</text>'
    )
    p.append(
        f'<text x="{cx}" y="{cy + 22}" text-anchor="middle" font-size="22" fill="#5A5046">'
        f"(+7 semitones)</text>"
    )
    p.append("</svg>")
    return "".join(p)


def circle(n: int = 0) -> str:
    """The circle of fifths with the windows of P_n and P_(n+7) (A and E minor for n = 0)."""
    return _fifths_circle(n, 5, pitch.pentatonic, "Circle of fifths")


def staircase(anchor: int = 9) -> str:
    """Fifths coordinates: each set P_n at the anchor is a bar of five values from 7n."""
    ys = list(range(-1, 8))
    cw, ch, x0, y0 = 104, 64, 190, 70
    pairs = shapes.p_shapes_at_spot(anchor)
    width = x0 + cw * len(ys) + 30
    height = y0 + ch * (len(pairs) + 1) + 40
    p = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" role="img" aria-label="Fifths coordinates" '
        f'font-family="{SANS}">'
    ]
    phi_anchor = (7 * anchor) % 12
    col_a = ys.index(phi_anchor if phi_anchor in ys else phi_anchor - 12)
    p.append(
        f'<rect x="{x0 + col_a * cw}" y="{y0 - 56}" width="{cw}" '
        f'height="{ch * (len(pairs) + 1) + 40}" fill="#FBE9CC"/>'
    )
    for j, yv in enumerate(ys):
        x = (7 * yv) % 12
        p.append(
            f'<text x="{x0 + j * cw + cw / 2}" y="{y0 - 24}" text-anchor="middle" font-size="24" '
            f'fill="#2E2822" font-family="{MONO}">{yv}</text>'
        )
        p.append(
            f'<text x="{x0 + j * cw + cw / 2}" y="{y0 + 4}" text-anchor="middle" font-size="22" '
            f'fill="#5A5046">{NAMES[x]} ({x})</text>'
        )
    p.append(f'<text x="20" y="{y0 - 24}" font-size="22" fill="#5A5046">y = 7x mod 12</text>')
    p.append(f'<text x="20" y="{y0 + 4}" font-size="22" fill="#5A5046">pitch x</text>')
    for i, (shape, n) in enumerate(pairs):
        y = y0 + 24 + i * ch
        start = phi(n)
        if start > 6:
            start -= 12
        bx0 = x0 + ys.index(start) * cw + 6
        p.append(
            f'<rect x="{bx0}" y="{y}" width="{5 * cw - 12}" height="{ch - 14}" rx="10" '
            f'fill="#FFFFFF" stroke="#2E2822" stroke-width="2"/>'
        )
        p.append(
            f'<text x="20" y="{y + 34}" font-size="24" font-weight="700" fill="#2E2822">'
            f"{set_name(n)} ({NAMES[pitch.relative_minor(n)]}m)</text>"
        )
        p.append(
            f'<text x="{bx0 + 5 * cw - 24}" y="{y + 34}" text-anchor="end" font-size="20" '
            f'fill="#5A5046">{NAMES[anchor]} → shape {shape}</text>'
        )
    p.append("</svg>")
    return "".join(p)


def moved_anchor(
    n: int = 0, shape: int = 1, moves: Sequence[tuple[int, int]] = ((2, -2), (4, 2))
) -> str:
    """Shape ``shape`` of P_n, then each ``(to_shape, d)``: that shape with the anchor d frets away.

    The new set is ``shapes.p_key_after_move``. Orange marks each set's minor home note; blue
    marks the notes that are not in P_n.
    """
    start = shapes.p_shape_positions(n, shape, STANDARD)
    fret0 = start[0][1]
    boxes = [(n, shape, 0, start)]
    for to_shape, d in moves:
        m = shapes.p_key_after_move(n, shape, to_shape, d)
        pos = shapes.p_shape_positions(m, to_shape, STANDARD)
        shift = fret0 + d - pos[0][1]  # a multiple of 12: put the anchor exactly d frets away
        boxes.append((m, to_shape, d, [(s, f + shift) for s, f in pos]))
    frets = [f for *_, pos in boxes for _, f in pos]
    lo, hi = max(min(frets) - 1, 1), max(frets) + 1
    scale = pitch.pentatonic(n)
    panels = []
    for i, (m, s_, d, pos) in enumerate(boxes):
        home = pitch.relative_minor(m)
        notes = [
            (
                s,
                f,
                "root"
                if note_at(STANDARD, s, f) == home
                else "note"
                if note_at(STANDARD, s, f) in scale
                else "shared",
            )
            for s, f in pos
        ]
        move = "start" if i == 0 else f"d = {d:+d}".replace("-", "\N{MINUS SIGN}")
        board = fretboard(
            notes,
            lo,
            hi,
            label=f"{set_name(m)}, {NAMES[home]} minor, shape {s_}, anchor fret {pos[0][1]}",
            fret_numbers=i == len(boxes) - 1,
        )
        caption = f"{set_name(m)}, shape {s_}\n{NAMES[home]} minor\nfret {pos[0][1]}, {move}"
        panels.append((board, caption))
    return grid(panels, label_left=True)


# --- Part 2: the major scale -----------------------------------------------------------------


def major_circle(n: int = 0) -> str:
    """The circle of fifths with the windows of M_n and M_(n+7) (C and G major for n = 0)."""
    return _fifths_circle(n, 7, pitch.major_scale, "Circle of fifths with two major scales")


def major_move(n: int = 0, shape: int = 1, to_shape: int = 4) -> str:
    """Shape ``shape`` of M_n against shape ``to_shape`` of the key at the same anchor.

    With the defaults: C major shape 1 against G major shape 4, both anchored on C at fret 8;
    each F (grey) moves up one fret to F sharp (blue).
    """
    anchor = shapes.m_anchor_pitch(n, shape)
    m = shapes.m_key_for_anchor(anchor, to_shape)
    a = shapes.m_shape_positions(n, shape, STANDARD)
    b = shapes.m_shape_positions(m, to_shape, STANDARD)
    lost = [q for q in a if q not in b]
    gained = [q for q in b if q not in a]
    notes = (
        [(s, f, "note") for s, f in sorted(set(a) & set(b))]
        + [(s, f, "dim") for s, f in lost]
        + [(s, f, "shared") for s, f in gained]
    )
    arrows = [((s, f), (s, f + 1)) for s, f in lost if (s, f + 1) in gained]
    frets = [f for _, f in a + b]
    return fretboard(
        notes,
        min(frets) - 1,
        max(frets) + 1,
        arrows=arrows,
        label=f"Shape {shape} of {set_name(n, 'M')} and shape {to_shape} of {set_name(m, 'M')}",
    )


def major_box(n: int = 0) -> str:
    """The seven three-notes-per-string shapes of M_n, by shape number; major root in orange."""
    panels = []
    for shape in shapes.M_SHAPES:
        pos = shapes.m_shape_positions(n, shape, STANDARD)
        frets = [f for _, f in pos]
        lo, hi = min(frets), max(frets)
        board = fretboard(
            [(s, f, _style(n, s, f)) for s, f in pos],
            lo - 1,
            hi + 1,
            width=900,
            label=f"Shape {shape} of {set_name(n, 'M')}",
        )
        anchor = NAMES[shapes.m_anchor_pitch(n, shape)]
        panels.append((board, f"Shape {shape} on {anchor}, frets {lo}\N{EN DASH}{hi}"))
    return grid(panels, columns=2)


def major_chain(anchor: int = 0) -> str:
    """The seven major scales playable at one anchor, in fifths order, each against the one before.

    Orange marks the anchor's pitch class, the home note of the mode heard from the anchor; blue
    marks the one note that is new compared with the panel above.
    """
    panels = []
    prev = None
    pairs = shapes.m_shapes_at_spot(anchor)
    fret = shapes.m_anchor_fret(pairs[0][1], pairs[0][0])
    for i, (shape, n) in enumerate(pairs):
        notes = []
        for s, f in shapes.m_shape_positions(n, shape, STANDARD):
            x = note_at(STANDARD, s, f)
            if x == anchor % 12:
                style = "root"
            elif prev is not None and x not in pitch.major_scale(prev):
                style = "shared"
            else:
                style = "note"
            notes.append((s, f, style))
        mode, key = pitch.mode_name(n, anchor), key_name(key_fifths(n))
        board = fretboard(
            notes,
            fret - 1,
            fret + 7,
            label=f"{set_name(n, 'M')}, {key} major, shape {shape}, {mode}",
            fret_numbers=i == len(pairs) - 1,
        )
        home = spell(anchor, key_fifths(n))
        panels.append((board, f"{set_name(n, 'M')}, shape {shape}\n{key} major\n{home} {mode}"))
        prev = n
    return grid(panels, label_left=True)


# --- Appendix A: all-fourths tuning --------------------------------------------------------------


def shape_frets(n: int, shape: int, tun: Tuning) -> tuple[int, int]:
    """Lowest and highest fret of shape ``shape`` of P_n."""
    frets = [f for _, f in shapes.p_shape_positions(n, shape, tun)]
    return min(frets), max(frets)


def standard_vs_all_fourths(n: int = 0, shape: int = 1) -> str:
    """A shape of P_n in standard and all-fourths tuning, side by side; moved notes highlighted.

    Orange marks the minor home note.
    """
    home = pitch.relative_minor(n)
    std = shapes.p_shape_positions(n, shape, STANDARD)
    af = shapes.p_shape_positions(n, shape, ALL_FOURTHS)
    left = fretboard(
        [(s, f, "dim" if (s, f) not in af else _style(home, s, f)) for s, f in std],
        4,
        9,
        label=f"Shape {shape}, standard tuning",
    )
    right = fretboard(
        [(s, f, "shared" if (s, f) not in std else _style(home, s, f, ALL_FOURTHS)) for s, f in af],
        4,
        9,
        tun=ALL_FOURTHS,
        label=f"Shape {shape}, all-fourths tuning",
    )
    return grid([(left, "Standard (E A D G B E)"), (right, "All-fourths (E A D G C F)")], columns=2)


def all_fourths_shapes(n: int = 0) -> str:
    """The five shapes of P_n in all-fourths tuning, ordered up the neck; home note in orange."""
    home = pitch.relative_minor(n)
    order = sorted(shapes.SHAPES, key=lambda s: shapes.p_anchor_fret(n, s))
    panels = []
    for shape in order:
        lo, hi = shape_frets(n, shape, ALL_FOURTHS)
        pos = shapes.p_shape_positions(n, shape, ALL_FOURTHS)
        board = fretboard(
            [(s, f, _style(home, s, f, ALL_FOURTHS)) for s, f in pos],
            lo - 1,
            hi + 1,
            tun=ALL_FOURTHS,
            width=900,
            label=f"Shape {shape}, all-fourths",
        )
        panels.append((board, f"Shape {shape}, frets {lo}\N{EN DASH}{hi}"))
    return grid(panels, columns=2)


def all_fourths_neck(n: int = 0, hi: int = 17) -> str:
    """P_n over frets 0..hi in all-fourths tuning, the five shapes outlined; home note orange."""
    home = pitch.relative_minor(n)
    scale = pitch.pentatonic(n)
    notes = [
        (s, f, _style(home, s, f, ALL_FOURTHS))
        for s in range(6)
        for f in range(hi + 1)
        if note_at(ALL_FOURTHS, s, f) in scale
    ]
    bands = sorted((*shape_frets(n, k, ALL_FOURTHS), str(k)) for k in shapes.SHAPES)
    return fretboard(
        notes,
        0,
        hi,
        tun=ALL_FOURTHS,
        width=1400,
        bands=bands,
        label=f"{set_name(n)}, {NAMES[home]} minor pentatonic, all-fourths, frets 0 to {hi}",
    )


# --- Part 3: the sixth-diminished scales ---------------------------------------------------------


def _sd_parts(n: int, minor: bool) -> tuple[frozenset[int], frozenset[int]]:
    """The two chords of the (minor) sixth-diminished scale on ``n``: sixth chord, diminished."""
    six = pitch.minor_sixth_chord(n) if minor else pitch.sixth_chord(n)
    return six, pitch.diminished_seventh(n + 11)


def _sd_name(n: int, minor: bool) -> str:
    return f"{NAMES[n % 12]}{'m' if minor else ''}6 diminished"


def _pitch_circle(
    fills: dict[int, str],
    *,
    fifths: bool,
    title: str,
    polygons: Sequence[tuple[Iterable[int], str]] = (),
    arc: tuple[int, int] | None = None,
) -> str:
    """One circle of the twelve pitch classes, chromatic or in fifths order.

    ``fills`` colours notes (others are drawn grey); each polygon joins its notes in circle order;
    ``arc`` is ``(first coordinate, length)`` of a run of neighbours, drawn outside the circle.
    """
    size, r = 640, 220
    cx, cy = size / 2, size / 2 + 20

    def place(x: int) -> int:
        return phi(x) if fifths else x % 12

    def pt(i: float, rad: float) -> tuple[float, float]:
        a = -math.pi / 2 + 2 * math.pi * i / 12
        return cx + rad * math.cos(a), cy + rad * math.sin(a)

    p = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size + 20}" '
        f'width="{size}" height="{size + 20}" role="img" aria-label="{title}" '
        f'font-family="{SANS}">',
        f'<text x="{cx}" y="36" text-anchor="middle" font-size="28" font-weight="600" '
        f'fill="#2E2822">{title}</text>',
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#D8CFBF" stroke-width="2"/>',
    ]
    if arc is not None:
        start, length = arc
        rad = r + 56
        x0, y0 = pt(start - 0.42, rad)
        x1, y1 = pt(start + length - 1 + 0.42, rad)
        large = 1 if (length - 1 + 0.84) / 12 > 0.5 else 0
        p.append(
            f'<path d="M{x0:.1f} {y0:.1f} A{rad} {rad} 0 {large} 1 {x1:.1f} {y1:.1f}" '
            f'fill="none" stroke="{PALETTE["root"]}" stroke-width="14" stroke-linecap="round" '
            f'opacity=".55"/>'
        )
    for notes, colour in polygons:
        corners = sorted(place(x) for x in notes)
        points = " ".join(f"{px:.1f},{py:.1f}" for px, py in (pt(i, r) for i in corners))
        p.append(
            f'<polygon points="{points}" fill="{colour}" fill-opacity=".12" stroke="{colour}" '
            f'stroke-width="4" stroke-linejoin="round"/>'
        )
    for x in range(12):
        px, py = pt(place(x), r)
        fill = fills.get(x, PALETTE["dim"])
        text_col = PALETTE["dimText"] if x not in fills else "#1F1A15"
        if fill in (PALETTE["shared"], PALETTE["band2"]):
            text_col = "#FFFFFF"
        p.append(
            f'<circle cx="{px:.1f}" cy="{py:.1f}" r="34" fill="{fill}" stroke="#5A5046" '
            f'stroke-width="2"/>'
        )
        p.append(
            f'<text x="{px:.1f}" y="{py - 2:.1f}" text-anchor="middle" font-size="24" '
            f'font-weight="700" fill="{text_col}">{NAMES[x]}</text>'
        )
        p.append(
            f'<text x="{px:.1f}" y="{py + 22:.1f}" text-anchor="middle" font-size="18" '
            f'fill="{text_col}" font-family="{MONO}">{place(x)}</text>'
        )
    p.append("</svg>")
    return "".join(p)


def sd_circles(n: int = 0, *, minor: bool = False) -> str:
    """The sixth-diminished scale on ``n`` on the chromatic circle and the circle of fifths.

    Orange: the (minor) sixth chord; blue: the diminished seventh, drawn as a square. The arc on
    the circle of fifths marks the scale's longest run of neighbours (seven, or five if minor).
    """
    six, dim = _sd_parts(n, minor)
    fills = {x: PALETTE["root"] for x in six} | {x: PALETTE["shared"] for x in dim}
    polygons = [(six, PALETTE["root"]), (dim, PALETTE["shared"])]
    # The window of P_{n+5} (minor) or of the major scale M_n.
    arc = (phi(n + 5), 5) if minor else ((phi(n) - 1) % 12, 7)
    name = _sd_name(n, minor)
    left = _pitch_circle(fills, fifths=False, title=f"{name}: semitones", polygons=polygons)
    right = _pitch_circle(fills, fifths=True, title=f"{name}: fifths", polygons=polygons, arc=arc)
    return grid([(left, ""), (right, "")], columns=2)


def diminished_squares() -> str:
    """The three diminished seventh chords as three squares on the chromatic circle."""
    colours = (PALETTE["root"], PALETTE["shared"], PALETTE["band2"])
    chords = [(pitch.diminished_seventh(x), colours[x]) for x in range(3)]
    fills = {y: colour for chord, colour in chords for y in chord}
    return _pitch_circle(
        fills, fifths=False, title="The three diminished sevenths", polygons=chords
    )


def sd_position(n: int = 0, lo: int = 7, hi: int = 11, *, minor: bool = False) -> str:
    """The sixth-diminished scale on ``n`` over frets ``lo..hi``: sixth chord orange, dim blue."""
    six, dim = _sd_parts(n, minor)
    notes = []
    for s in range(6):
        for f in range(lo, hi + 1):
            x = note_at(STANDARD, s, f)
            if x in six:
                notes.append((s, f, "root"))
            elif x in dim:
                notes.append((s, f, "shared"))
    return fretboard(notes, lo, hi, label=f"{_sd_name(n, minor)}, frets {lo} to {hi}")


def sd_moves(n: int = 0, moves: Sequence[int] = (3, 7), lo: int = 7, hi: int = 11) -> str:
    """S_n against S_(n+t) for each ``t`` in ``moves``, at the same frets.

    White: notes in both scales; grey: notes only in S_n; blue: notes only in S_(n+t).
    """
    old = pitch.sixth_diminished(n)
    panels = []
    for i, t in enumerate(moves):
        new = pitch.sixth_diminished(n + t)
        notes = []
        for s in range(6):
            for f in range(lo, hi + 1):
                x = note_at(STANDARD, s, f)
                if x in old and x in new:
                    notes.append((s, f, "note"))
                elif x in old:
                    notes.append((s, f, "dim"))
                elif x in new:
                    notes.append((s, f, "shared"))
        name = f"{_sd_name(n, False)} to {_sd_name(n + t, False)}"
        board = fretboard(notes, lo, hi, label=name, fret_numbers=i == len(moves) - 1)
        panels.append((board, f"{NAMES[n % 12]} to {NAMES[(n + t) % 12]}\n(+{t} semitones)"))
    return grid(panels, label_left=True)


# --- The song chapter ----------------------------------------------------------------------------


def song_spot(sounding: Iterable[int], lo: int = 4, hi: int = 10) -> str:
    """The melody at the A anchor (fret 5): the M_0 shape 6 box, then the P_0 shape 1 box.

    ``sounding`` are the melody's MIDI numbers at guitar pitch. A dot is white (orange for the
    home note A) where the box sounds a melody note at that exact pitch, grey where it sounds a
    note the melody does not use. Blue marks the melody notes outside P_0 (F and B): inside the
    M_0 box, and, for the P_0 box, the reaches in frets ``lo..hi`` to the pitches it lacks.
    """
    wanted = set(sounding)
    outside = pitch.major_scale(0) - pitch.pentatonic(0)

    def style(s: int, f: int) -> str:
        if midi_at(STANDARD, s, f) not in wanted:
            return "dim"
        x = note_at(STANDARD, s, f)
        return "root" if x == 9 else "shared" if x in outside else "note"

    major = shapes.m_shape_positions(0, 6, STANDARD)
    penta = shapes.p_shape_positions(0, 1, STANDARD)
    have = {midi_at(STANDARD, s, f) for s, f in penta}
    reaches = [
        (s, f, "shared")
        for s in range(6)
        for f in range(lo, hi + 1)
        if midi_at(STANDARD, s, f) in wanted - have
    ]
    left = fretboard(
        [(s, f, style(s, f)) for s, f in major],
        lo,
        hi,
        label="M₀ shape 6, A Aeolian, with the melody's pitches",
        fret_numbers=False,
    )
    right = fretboard(
        [(s, f, style(s, f)) for s, f in penta] + reaches,
        lo,
        hi,
        label="P₀ shape 1, A minor pentatonic, and the reaches for F and B",
    )
    return grid(
        [
            (left, f"{set_name(0, 'M')} shape 6\nA Aeolian\nfrets 5{chr(0x2013)}10"),
            (right, f"{set_name(0)} shape 1\nA minor pent.\nand reaches"),
        ],
        label_left=True,
    )
