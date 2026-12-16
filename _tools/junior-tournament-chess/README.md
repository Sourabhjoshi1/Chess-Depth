# Junior Tournament Chess (paid 5-book bundle)

Generators for the premium bundle for US / UK / Singapore families (players about 800-1500, ages 7-16).

- `picker.py` picks and engine-checks puzzles into `pools/` (shares the used-puzzle list with class materials, so no repeats).
- `verify.py` re-checks every puzzle at depth 20 (all 572 passed on 16 Dec 2026).
- `course.py`, `workbook.py wb|tests`, `handbook.py`, `parent.py` build Books 1-5. Pass `letter` for US Letter.
- `mock.py` makes the shop images. Builds with XeLaTeX; boards are vector PDFs from python-chess SVG.

Course-material rule: no mention of the puzzle database or engine names in the PDFs.
