# Changelog

All notable changes to the book and the `fretboard` package are recorded here. The format
follows [Keep a Changelog](https://keepachangelog.com/) and the package uses
[Semantic Versioning](https://semver.org/).

## [Unreleased]

## [1.0.1] - 2026-12-12

### Changed
- README: the book goes on to major and minor scales and the sixth-diminished scales.
- Book date is 12 December 2026.

### Changed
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
