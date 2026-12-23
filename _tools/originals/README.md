# ChessDepth Originals

The puzzles in `assets/lab/originals.json`, shown on /lab/originals/ and in the Tactics trainer.

- `gen.py`, `gen2.py`: the first set. Composed positions with a planted tactic.
- `selfplay.py`: the second set (Dec 2026, ids `cdg-...`). Stockfish plays fresh games against itself, looking only a few moves
  ahead. At balanced moments the script tries the natural-looking moves and keeps one that loses to a tactic, then
  checks that every move of the answer is the only good one.
- `finish.py`: joins the runs, checks every puzzle again at a higher depth, removes near-copies, and adds the rest to `originals.json`.

Run: `python3 selfplay.py out.jsonl SECONDS SEED` (one per CPU core), then `python3 finish.py out*.jsonl`.
Needs `python-chess` and `/usr/games/stockfish`. Collections are defined in `assets/js/lab/originals-data.js`.
When the number of puzzles changes, update it in: pages/lab/index.html, pages/lab/tactics.html, llms-full.txt and README.md.
