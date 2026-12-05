# Shop product sources

The files used to build each Shop PDF. Not published on the website.

## tactics-starter

- `chosen.json`: the 30 puzzles (positions from the Lichess puzzle database, CC0).
- `text.py`: the hint and explanation for each puzzle.
- `pack.css`: the design. `build.py` writes `pack.html`; `pdf.js` prints it to PDF with Playwright/Chromium.
- Fonts: Poppins (latin, weights 400–800) as woff2 files in a `fonts/` folder next to `pack.css`.

To rebuild: `python3 build.py && node pdf.js` (needs `pip install chess` and Playwright).

## worksheets (Foundation, Intermediate, Evaluation Test Papers)

- Lessons rewritten from the ChessDepth class notes; puzzles in `chosen.json` (Lichess puzzle database, CC0), picked by `pick.py` and checked with Stockfish.
- `packs.py` builds `foundation.html` and `intermediate.html`, `tests.py` builds `tests.html`; `pdf.js` prints them. Design: `../tactics-starter/pack.css` (copy as `base.css`) plus `extra.css`.
- The Checks, Captures and Threats workbook is published as-is from the original PDF.

## new-2026-11 (Escape Room, Brain Teasers, Tournament Toolkit)

- `lib.py` + `base.css`: shared builder (HTML to PDF with Playwright, Python).
- `toolkit.py`, `teasers.py`, `escape.py`: one script per product.
- Escape Room puzzles: mined from low-strength Stockfish self-play (`mine.py`), checked at depth 20 for a unique solution (`select.py` -> `selected.json`).
- Knight tour puzzles: `tour.py` (unique completion checked by search). Teaser answers: `teasers_calc.py`.

## guides-2026-12 (five free guides)

- `common.py` (shared helpers and teal guide styling) + `lib.py` (copied from new-2026-11; reads `/home/claude/newpdf/build/base.css`, a copy of `new-2026-11/base.css`).
- `psychology.py`, `parents.py`, `online.py`, `notation.py`, `openings.py`: one script per guide; each writes its PDF to `downloads/`.
- Every move, trap and quiz position is checked with python-chess when the script runs.
