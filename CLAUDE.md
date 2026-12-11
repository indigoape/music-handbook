# music-handbook

Music theory for guitarists, with the maths shown. A Quarto book (web, PDF, EPUB) plus the
small `fretboard` Python package that makes its figures and checks its facts.

Python: follow the modern-python and python-standards skills.

- Run tests: `uv run pytest`. Lint: `uv run ruff check . && uv run ruff format --check .`
- Tests are written before the code. The facts the book states are the rule: each test names
  the definition or proposition it checks.
