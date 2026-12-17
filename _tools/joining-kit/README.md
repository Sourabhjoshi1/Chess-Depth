# Student joining kit

Six-page ChessDepth Academy Student Joining Kit (A4 PDF), personalised on the cover.
Copy `example.json`, change the details, then run `python3 joining_kit.py student.json`.

- Group students: set `batch` (e.g. `Beginner Circle Alpha 014A`); the cover shows "Format: Group: <batch>".
- One-to-one students: leave `batch` out; the cover shows "One-to-one".
- `class_time` is optional; leave it empty for the coach to fill in.
- Use the same scholar number as the admission letter (`../admission-letter`).

Editing the kit: `build_pages.py` rebuilds page 4 (levels, progress, certificates) and page 6 (fees and class
rules) of `base.pdf` from text in the script, keeping the header and footer (`strip_body.py` removes the old body).
Change the text in `build_pages.py`, run it, then build the student kits as usual.

Fonts are in `fonts/` (Poppins and EB Garamond, SIL Open Font License), so the scripts run on Windows, macOS or Linux. Needs `pip install pypdf reportlab` (and `pdfrw` is not needed).
