<p align="center">
  <a href="https://www.chessdepth.in"><img src="assets/images/apple-touch-icon.png" width="84" alt="ChessDepth logo"></a>
</p>

<h1 align="center">ChessDepth</h1>

<p align="center"><b>Think Deep. Play Deeper!</b><br>
Live online chess classes, a chess training lab, DepthVision (an AI that reads chess diagrams) and printable course packs.</p>

<p align="center">
  <a href="https://www.chessdepth.in"><b>www.chessdepth.in</b></a> ·
  <a href="https://www.chessdepth.in/lab/">Chess Lab</a> ·
  <a href="https://www.chessdepth.in/ai/">DepthVision</a> ·
  <a href="https://www.chessdepth.in/shop/">Shop</a> ·
  <a href="https://www.chessdepth.in/demo/">Free demo class</a> ·
  <a href="https://www.chessdepth.in/blog/">Blog</a>
</p>

<p align="center">
  <a href="https://github.com/Sourabhjoshi1/Chess-Depth/actions/workflows/jekyll-gh-pages.yml"><img src="https://github.com/Sourabhjoshi1/Chess-Depth/actions/workflows/jekyll-gh-pages.yml/badge.svg" alt="Deploy status"></a>
  <img src="https://img.shields.io/badge/built%20with-Jekyll-cc0000" alt="Built with Jekyll">
  <img src="https://img.shields.io/badge/code-MIT-4f46e5" alt="MIT licence">
</p>

---

ChessDepth Academy is an online chess academy from Bhopal, India. We teach children (from about age 5) and adults, from first moves to tournament play, in live one-to-one and small-group classes with FIDE-rated coaches, including **GM Daniel Gormally** and **IM Deboushnik De**. Our aim is for students to understand *why* a move is good, not just remember it.

This repository is the whole website: a Jekyll site built and deployed to GitHub Pages by GitHub Actions. Contributions are welcome; see [Contributing](#contributing).

## Contents

- [What's on the site](#whats-on-the-site)
- [Tech stack](#tech-stack)
- [Repository layout](#repository-layout)
- [Community](#community)
- [Tools and generators](#tools-and-generators)
- [Editing and deploying](#editing-and-deploying)
- [Roadmap](#roadmap)
- [Credits](#credits) · [Contributing](#contributing) · [Licence](#licence) · [Contact](#contact)

---

## What's on the site

### The academy

| Page | What it covers | Source |
| --- | --- | --- |
| **Live Classes** | One-to-one (from ₹5,600 / US$90 a month) and group classes of 2 to 4 (₹2,999 / US$60), ten levels in four groups, how to pay | `pages/courses.html` |
| **Curriculum** | Beginner, Intermediate, Advanced and Elite, three stages each, every topic and quiz | `pages/curriculum.html`, `_data/curriculum.yml` |
| **Free demo class** | Booking form with a time picker in the visitor's own time zone (only slots a coach in India can take), linked from the header, footer, courses and every tool page | `pages/demo.html`, `_includes/demo-form.html` |
| **Classes for kids** | A parents' guide: ages, the free demo class, FAQ | `pages/kids.html` |
| **Country pages** | USA and Canada, UK and Europe, UAE, Saudi Arabia, Qatar, Singapore: local class times, US$ fees, hreflang | `pages/regions/`, `_data/regions.yml` |
| **Coaches, About, Register, Contact** | The team, mission, reviews, registration form, careers | `pages/` |
| **Student Area** | Google sign-in, enrolment numbers that unlock quizzes, PDF study material | `pages/student.html`, `assets/js/student.js` |
| **ChessDepth Assistant** | A scripted chat that asks a few questions and recommends a class, with fees and links | `assets/js/assistant.js` |
| **World Championship 2026** | Hub for Sindarov vs Gukesh: every game report, plus the annotated games book | `pages/world-chess-championship-2026.html` |

### Free training tools

| Tool | What it does | Source |
| --- | --- | --- |
| **Chess Lab** | Free for signed-in users until 31 Dec 2026, then US$5 a month or US$50 a year. 81 interactive courses, a positional-play path, a tactics trainer (26,000+ rated Lichess puzzles plus 482 [ChessDepth Originals](https://www.chessdepth.in/lab/originals/)), **Depth Dive** (puzzles get harder until your first mistake), **Depth Sprint** (timed), an endgame trainer against Stockfish, a coordinates trainer, points, levels (Pawn to King) and a progress page | `pages/lab/`, `assets/js/lab/` |
| **Opening courses** | 26 openings for White and Black, each with a main line and 2 to 3 **branches** (63 in total). Learn or practise one line, or play the **Whole opening** with the lines in random order | `assets/lab/openings.json`, `_tools/opening-branches/` |
| **Blindfold trainer** | 10 visualisation drills, a 28-day plan, a daily blindfold puzzle, games against Stockfish, Chess Lab points, the Chess Entropy leaderboard, four printable workbooks | `pages/blindfold.html` |
| **Puzzle of the Day** | A new puzzle every day (India time), easier on Monday, harder by Sunday | `assets/js/daily.js`, `assets/lab/daily.json` |
| **DepthVision** (formerly ChessDepth AI) | Reads a screenshot, book diagram, book page with several diagrams or photo of a printed board and gives a playable board, FEN, the best move and a plain-language explanation of why it works, entirely in the browser | `pages/ai.html`, `assets/js/ai/` |
| **DepthVision versions** | Release history and roadmap; each version is named after a chess piece | `pages/ai-versions.html` |
| **Free resources** | Study roadmap, score sheets, Lichess game analyser, board editor, guides, book list | `pages/lab/resources.html` |

Every board on the site uses one shared component (`assets/js/lab/board.js`): drag or tap to move, legal-move hints and last-move highlights. Dark mode, mobile layouts, structured data and Google Analytics 4 events work across every page.

### DepthVision, in short

The browser finds the board, cuts it into 64 squares and reads each one with two small neural networks (float16 weights, under 0.4 MB each) that check each other, then applies chess rules to tidy the result. A new version is only released if all the real test photos still read perfectly.

- **v0.1 to v0.5** (Nov 2026): first beta, retrained models, automatic grid alignment, best move, a second network trained on 36 piece styles and a more robust board finder.
- **v0.6** (22 Nov 2026): retrained piece network, 57 of 60 unseen test images read perfectly.
- **v0.7** (27 Nov 2026): fine-tune on 896 extra board and piece-style combinations; best move shown automatically with an evaluation bar and arrow; set-up toolbar and Analyse mode (15 Dec).
- **v0.8 Pawn** (Dec 2026): the first named release, when ChessDepth AI became **DepthVision**. Every best move comes with a **"Why this move?"** explanation (captures, forks, pins, discovered attacks, defence, what the main line wins, the plan behind quiet moves), in `assets/js/ai/explain.js`. The same explanations appear in Analyse mode and on the Chess Lab analysis board, which also gained variations, PGN copy, download and import, and saved analyses.
- **v0.9 Knight** (22 Dec 2026, current): a third network (`model3`, v0.7 fine-tuned on 480,000 more squares with arrows, circles, move dots, check glows, board textures, coordinates and phone downscaling) joins the final read; a coordinate reader (`orient`, the four corner squares at 64x64) tells which side is at the bottom; `findBoards` finds every diagram on a book page with a numbered picker; piece-count rules live in `assets/js/ai/decide.js`, shared with the test kit. Perfect boards on the 480-board test set: 389 (v0.8: 351).
- **Next: v1.0 Bishop**, photos of real 3D boards. See [/ai/versions/](https://www.chessdepth.in/ai/versions/).

Test and training kits: `_tools/ai-test/`, `_tools/ai-train/`.

### Shop and content

- **Shop:** 40 products, 15 of them free (Opening Basics, Chess from Zero, Understanding Pawn Structures, blindfold workbooks…), sold through [Gumroad](https://chessdepth.gumroad.com). Source: `_products/`.
  - **Course packs:** the full Academy course for every level as printable PDFs (theory book and practice file for every session, plus the syllabus): Beginner I and II US$19, Intermediate 1 to 3 US$29, Advanced 1 to 3 US$39, Elite US$49.
  - **Also:** worksheet packs, 90-day improvement plans, opening repertoires, puzzle books, the Junior Tournament Chess course, the annotated World Championship 2026, the ChessDepth Club membership and a coach's game review.
  - **Pricing:** prices are in US dollars. Gumroad's purchasing power parity lowers the price automatically for buyers in India and other lower-cost countries; there are no country discount codes.
- **Blog:** 35 articles on improvement, teaching, events and chess news (`_posts/`). Every post ends with a newsletter sign-up and, where it fits, a Chess.com membership box.
- **Newsletter:** sign-up in the footer, in blog posts and after free PDF downloads; subscribers become Gumroad followers (`_includes/newsletter.html`).
- **Chess.com affiliate:** a Chess.com membership box on the AI, blindfold, Chess Lab and blog pages, using [go.chess.com/ChessDepth](https://go.chess.com/ChessDepth) (set in `_config.yml`, disclosed in the terms). Source: `_includes/chesscom-affiliate.html`.
- **For AI assistants:** [`/llms.txt`](https://www.chessdepth.in/llms.txt) and [`/llms-full.txt`](https://www.chessdepth.in/llms-full.txt), built from the site's own pages and FAQs.

---

## Tech stack

- **Jekyll 3** on GitHub Pages (built by GitHub Actions), `permalink: pretty`
- **Tailwind CSS 2.2.19**, trimmed to the classes the site uses, plus hand-written CSS in `assets/css/`
- **Vanilla JavaScript** (ES modules), no framework
- **Firebase** (Google sign-in and Firestore) for the Student Area and Chess Lab; rules in `firebase/firestore.rules`
- **chessboard-element** and **chess.js** for boards, **Stockfish** (WebAssembly) for engine play
- **Python** (python-chess, reportlab, PyTorch) for the generators in `_tools/`
- **Gumroad** for paid products, **Google Analytics 4** for analytics

---

## Repository layout

```
_config.yml          Site settings: contact details, Lab settings, launch offer, analytics, collections
_data/               Navigation, curriculum, regions, reviews, books, jobs, shop categories…
_includes/           Header, footer, SEO/head, structured data, Lab bar, assistant, shared widgets
_layouts/            default, post (blog), product (shop)
_posts/              Blog articles (Markdown)
_products/           One file per shop product
_tools/              Generators and test kits (not published, see below)
pages/               Every page; pages/lab/ is the Chess Lab, pages/regions/ the country pages
assets/css/          site.css, dark.css, pages/*.css, tailwind.min.css (built, committed)
assets/js/           Site scripts; lab/ = Chess Lab, ai/ = ChessDepth AI
assets/lab/          Puzzle shards, daily calendar, opening courses
assets/ai/           AI model weights and example images
downloads/           Free PDFs
firebase/            Firestore security rules
scripts/             make-daily.py (Puzzle of the Day calendar)
llms.txt, llms-full.txt   Summaries for AI assistants (Liquid templates)
```

### Chess Lab trainer, in short

- **Train my weaknesses** (`assets/js/lab/trainer.js`, Tactics page): estimates the student's strength in ten theme groups, relative to their puzzle rating, and picks the next area by Thompson sampling (a bandit). It aims for about 72% clean solves and brings missed puzzles back after 1, 3, 7 and 21 days. It runs in the browser; the estimates are stored in the student's own private progress.
- **Saving progress:** Firestore refuses lists inside lists, so `lab-core.js` saves progress through `pack.js` and reads it back with `unpack()`. Never save progress without it. Failed saves send a `lab_save_error` event to Analytics.
- **Test before publishing:** the site builds locally with `jekyll build -d /tmp/site` (needs `jekyll-redirect-from` and `jekyll-sitemap`). Numbers repeated in several places (81 Lab courses, 15 free PDFs, the current DepthVision version) are in the menu, home page, shop description, `llms.txt` and `llms-full.txt`: change them together.
- **Two tabs or devices:** each change is kept in the browser at once, then saved. If another tab or device has saved in between, `merge.js` joins both sets of changes. Unsaved changes are picked up on the next visit.

---

## Community

- **[ChessDepth club on Chess.com](https://www.chess.com/club/chessdepth):** open to everyone; club announcements and events.
- **ChessDepth Sunday:** a free 5+2 blitz arena in the club, Sundays at 7:00 pm IST.
- **Monthly Prize Arena:** once a month the top three win one-month Chess.com memberships (Diamond, Platinum, Gold), provided by Chess.com. The first is the [December Prize Arena](https://www.chessdepth.in/blog/chessdepth-december-prize-arena-chess-com/) on Sunday 27 December 2026.
- **[WhatsApp community](https://chat.whatsapp.com/FlMZyNdMU9SEyJlKKclmon)** for announcements, and a [Lichess team](https://lichess.org/team/chessdepth).

---

## Tools and generators

Everything in `_tools/` runs locally and is excluded from the published site.

| Folder | What it makes |
| --- | --- |
| `opening-branches/` | Opening branches: edit `branches.txt`, check with `check.py` (legality and Stockfish), then `build.py` writes them into `openings.json` |
| `ai-test/`, `ai-train/` | DepthVision: a Node copy of the browser pipeline, benchmarks, training-data generator and trainer |
| `move-of-the-day/` | The daily "Move of the Day" image for social media (fixed template) |
| `opening-basics/`, `pawn-structures/`, `blindfold-pdfs/`, `score-sheet/` | The free PDF books and sheets |
| `certificates/`, `admission-letter/` | Student certificates and admission letters (real student data is git-ignored) |

---

## Editing and deploying

Day-to-day editing (prices, coaches, products, jobs, Lab settings) is in **[EDITING.md](EDITING.md)**. The main rules:

- **Prices:** class fees are set by hand: one-to-one from ₹5,600 / US$90 (depending on the coach), group ₹2,999 / US$60.
- **Shop products:** one file per product in `_products/`. Text containing a colon must be in double quotes; the deploy stops with a clear message if a product file is broken.
- **Tailwind:** `assets/css/tailwind.min.css` is committed. After adding new Tailwind classes, rebuild it:
  ```
  npx tailwindcss@2.2.19 -c tailwind.config.js -i src/tailwind.css -o assets/css/tailwind.min.css --minify
  ```
- **Daily puzzles:** the calendar runs to 31 Dec 2027; extend it with `python3 scripts/make-daily.py`.
- **Never commit real student data.** `.gitignore` excludes `_tools/**/students/` and `_tools/**/*-private.json`.

**Run locally:** `bundle exec jekyll serve` (needs Ruby and the `github-pages` gem), then open http://localhost:4000.

**Deploy:** every push to `main` runs `.github/workflows/jekyll-gh-pages.yml`, which checks the shop files, builds Tailwind and Jekyll, and publishes to GitHub Pages. In **Settings → Pages**, the source must be **GitHub Actions**.

---

## Roadmap

**Done in Oct–Nov 2026:** Chess Lab and Student Area live with Firebase · Puzzle of the Day · blindfold trainer · ChessDepth AI from v0.1 to v0.7 · opening branches and Whole opening mode · country pages for the USA, UK, Gulf and Singapore · free PDF books · chat assistant.

**Done in Dec 2026:** DepthVision v0.8 Pawn with move explanations and v0.9 Knight (sharper recognition, coordinates, several diagrams per page) · course packs for Beginner I to Elite · free demo class booking with time-zone picker · newsletter · World Championship 2026 hub · Chess.com club, Sunday arenas and monthly prize arenas · Chess.com affiliate box · purchasing power parity pricing in the shop.

**Next:**
- **DepthVision:** v1.0 Bishop (photos of physical boards), then turning book pages and worksheets into puzzle sets
- **Chess Lab:** membership pricing from 1 Jan 2027 (US$5 a month, US$50 a year), more courses, puzzle themes
- **Coach tools:** homework, auto-graded quizzes and progress reports for parents
- **Apps:** ChessDepth for iOS and Android
- **Community:** grow the Chess.com club toward 50+ players per prize arena, and a Daily Puzzle leaderboard

---

## Credits

- Puzzles: [Lichess puzzle database](https://database.lichess.org/#puzzles) (CC0)
- Boards: [chessboard-element](https://github.com/justinfagnani/chessboard-element) (MIT) and [chess.js](https://github.com/jhlywa/chess.js) (BSD-2-Clause)
- Engine: [Stockfish](https://stockfishchess.org/) (GPL-3.0), run in the browser
- AI training images use piece sets from [lichess-org/lila](https://github.com/lichess-org/lila), under their own licences
- Fonts: Poppins and EB Garamond (Google Fonts) · Icons: Font Awesome

## Contributing

Bug reports and ideas are welcome as [GitHub issues](https://github.com/Sourabhjoshi1/Chess-Depth/issues). For pull requests, see [Contributing.md](Contributing.md); security reports go through [SECURITY.md](SECURITY.md).

## Licence

Code: [MIT](LICENSE) © 2026 Sourabh Joshi. Course content, worksheets, books and shop products © ChessDepth Academy, all rights reserved.

## Contact

📞 +91 98230 29262 · ✉️ info@chessdepth.in · 📍 Bhopal, Madhya Pradesh, India · [Instagram](https://www.instagram.com/chessdepth/) · [WhatsApp community](https://chat.whatsapp.com/FlMZyNdMU9SEyJlKKclmon) · [Lichess team](https://lichess.org/team/chessdepth) · [Chess.com club](https://www.chess.com/club/chessdepth)
