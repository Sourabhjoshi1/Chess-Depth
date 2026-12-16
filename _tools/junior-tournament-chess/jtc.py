"""ChessDepth premium bundle: Junior Tournament Chess (12-week course). Template + helpers.

Builds with XeLaTeX. Boards are drawn as vector PDFs (python-chess SVG -> cairosvg),
so they print sharply and use the ChessDepth colours.
"""
import os, re, sys, hashlib, subprocess, shutil, chess, chess.svg, cairosvg
sys.path.insert(0, "/home/claude/b2/gen")
import cdb2
from cdb2 import pick, analyse, line_text, pz_prepare, check_fen, side, puzzles, VAL

ROOT = "/home/claude/jtc"
OUT = ROOT + "/out"
DIAG = ROOT + "/diag"
os.makedirs(OUT, exist_ok=True); os.makedirs(DIAG, exist_ok=True)

SERIES = "Junior Tournament Chess"
SUB = "The 12-Week Course for Young Tournament Players"
RANGE = "For players rated about 800 to 1500"

# ---------------------------------------------------------------- boards
LIGHT, DARK = "#efe3cc", "#b48c5e"
def diagram(fen, width="0.9\\linewidth", arrows=(), green=(), red=(), yellow=(), flip=None, coords=True, size=360):
    """Vector board. arrows: [("e2","e4")] or [("e2","e4","r")] (g=green, r=red, b=blue)."""
    b = chess.Board(fen if len(fen.split()) > 1 else fen + " w - - 0 1")
    if flip is None: flip = False
    fill = {}
    for s in green: fill[chess.parse_square(s)] = "#7fb069cc"
    for s in yellow: fill[chess.parse_square(s)] = "#f2c14ecc"
    for s in red: fill[chess.parse_square(s)] = "#d1495bcc"
    cols = {"g": "#2e7d32cc", "r": "#c62828cc", "b": "#1f4e9acc"}
    arr = [chess.svg.Arrow(chess.parse_square(a[0]), chess.parse_square(a[1]), color=cols[a[2] if len(a) > 2 else "g"]) for a in arrows]
    svg = chess.svg.board(b, size=size, coordinates=coords, flipped=flip, fill=fill, arrows=arr, borders=False,
                          colors={"square light": LIGHT, "square dark": DARK, "margin": "#ffffff", "coord": "#6b6b6b",
                                  "square light lastmove": LIGHT, "square dark lastmove": DARK})
    if coords:  # keep coordinates on the left and bottom only
        svg = re.sub(r'<g transform="translate\(\d+(?:\.\d+)?, 1\) scale[^>]*>.*?</g>', '', svg)
        svg = re.sub(r'<g transform="translate\(375, \d+(?:\.\d+)?\) scale[^>]*>.*?</g>', '', svg)
        svg = svg.replace('viewBox="0 0 390 390"', 'viewBox="0 15 375 375"')
    h = hashlib.md5(svg.encode()).hexdigest()[:16]
    p = f"{DIAG}/{h}.pdf"
    if not os.path.exists(p): cairosvg.svg2pdf(bytestring=svg.encode(), write_to=p)
    return r"\includegraphics[width=%s]{%s}" % (width, p)

def tomove(fen):
    return "White to move" if (len(fen.split()) < 2 or fen.split()[1] == "w") else "Black to move"

def X(s): return s.replace("#", r"\#").replace("O-O-O", "0-0-0").replace("O-O", "0-0")

# ---------------------------------------------------------------- LaTeX
def preamble(paper):
    geo = ("a4paper,inner=2.3cm,outer=2.1cm,top=2.5cm,bottom=2.4cm" if paper == "a4"
           else "letterpaper,inner=2.3cm,outer=2.2cm,top=2.2cm,bottom=2.2cm")
    return r"""\documentclass[11pt,twoside]{article}
\usepackage[GEO,headheight=15pt,headsep=14pt]{geometry}
\usepackage{fontspec}
\setmainfont{EBGaramond.ttf}[Path=/root/.fonts/,Numbers=OldStyle,ItalicFont=EBGaramond-400i.ttf,BoldFont=EBGaramond-600.ttf,BoldItalicFont=EBGaramond-400i.ttf]
\setsansfont{Poppins}[BoldFont={Poppins Medium}]
\newfontfamily\poppinsbold{Poppins Bold}
\newfontfamily\lining{EBGaramond.ttf}[Path=/root/.fonts/,Numbers=Lining]
\usepackage{xcolor}
\definecolor{ink}{HTML}{1F2547}
\definecolor{ink2}{HTML}{2D3463}
\definecolor{brass}{HTML}{B08A4E}
\definecolor{brasssoft}{HTML}{F4ECDD}
\definecolor{sage}{HTML}{2F6B3A}
\definecolor{sagesoft}{HTML}{E8F2E6}
\definecolor{rust}{HTML}{A8432F}
\definecolor{rustsoft}{HTML}{F8E6E1}
\definecolor{mist}{HTML}{EEF0F6}
\definecolor{body}{HTML}{23252E}
\color{body}
\usepackage{graphicx}
\usepackage{tikz}
\usetikzlibrary{calc,positioning}
\usepackage[most]{tcolorbox}
\usepackage{fancyhdr}
\usepackage{titlesec}
\usepackage{enumitem}
\usepackage{array,tabularx,longtable,booktabs,colortbl,multicol}
\usepackage{microtype}
\usepackage{needspace}
\usepackage{amssymb}
\usepackage[hidelinks]{hyperref}
\usepackage{etoolbox}
\linespread{1.08}
\setlength{\parindent}{0pt}
\setlength{\parskip}{5pt plus 1pt}
\setlist{itemsep=2pt,topsep=3pt,leftmargin=1.3em}
\setlist[itemize]{label={\color{brass}\small$\blacktriangleright$}}
\renewcommand{\arraystretch}{1.25}
\titleformat{\section}{\sffamily\bfseries\Large\color{ink}}{}{0pt}{}
\titlespacing*{\section}{0pt}{18pt}{6pt}
\titleformat{\subsection}{\sffamily\bfseries\large\color{ink2}}{}{0pt}{}
\titlespacing*{\subsection}{0pt}{12pt}{4pt}
\titleformat{\subsubsection}{\sffamily\bfseries\normalsize\color{brass}}{}{0pt}{}
\titlespacing*{\subsubsection}{0pt}{8pt}{2pt}
\pagestyle{fancy}\fancyhf{}
\renewcommand{\headrulewidth}{0pt}
\fancyhead[LE]{\sffamily\scriptsize\color{brass}\MakeUppercase{\booktitle}}
\fancyhead[RO]{\sffamily\scriptsize\color{brass}\MakeUppercase{\leftmark}}
\fancyfoot[LE,RO]{\sffamily\small\color{ink}\thepage}
\fancyfoot[RE,LO]{\sffamily\scriptsize\color{black!45}chessdepth.in}
\fancypagestyle{plain}{\fancyhf{}\fancyfoot[LE,RO]{\sffamily\small\color{ink}\thepage}}
\renewcommand{\sectionmark}[1]{}
% ---------- boxes
\newtcolorbox{coach}[1][Coach's tip]{enhanced,breakable,colback=brasssoft,colframe=brass,boxrule=0pt,leftrule=3pt,arc=2pt,
  left=10pt,right=10pt,top=6pt,bottom=6pt,fonttitle=\sffamily\bfseries\small,coltitle=brass,colbacktitle=brasssoft,
  title={#1},attach title to upper={\par\smallskip}}
\newtcolorbox{tourn}[1][Tournament tip]{enhanced,breakable,colback=mist,colframe=ink,boxrule=0pt,leftrule=3pt,arc=2pt,
  left=10pt,right=10pt,top=6pt,bottom=6pt,fonttitle=\sffamily\bfseries\small,coltitle=ink,colbacktitle=mist,
  title={#1},attach title to upper={\par\smallskip}}
\newtcolorbox{remember}[1][Remember]{enhanced,breakable,colback=sagesoft,colframe=sage,boxrule=0pt,leftrule=3pt,arc=2pt,
  left=10pt,right=10pt,top=6pt,bottom=6pt,fonttitle=\sffamily\bfseries\small,coltitle=sage,colbacktitle=sagesoft,
  title={#1},attach title to upper={\par\smallskip}}
\newtcolorbox{watch}[1][Watch out]{enhanced,breakable,colback=rustsoft,colframe=rust,boxrule=0pt,leftrule=3pt,arc=2pt,
  left=10pt,right=10pt,top=6pt,bottom=6pt,fonttitle=\sffamily\bfseries\small,coltitle=rust,colbacktitle=rustsoft,
  title={#1},attach title to upper={\par\smallskip}}
\newtcolorbox{keypoints}[1][Key points]{enhanced,breakable,colback=white,colframe=ink,boxrule=0.8pt,arc=3pt,
  left=12pt,right=12pt,top=8pt,bottom=8pt,fonttitle=\sffamily\bfseries,coltitle=white,colbacktitle=ink,title={#1}}
\newcommand{\movelabel}[1]{{\sffamily\scriptsize\color{black!60}#1}}
\newcommand{\answerlines}[1]{\par\vspace{2pt}\foreach \i in {1,...,#1}{\noindent\textcolor{black!35}{\rule{\linewidth}{0.4pt}}\par\vspace{9pt}}}
\newcommand{\booktitle}{}
\newcommand{\diagcap}[1]{\par\vspace{1pt}{\sffamily\footnotesize\color{ink}#1}}
\AtBeginDocument{\raggedbottom}
""".replace("GEO", geo)

COPYRIGHT = r"""\thispagestyle{empty}\null\vfill
{\small
\textbf{%s} \\ %s \\[4pt]
%s \\[14pt]
\copyright\ 2026 ChessDepth Academy. All rights reserved. \\[6pt]
This PDF is for personal and family use. Teachers and coaches may print copies for the students in their own class. Please do not share the file online or resell it. \\[6pt]
Written by the coaches of ChessDepth Academy, an online chess academy teaching students in India, the United States, the United Kingdom, Singapore and beyond. Every position in this bundle has been checked move by move. If you think you have found a mistake, please write to us and we will put it right. \\[10pt]
\textbf{ChessDepth Academy} \\ www.chessdepth.in \quad info@chessdepth.in}
\newpage
"""

def _knight():
    p = DIAG + "/cover-knight.pdf"
    if not os.path.exists(p):
        svg = chess.svg.piece(chess.Piece.from_symbol("N"), size=400)
        svg = (svg.replace("fill:#ffffff", "fill:#2D3463").replace("stroke:#000000", "stroke:#B08A4E")
                  .replace("fill:#000000", "fill:#B08A4E").replace('stroke="#000"', 'stroke="#B08A4E"').replace('stroke-width="1.5"', 'stroke-width="0.9"'))
        cairosvg.svg2pdf(bytestring=svg.encode(), write_to=p)
    return p

def cover(book_no, book_name, tagline, paper):
    """Full-bleed cover drawn with TikZ."""
    # decorative board pattern, bottom right
    sq = []
    for r in range(8):
        for c in range(8):
            if (r + c) % 2 == 0:
                sq.append(r"\fill[white,opacity=%.3f] (%.2f,%.2f) rectangle ++(1.05,1.05);" % (0.035 + 0.012 * ((r * 3 + c * 5) % 5), c * 1.05, r * 1.05))
    pattern = "\n".join(sq)
    return r"""\thispagestyle{empty}
\begin{tikzpicture}[remember picture,overlay]
\fill[ink] (current page.south west) rectangle (current page.north east);
\begin{scope}[shift={($(current page.south east)+(-8.0,1.2)$)},rotate=0]
%s
\end{scope}
\node[anchor=south east,opacity=0.9] at ($(current page.south east)+(-1.4,4.2)$) {\includegraphics[width=9.5cm]{KNIGHT}};
\fill[brass] ($(current page.north west)+(2.2,-3.0)$) rectangle ++(1.6,0.08);
\node[anchor=north west,text width=15cm,align=left,text=brass] at ($(current page.north west)+(2.2,-3.4)$)
  {\sffamily\bfseries\small CHESSDEPTH ACADEMY \quad\textbar\quad BOOK %d OF 5};
\node[anchor=north west,text width=16.5cm,align=left,text=white] at ($(current page.north west)+(2.15,-4.3)$)
  {\fontsize{40}{44}\selectfont Junior Tournament\\[-2pt] Chess};
\node[anchor=north west,text width=15cm,align=left,text=white!85!brass] at ($(current page.north west)+(2.2,-7.9)$)
  {\fontsize{17}{21}\selectfont\itshape The 12-Week Course for Young Tournament Players};
\node[anchor=north west,text width=13cm,align=left] at ($(current page.north west)+(2.2,-10.0)$)
  {\tikz{\fill[brass,rounded corners=3pt] (0,0) rectangle (0.32,0.32);}\hspace{8pt}{\sffamily\bfseries\Large\color{white}%s}\\[6pt]
   {\color{white!75}\large %s}};
\node[anchor=south west,text width=12cm,align=left,text=white!70] at ($(current page.south west)+(2.2,2.2)$)
  {\sffamily\small %s\\[3pt] Ages 7 to 16 \quad\textbullet\quad Printable \quad\textbullet\quad Full answers};
\node[anchor=south west,text=white] at ($(current page.south west)+(2.2,1.2)$) {\sffamily\scriptsize www.chessdepth.in};
\end{tikzpicture}
\null\newpage
""".replace("KNIGHT", _knight()) % (pattern, book_no, book_name, tagline, RANGE)

class Book:
    def __init__(self, no, name, tagline, short, paper="a4"):
        self.no, self.name, self.tagline, self.short, self.paper = no, name, tagline, short, paper
        self.parts = []
    def add(self, s): self.parts.append(s)
    def p(self, s): self.add(s + "\n\n")
    def front(self, toc=True, intro=None):
        self.add(cover(self.no, self.name, self.tagline, self.paper))
        self.add(COPYRIGHT % (SERIES, SUB, "Book %d of 5: %s" % (self.no, self.name)))
        if intro: self.add(intro)
        if toc:
            self.add(r"{\renewcommand{\contentsname}{\sffamily\bfseries\color{ink}Contents}\tableofcontents}\thispagestyle{plain}\newpage")
    # ---------- structure
    def chapter(self, label, title, lead, goals=None, mark=None):
        """chapter opener on a fresh right-hand page."""
        self.add(r"\clearpage\markboth{%s}{%s}" % (mark or title, mark or title))
        self.add(r"\phantomsection\addcontentsline{toc}{section}{%s: %s}" % (label, title))
        self.add(r"""\thispagestyle{plain}
\vspace*{0.4cm}
{\sffamily\bfseries\small\color{brass}\MakeUppercase{%s}}\par\vspace{2pt}
{\color{brass}\rule{1.4cm}{1.5pt}}\par\vspace{10pt}
{\fontsize{30}{34}\selectfont\color{ink}%s\par}\vspace{12pt}
{\large\itshape\color{ink2}%s\par}\vspace{10pt}""" % (label, title, lead))
        if goals:
            self.add(r"\begin{tcolorbox}[enhanced,colback=mist,colframe=mist,arc=3pt,left=12pt,right=12pt,top=8pt,bottom=8pt]{\sffamily\bfseries\small\color{ink}THIS WEEK YOU WILL}\par\smallskip\begin{itemize}"
                     + "".join(r"\item " + g for g in goals) + r"\end{itemize}\end{tcolorbox}")
    def section(self, t): self.add(r"\needspace{10\baselineskip}\section*{%s}" % t)
    def sub(self, t): self.add(r"\needspace{8\baselineskip}\subsection*{%s}" % t)
    def subsub(self, t): self.add(r"\needspace{6\baselineskip}\subsubsection*{%s}" % t)
    def items(self, its, enum=False):
        e = "enumerate" if enum else "itemize"
        self.add(r"\begin{%s}" % e + "".join(r"\item " + i for i in its) + r"\end{%s}" % e)
    def box(self, kind, text, title=None):
        self.add(r"\begin{%s}%s%s\end{%s}" % (kind, "[%s]" % title if title else "", text, kind))
    def coach(self, t, title=None): self.box("coach", t, title)
    def tourn(self, t, title=None): self.box("tourn", t, title)
    def remember(self, t, title=None): self.box("remember", t, title)
    def watch(self, t, title=None): self.box("watch", t, title)
    def keypoints(self, pts, title="Key points"):
        self.add(r"\needspace{8\baselineskip}\begin{keypoints}[%s]\begin{enumerate}[label={\sffamily\bfseries\color{brass}\arabic*},leftmargin=1.6em]" % title
                 + "".join(r"\item " + x for x in pts) + r"\end{enumerate}\end{keypoints}")
    def table(self, spec, header, rows, head_color="ink"):
        env, w = ("tabularx", r"{\linewidth}") if "X" in spec else ("tabular", "")
        self.add(r"\par\noindent\begin{%s}%s{%s}\rowcolor{%s}%s\\ " % (env, w, spec, head_color, " & ".join(r"\textcolor{white}{\sffamily\bfseries\small %s}" % h for h in header))
                 + "".join(r"\rowcolor{%s}" % ("mist" if i % 2 else "white") + " & ".join(r) + r"\\ " for i, r in enumerate(rows)) + r"\end{%s}\par\medskip" % env)
    # ---------- diagrams
    def example(self, fen, text, caption=None, **kw):
        """board left (42%), text right"""
        check_fen(fen)
        cap = caption if caption is not None else tomove(fen)
        self.add(r"\par\needspace{17\baselineskip}\noindent\begin{minipage}[t]{0.42\linewidth}\vspace{0pt}%s\diagcap{%s}\end{minipage}\hfill\begin{minipage}[t]{0.54\linewidth}\vspace{2pt}%s\end{minipage}\par\medskip"
                 % (diagram(fen, "\\linewidth", **kw), cap, text))
    def example_wide(self, fen, text, caption=None, **kw):
        check_fen(fen)
        cap = caption if caption is not None else tomove(fen)
        self.add(r"\par\needspace{22\baselineskip}\begin{center}%s\diagcap{%s}\end{center}%s\par" % (diagram(fen, "0.52\\linewidth", **kw), cap, text))
    def two(self, a, b):
        """two boards side by side: each (fen, caption, kw)"""
        cells = []
        for fen, cap, kw in (a, b):
            check_fen(fen)
            cells.append(r"\begin{minipage}[t]{0.47\linewidth}\centering %s\diagcap{%s}\end{minipage}" % (diagram(fen, "0.92\\linewidth", **kw), cap))
        self.add(r"\par\needspace{16\baselineskip}\noindent" + r"\hfill".join(cells) + r"\par\medskip")
    def grid(self, probs, cols=2, lines=2, start=1, width=None):
        """problem grid: probs = list of dict(fen, q). numbered from start."""
        w = {2: "0.47", 3: "0.31"}[cols]
        rows = [probs[i:i + cols] for i in range(0, len(probs), cols)]
        n = start
        for r in rows:
            cells = []
            for pz in r:
                check_fen(pz["fen"])
                kw = {k: pz[k] for k in ("arrows", "green", "red", "yellow", "flip") if k in pz}
                cells.append(r"\begin{minipage}[t]{%s\linewidth}\vspace{0pt}%s\par\vspace{3pt}{\sffamily\bfseries\small\color{brass}%d\enspace}{\small %s}%s\end{minipage}"
                             % (w, diagram(pz["fen"], "\\linewidth", **kw), n, pz["q"], r"\answerlines{%d}" % lines if lines else ""))
                n += 1
            while len(cells) < cols: cells.append(r"\begin{minipage}[t]{%s\linewidth}\end{minipage}" % w)
            self.add(r"\par\noindent" + r"\hfill".join(cells) + r"\par\vspace{10pt}")
        return n
    def newpage(self): self.add(r"\newpage")
    def clearpage(self): self.add(r"\clearpage")
    # ---------- build
    def build(self, name):
        tex = preamble(self.paper) + r"\renewcommand{\booktitle}{%s}" % (SERIES + " · " + self.short) + "\n\\begin{document}\n" + "\n".join(self.parts) + "\n\\end{document}\n"
        d = os.path.join(OUT, "tex"); os.makedirs(d, exist_ok=True)
        stem = name + ("" if self.paper == "a4" else "-Letter")
        p = os.path.join(d, stem + ".tex"); open(p, "w").write(tex)
        for _ in range(2):
            r = subprocess.run(["xelatex", "-interaction=nonstopmode", "-halt-on-error", "-output-directory", d, p], capture_output=True, text=True)
        if r.returncode:
            log = open(os.path.join(d, stem + ".log"), errors="ignore").read()
            raise RuntimeError(stem + "\n" + "\n".join(l for l in log.splitlines() if l.startswith("!") or l.startswith("l."))[:3000])
        dst = os.path.join(OUT, stem + ".pdf"); os.replace(os.path.join(d, stem + ".pdf"), dst)
        return dst

# ---------------------------------------------------------------- puzzle helpers
def sol_text(x):
    """'1.Nxe5! Qxe5 2.Bf4' style line from a picked puzzle"""
    t = line_text(x["fen"], x["sol"])
    return t

def first(x): return X(x["sol"][0])

def outcome_note(x):
    """a short phrase about what the line wins, from material + mate"""
    b = chess.Board(x["fen"]); me = b.turn
    m0 = sum(VAL[p.piece_type] * (1 if p.color == me else -1) for p in b.piece_map().values())
    for s in x["sol"]: b.push_san(s)
    if b.is_checkmate(): return "and it is checkmate"
    m1 = sum(VAL[p.piece_type] * (1 if p.color == me else -1) for p in b.piece_map().values())
    d = m1 - m0
    if d >= 8: return "winning the queen"
    if d >= 4: return "winning a rook" if d < 6 else "winning a lot of material"
    if d >= 2: return "winning a piece"
    if d >= 1: return "winning a pawn"
    return "with a winning position"
