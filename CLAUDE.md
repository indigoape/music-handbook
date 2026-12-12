# music-handbook

Music theory for guitarists, with the maths shown. A Quarto book (web, PDF, EPUB) plus the
small `fretboard` Python package that makes its figures and checks its facts.

Python: follow the modern-python and python-standards skills.

- Run tests: `uv run pytest`. Lint: `uv run ruff check . && uv run ruff format --check .`
- Tests are written before the code. The facts the book states are the rule: each test names
  the definition or proposition it checks.
- Build the book: `uv run quarto render` (all formats into `_book/`, which is git-ignored).
  Always through `uv run`, so Quarto's Jupyter uses `.venv` (the `book` dependency group).
  Needs `pdflatex` (TeX Live) and `rsvg-convert`. Check the PDF has no undefined references.
- Figures and computed tables come from code cells calling `fretboard.figures` /
  `fretboard.tables`; never commit rendered images.
- Cross-references use Quarto ids: `#prp-`, `#def-`, `#exr-`, `#fig-`, `#tbl-`, `#sec-`.
  Keep maths as LaTeX.
- No GitHub Actions and no site here. indigoape/books publishes `main` at
  https://indigoape.dev/books/music-handbook/; never run `quarto publish` from this repo. Tag releases `vX.Y.Z` with a `CHANGELOG.md` entry and attach
  the PDF and EPUB.
- Licences: book text CC BY 4.0 (`LICENSE-TEXT.md`), code MIT (`LICENSE`).
- This repo is public. Keep the book general: no private names, courses or links.
