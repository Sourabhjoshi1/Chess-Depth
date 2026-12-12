# Advanced course PDFs

Theory books and practice files for Advanced 1-3 (24 sessions each).

- `gen.py` builds one session (theory book + practice file) from a compact spec; `a1spec.py`, `a2spec.py`, `a3spec.py` hold the specs for sessions 2-24.
- `a1s01.py`, `a2s01.py`, `a3s01.py` build Session 1 of each level.
- `i1spec.py`, `i2spec.py`, `i3spec.py` hold all 24 sessions of Intermediate 1, 2 and 3 (`run.py i2spec 1,2,3`).
- `e01.py` builds Elite Session 1. Elite practice files use `EBook` in `alib.py`: four deeper problems a day, puzzles rated about 2050-2500.
- `run.py a1spec 5,6` rebuilds chosen sessions. `pickcache.json` keeps the chosen positions, so a rebuild gives the same problems.
- Uses the Beginner II template (`../beginner-ii-pdfs/cdb2.py`). Positions come from the puzzle shards in `assets/lab/puzzles` and are checked by the engine; the PDFs do not name the engine or the puzzle source.
