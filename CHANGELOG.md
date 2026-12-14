# Changelog

All notable changes to the book and the `fretboard` package are recorded here. The format
follows [Keep a Changelog](https://keepachangelog.com/) and the package uses
[Semantic Versioning](https://semver.org/).

## [Unreleased]

## [3.0.0] - 2026-12-14

The book text is unchanged; this release changes only the `fretboard` package API.

### Changed (breaking for the fretboard package API)
- One API: every key argument and returned key is a major root $n$ (the set $P_n$). The
  major-root functions lose their `p_` prefix and replace the minor-root ones of the same name:
  - `shapes.p_c` -> `shapes.c` (now $c_s = \varphi(a_s) = (3, 0, 2, 4, 1)$, was
    $(0, -3, -1, 1, -2)$ by minor degree)
  - `shapes.p_anchor_pitch` -> `shapes.anchor_pitch`
  - `shapes.p_anchor_fret` -> `shapes.anchor_fret`
  - `shapes.p_key_for_anchor` -> `shapes.key_for_anchor`
  - `shapes.p_shapes_at_spot` -> `shapes.shapes_at_spot`
  - `shapes.p_shape_positions` -> `shapes.shape_positions`
  - `shapes.p_key_after_move` -> `shapes.key_after_move`
  - `cost.note_changes_p` -> `cost.note_changes`
  - `walk.p_walk` -> `walk.walk`
- `walk.slide_new_key(n, shape)` takes and returns a major root: $n + D_{s+1}$, the same
  offset as before, so only the naming of the key changes.
- `pitch.minor_pentatonic(m)` and `pitch.relative_major(m)` stay, since the book states the
  minor/major relation; for a minor key $m$, pass `relative_major(m)`.

### Removed
- The minor-root wrappers that held those names (`shapes.degree`, and the old `shapes.c`,
  `anchor_pitch`, `anchor_fret`, `key_for_anchor`, `shapes_at_spot`, `shape_positions`,
  `cost.note_changes`, `walk.walk`). The tests that used them now state the same facts through
  `relative_major` / `relative_minor`.

The major-scale `m_*` functions were already a single API and are unchanged.

## [2.0.0] - 2026-12-14

The book is complete: every chapter planned in 1.1.0 is written, with no "In progress"
stubs left.

### Changed
- New title: "One fretboard, every key" (was "Same place, new key"). The book starts by changing
  key in one place and goes on to moves along the neck, so the old title undersold it. The PDF
  and EPUB are now `one-fretboard-every-key.pdf` and `.epub`. The preface says what the title
  means. The chapter "Same place, new key with eight notes" keeps its name.
- Breaking for readers of 1.x: scales are named by their major root ($P_n$, $M_n$) since 1.2.0,
  so definitions, propositions and tables use the new names and offsets.

### Summary since 1.1.1
- 1.2.0: major-root notation (#5).
- 1.3.0: "Moving the anchor" (part 1).
- 1.4.0: part 3, the sixth-diminished scales, and the Afterword.
- 1.5.0: part 2, the major scale and its modes.
- 1.6.0: part 4, "Learning a song: House of the Rising Sun".

## [1.6.0] - 2026-12-14

### Added
- Part 4, "Putting it together", with the final chapter "Learning a song: House of the Rising
  Sun" (`sec-song`). It prints our own setting of the traditional tune from
  `scores/house-of-the-rising-sun.abc` and walks through the book's tools: the melody's pitch
  classes are exactly $M_0$, heard from A as A Aeolian; the chords leave the window twice, the
  D chord's F♯ (the D bars read as A Dorian, one fifth away) and the E chord's G♯; no
  sixth-diminished scale holds the nine-note cycle, $S_0$ holds all but the D chord and the
  minor sixth-diminished scale on A misses the C chord and the melody's G, with the G♯
  diminished seventh shared; the cost of each chord change, with why the fifths do not predict
  it for triads and what it means for the hands; one spot at fret 5, where the $M_0$ shape 6
  box has the whole melody and the $P_0$ shape 1 box lacks F and B (7 of 43 notes), with where
  to reach at the pitch the guitar sounds. Exercises `exr-song-box`, `exr-song-pentatonic`,
  `exr-song-chords`, `exr-song-dorian`, `exr-song-e-bars`, `exr-song-transpose`, with answers.
- `fretboard.song`: `load`, `Song`, `melody_pcs`, `melody_pc_counts`, `chord_symbols`,
  `chord_pcs`, `bar_pcs`, `covering_modes`, `ChordChange`, `chord_change_costs`,
  `spot_coverage`, `sounding`, `positions_of`; `tuning.midi_at`; `tables.melody_notes`,
  `chord_changes`, `song_scales`; `figures.song_spot`. Tests in `tests/test_song.py`
  (propositions S1 to S7) and `tests/test_song_book.py`.
- Decision: using music21 for reading scores; ABC for stored tunes. Tunes are kept as plain
  ABC text (readable, diffable, printable in the book) and parsed with music21 (BSD-3, in the
  `book` dependency group) rather than a parser of our own. music21 is imported only inside
  `fretboard.song`, in the functions that parse, so the rest of the package does not need it.

### Changed
- The score's `S:` lines name the early recordings exactly (Clarence Ashley and Gwen Foster,
  "Rising Sun Blues", Vocalion, 1933; Georgia Turner, recorded by Alan Lomax in Middlesboro,
  Kentucky, 1937, for the Library of Congress, AFS 1404A1), checked against the Library of
  Congress catalogue, and every line of the score fits an 80-column code block.
- The preface mentions the final chapter.

## [1.5.0] - 2026-12-14

### Added
- Part 2, "Seven notes: the major scale and its modes", written in full: "The major scale as a
  window of seven", "What a key change costs, with seven notes", "The relative minor and the
  modes" and "Major-scale shapes at one spot", replacing their "In progress" notes.
- Definitions and propositions: `def-major`, `prp-major-window` ($\varphi(M_n)$ is the run
  $7n-1, \dots, 7n+5$); `prp-major-cost` (shared $7 - |k|$ for $|k| \le 5$, changed notes move
  one semitone *up* for $k > 0$ since $7 \times 7 \equiv +1$; the tritone shares 2 notes with
  minimum motion 6); `prp-signatures`; `def-modes`, `prp-modes` (the modes read the window from
  Lydian to Locrian), `prp-modes-on`, `prp-pentatonic-in-major`; `def-major-shapes` (three
  notes per string, numbered by the degree under the anchor, and why not CAGED),
  `prp-major-width`, `prp-seven` (shapes 7, 3, 6, 2, 5, 1, 4 at one spot, the ends a tritone
  apart), `prp-major-seam` (up a fifth and up three shapes; a lap raises the key a semitone and
  the hand a fret). Exercises `exr-major-anchor-g`, `exr-name-mode`, `exr-tritone-shapes`,
  `exr-seam-down`.
- `fretboard`: `pitch.MODE_NAMES`, `mode_intervals`, `mode_home`, `mode_major_root`,
  `mode_scale`, `mode_name`, `signature_notes`; `fifths.run_start`; `cost.note_changes_m`;
  `shapes.M_SHAPES`, `M_FIFTHS_ORDER`, `m_c`, `m_anchor_*`, `m_shape_positions`,
  `m_key_change_fifths`; `walk.m_walk`; `figures.spell`, `key_name`, `key_fifths`,
  `major_circle`, `major_move`, `major_box`, `major_chain`; `tables.major_cost`,
  `key_signatures`, `modes_of`, `modes_on`, `major_spot`, `major_key_change_matrix`,
  `major_circle_walk`. Tests in `tests/test_major_scale.py`, `tests/test_major_shapes.py` and
  `tests/test_major_tables.py`.

### Changed
- The preface describes parts 2 and 3 as written.
- `figures.set_name` takes the letter of the set (`P` or `M`); the circle of fifths is drawn
  by one helper for both scales, with `figures.circle()` unchanged.

## [1.4.0] - 2026-12-14

### Added
- Part 3, "Eight notes: the sixth-diminished scales", written in full: "The sixth-diminished
  scale", "The diminished seventh as a square", "Same place, new key with eight notes" and "The
  minor sixth-diminished scale", replacing their "In progress" notes, and the Afterword.
- Definitions and propositions: `def-sd`, `prp-sd-alternation`, `prp-sd-fifths` (the major
  sixth-diminished scale is the seven-run of $M_n$ plus $7n+8$); `def-dim7`, `prp-dim-square`,
  `prp-dim-sharing`, `prp-sd-minor-third` (the minor third keeps the diminished seventh and
  moves two notes a semitone each; every other key change costs at least 4); `prp-sd-shared`
  (shared notes $8, 6, 5, 6, 5, 4, 4$ for $|k| = 0..6$: the major overlap plus both added notes
  once $|k| \ge 3$), `def-sd-shapes`, `prp-sd-spot`; `def-msd`, `prp-msd`, `prp-msd-fifths`
  (longest fifths run 5, the window of $P_{n+5}$), `prp-msd-square` (minor thirds and the
  tritone cost 2). Exercises `exr-sd-spot`, `exr-sd-cheap`, `exr-sd-fifth`, `exr-msd-tritone`.
- The Afterword surveys the scales by number of keys and longest run in fifths (whole-tone 2
  keys, octatonic 3, harmonic minor longest run 4).
- `fretboard`: `pitch.sixth_diminished`, `sixth_chord`, `diminished_seventh`,
  `minor_sixth_diminished`, `harmonic_minor`, `whole_tone`, `octatonic` and friends;
  `fifths.longest_run`; `shapes.sd_keys_at_spot`; part 3 figures and tables
  (`tables.sd_cost`, `sd_keys_at_spot`, `sd_shape_matrix`, `scale_families`). Tests in
  `tests/test_sixth_diminished.py` and `tests/test_part3_text.py`.

### Fixed
- Three claims of the part 3 stubs were false and are not made: the minor sixth-diminished
  scale is not a seven-run plus one in fifths; shared notes are not $8 - |k|$; the cheap key
  change is the minor third, not the fifth.
- `fretboard.__version__` matches the package version again (it had stayed at 1.2.0).

## [1.3.0] - 2026-12-14

### Added
- Chapter "Moving the anchor" written in full, replacing its "In progress" note. Proposition
  "Moving the anchor" (`prp-move`) extends `prp-delta`: play shape $i$ of $P_n$, move the anchor
  $d$ frets and play shape $j$, and you are in $P_{n'}$ with $n' = n + a_i - a_j + d$; in fifths
  the key moves by $k \equiv c_i - c_j + 7d \equiv c_i - c_j - 5d \pmod{12}$, taken in
  $-5..6$. With its proof and consequences: $d = 0$ is `prp-delta`, only $d \bmod 12$ matters,
  each fret is $-5$ fifths, the twelve moves reach each key once, and the sets share
  $\max(0, 5 - |k|)$ notes.
- Worked examples (A minor shape 1 at fret 5 to shape 4 at fret 7 or shape 2 at fret 3, both
  $P_7$, E minor), a figure of the moved boxes, key-change tables for the anchor one and two
  frets up and down, and the seam seen as a single move ($2 \to 4$, one fret down).
- Three exercises with answers: `exr-move-key`, `exr-one-fret`, `exr-up-a-fifth`.
- `fretboard`: `shapes.p_key_after_move`, `move_key_change`, `move_key_change_fifths`,
  `move_key_change_table`; `tables.moving_anchor_table` (the tritone, $k = +6$, is written
  "TT"); `figures.moved_anchor`. Tests in `tests/test_moving_anchor.py`, naming the
  proposition, now pass.

### Changed
- The preface mentions the key change with the anchor moved along the neck.
- `tables.key_change_matrix` and `moving_anchor_table` share one layout helper; the output of
  `key_change_matrix` is unchanged.
- Book date is 14 December 2026, as for 1.2.0.

## [1.2.0] - 2026-12-14

### Changed
- Pentatonics are named by their major root: $P_n = n + \{0, 2, 4, 7, 9\}$, one name per set.
  The minor pentatonic on $m$ is the same set, $P_{m+3}$ (A minor pentatonic is $P_0$), and the
  home note is stated separately ("$P_0$ heard from 9"). Guitar wording such as "A minor shape 1"
  stays. Shape numbering is unchanged; the set-up chapter says so, with a note that some books
  number major shapes from the major root.
- The formulas use the new offsets: the anchor is $p = n + a_s$ with $a = (-3, 0, 2, 4, 7)$, the
  window is $\varphi(P_n) = \{7n, \dots, 7n+4\}$, and $c_s = \varphi(a_s) = (3, 0, 2, 4, 1)$ is
  where the anchor sits in it. Every result, the key-change table and the shared-note counts
  are unchanged.
- Re-expressed in the new notation: the cost table, the five keys at one spot ($P_5, P_0, P_7,
  P_2, P_9$ for shapes 4, 1, 3, 5, 2), the seam walk table (each stop named by its set and its
  minor key), the exercises and answers, figure captions and labels, the "In progress" chapter
  summaries, and Appendix B's worked examples and drills.
- `fretboard`: the major-root functions hold the logic; the minor-root functions
  (`minor_pentatonic`, `anchor_pitch`, `anchor_fret`, `key_for_anchor`, `shapes_at_spot`,
  `shape_positions`, `note_changes`, `walk`) are thin wrappers with unchanged results. Figures
  and tables are drawn from the major-root functions.
- Book date is 14 December 2026.

### Added
- Set-up: Definition "Pentatonic sets" and Proposition "Minor is the same set from another home
  note".
- Appendix B: a "Name the set" drill.
- `fretboard`: `pitch.pentatonic`, `pitch.relative_major`, `pitch.relative_minor`;
  `shapes.p_anchor_pitch`, `p_anchor_fret`, `p_key_for_anchor`, `p_shapes_at_spot`,
  `p_shape_positions`, `p_c`, `anchor_offset` and `ANCHOR_OFFSETS`; `cost.note_changes_p`;
  `walk.p_walk`; `figures.set_name`. Tests for each, naming the definition or proposition they
  check.

## [1.1.1] - 2026-12-12

### Fixed
- The PDF builds again on a TeX without `fontawesome5`: the "In progress" note in each stub
  chapter is a plain italic paragraph instead of a Quarto callout.

## [1.1.0] - 2026-12-12

### Added
- The book is planned in three parts: "Five notes: the pentatonic scale" (the existing
  chapters), "Seven notes: the major scale and its modes" and "Eight notes: the
  sixth-diminished scales".
- Stub chapters, marked "In progress", in every format (HTML, PDF, EPUB): "Moving the anchor"
  (in part 1, after the seam); "The major scale as a window of seven", "What a key change costs,
  with seven notes", "The relative minor and the modes", "Major-scale shapes at one spot";
  "The sixth-diminished scale", "The diminished seventh as a square", "Same place, new key with
  eight notes", "The minor sixth-diminished scale"; and an unnumbered "Afterword" after part 3.
- Preface: two sentences on the parts that are coming.

### Changed
- Subtitle: "From pentatonic shapes to major, minor and sixth-diminished scales".
- README: the book goes on to major and minor scales and the sixth-diminished scales.
- Book date is 12 December 2026.
- The book is published at https://indigoape.dev/books/music-handbook/ by indigoape/books;
  this repo's own site (`/music-handbook/`, from `gh-pages`) is retired.

## [1.0.0] - 2026-12-11

### Added
- "Same place, new key" as a Quarto book (HTML, PDF, EPUB): eight chapters, from the
  observation to the exercises, and two appendices (all-fourths tuning; integer pitch notation).
- `fretboard` package: `pitch`, `tuning`, `fifths`, `cost`, `shapes` and `walk` implement the
  facts the book states; `figures` and `tables` draw the book's figures and computed tables at
  render time; `display` shows a figure in a Quarto code cell.
- Tests for every stated fact: the five shapes, the 5x5 key-change table (k = c_i - c_j), shared
  notes = 5 - |k|, and the one-fret drop at the 2 -> 4 seam.
- Licences: CC BY 4.0 for the text, MIT for the code.
