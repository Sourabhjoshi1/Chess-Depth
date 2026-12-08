# Beginner II (Advanced Beginner, 600-800) theory books and practice files

One script per session (`s01.py` ... `s20.py`); each builds `SNN_<Title>_Theory.pdf` and `SNN_<Title>_Practice.pdf`.
- `cdb2.py`: LaTeX template (same as Beginner I; footer www.chessdepth.in / info@chessdepth.in), board drawing, Stockfish helpers, puzzle picker.
- `b2lib.py`: shared helpers (mate-pattern checks, answer formats). `gen18.py`: composed stalemate/perpetual positions for Session 18.
- Puzzles come from `assets/lab/puzzles/` (Lichess, CC0). `used.txt` lists puzzles already used so no position repeats; set `USEDFILE` in cdb2.py to this file.
- Needs pdflatex (chessboard package), python-chess and Stockfish at /usr/games/stockfish. Set `OUT` in cdb2.py, then `python3 s05.py`.
