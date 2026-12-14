# music-handbook

Music theory for guitarists, with the maths shown. A Quarto book (web, PDF, EPUB) by Indigo Ape.

The first book is **One fretboard, every key**: pentatonic shapes, the circle of fifths, and the
arithmetic of the twelve notes mod 12, going on to the major and minor scales and the
sixth-diminished scales (Barry Harris's ideas), and ending with one traditional song worked
through with all of them. It explains why A minor pentatonic shape 1 and E minor
pentatonic shape 3 sit in almost the same place on the neck, and what happens for every other
pair of shapes.

## What is here

| Path | What |
|---|---|
| `_quarto.yml`, `index.qmd` | The Quarto book: HTML, PDF and EPUB from one source |
| `chapters/` | The main text |
| `appendices/` | All-fourths tuning; an integer pitch notation primer |
| `scores/` | Tunes the book reads, as plain ABC text (melody and chord symbols), parsed with music21 |
| `src/fretboard/` | Python package: pitch classes, tunings, fifths coordinates, shapes, the walk round the circle, and the figures and tables |
| `tests/` | pytest + Hypothesis: every fact the book states |
| `epub.css` | Styles for the EPUB |

The figures and the computed tables are drawn at render time by code cells that call
`fretboard`, so they cannot drift from the text or the tests.

Scores are stored in [ABC notation](https://abcnotation.com/) (`scores/*.abc`): plain text with
a header (`T:` title, `C:` composer, `S:` source, `Z:` transcriber, `M:` metre, `K:` key) and
the notes with chord symbols in quotes. `fretboard.song` reads them with
[music21](https://web.mit.edu/music21/), which is in the `book` dependency group.

## Build

You need [uv](https://docs.astral.sh/uv/), [Quarto](https://quarto.org/) 1.11 or later, a TeX
distribution with `pdflatex` (TeX Live), and `rsvg-convert` (librsvg, `apt install
librsvg2-bin`) to turn the SVG figures into PDF.

```sh
uv sync                      # makes .venv with fretboard, Jupyter and the dev tools
uv run quarto render         # HTML book, PDF and EPUB into _book/
```

`uv run` puts `.venv/bin` first on the `PATH`, so Quarto runs its code cells with the project's
Python (which has `fretboard` and the Jupyter kernel from the `book` dependency group). Running
plain `quarto render` without `uv run` only works if that virtual environment is activated
(`source .venv/bin/activate`) or `QUARTO_PYTHON` points at `.venv/bin/python`.

One format only: `uv run quarto render --to pdf` (or `html`, `epub`). Rendering a single format
clears `_book/`, so render everything before publishing. Preview while writing:
`uv run quarto preview`.

## Test

```sh
uv run pytest
uv run ruff check . && uv run ruff format --check .
```

Pre-commit runs ruff and basic file checks: `pre-commit install` once.

## Publish

The book is published at <https://indigoape.dev/books/music-handbook/> by
[indigoape/books](https://gh.ali360.cloudns.ch/indigoape/books), which pulls this repo's `main`, renders it
and deploys it with the other Indigo Ape books (daily, or by running its "Publish books"
workflow). This repo has no CI and no site of its own. To check a build locally:

```sh
uv run quarto render
```

Releases are tagged `vX.Y.Z` with a `CHANGELOG.md` entry, and the PDF and EPUB from `_book/`
are attached to the GitHub release.

## Licence

- **Text, figures and tables of the book** (`index.qmd`, `chapters/`, `appendices/` and what
  they render): [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See
  `LICENSE-TEXT.md`.
- **Code** (`src/fretboard/`, `tests/`, build configuration): MIT. See `LICENSE`.
