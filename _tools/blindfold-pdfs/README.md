# Blindfold practice workbooks

Four free PDFs in /downloads/, listed in _data/blindfold_pdfs.yml and shown on /blindfold/ and in the Student Area.

1. `puzzles.py N min max count seed out.json` makes mate-in-N puzzles from small random positions and keeps only those with exactly one winning first move (checked with Stockfish).
2. `python3 build.py OUTDIR` builds the four PDFs. Run it from this folder so it finds the puzzle files.

## Books 2 and 3 (eight more PDFs)

`python3 build2.py OUTDIR [beginner intermediate advanced elite]` builds `chessdepth-blindfold-practice-<level>-2.pdf` and `-3.pdf`.
They use the `*_b.json` puzzle sets (made with puzzles.py, different seeds; none repeats a Book 1 puzzle) and add new exercise types:
walking around the board, diagonals square by square, queen reach, check or not, counting captures and checks, opening traps.
Famous games and traps start from a ply where Stockfish confirmed a forced mate in the stated number of moves.
