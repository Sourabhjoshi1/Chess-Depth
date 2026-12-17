# Certificates

`python3 certificate.py data.json` makes landscape A4 certificates (level completion, association).
`example-level.json` is a level-completion certificate: one is issued when a student finishes a level
(Beginner I or II, Intermediate 1-3, Advanced 1-3, Elite). Copy it, change the student, level, coach, number and date.
Fonts are in `fonts/`, so it runs on any computer (needs `pip install reportlab`).
Keep real student JSON files on your own computer, not in this repository.
