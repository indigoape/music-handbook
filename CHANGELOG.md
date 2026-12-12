# Changelog

All notable changes to the book and the `fretboard` package are recorded here. The format
follows [Keep a Changelog](https://keepachangelog.com/) and the package uses
[Semantic Versioning](https://semver.org/).

## [Unreleased]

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
