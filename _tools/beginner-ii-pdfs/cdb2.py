"""ChessDepth Academy - Beginner II (Advanced Beginner) generator: theory book + daily practice, same template as Beginner I."""
import os, re, subprocess, chess

OUT = "/home/claude/b2/out"
os.makedirs(OUT, exist_ok=True)

PRE = r"""\documentclass[11pt,a4paper]{article}
\usepackage[a4paper,margin=2.2cm,top=2.4cm,bottom=2.4cm,headheight=14pt]{geometry}
\usepackage[T1]{fontenc}
\usepackage{lmodern}
\usepackage{xcolor}
\usepackage{chessboard}
\usepackage{fancyhdr}
\usepackage{array,tabularx,longtable}
\usepackage{enumitem}
\usepackage{titlesec}
\usepackage{microtype}
\usepackage{needspace}
\usepackage{amssymb}
\definecolor{cdnavy}{HTML}{2C3E5C}
\definecolor{cdslate}{HTML}{4A5E80}
\definecolor{cdbox}{HTML}{EEF2F7}
\definecolor{cdgreen}{HTML}{E2F6E2}
\definecolor{cdred}{HTML}{FDE3E3}
\definecolor{cdmark}{HTML}{9EE89E}
\setlength{\parindent}{0pt}
\setlength{\parskip}{3pt}
\titleformat{\section}{\large\bfseries\color{cdnavy}}{}{0pt}{}[\vspace{1pt}{\color{black}\titlerule}]
\titlespacing*{\section}{0pt}{14pt}{10pt}
\titleformat{\subsection}{\normalsize\bfseries\color{cdslate}}{}{0pt}{}
\titlespacing*{\subsection}{0pt}{12pt}{6pt}
\setlist{nosep,leftmargin=*}
\setchessboard{showmover=false}
\pagestyle{fancy}
\fancyhf{}
\renewcommand{\headrulewidth}{0.5pt}
\renewcommand{\footrulewidth}{0.5pt}
\newcommand{\cdbox}[3]{\par\smallskip\noindent\colorbox{#1}{\parbox{\dimexpr\linewidth-2\fboxsep}{\vspace{2pt}#2 #3\vspace{2pt}}}\par\smallskip}
\newcommand{\answerrule}{\par\vspace{6pt}\noindent\rule{\linewidth}{0.4pt}}
"""

def esc(s):
    return s

def board(fen, size=14, green=(), red=(), letters=None, yellow=(), arrows=(), flip=False):
    pos = fen.split()[0]
    o = [f"setfen={pos} w - - 0 1", f"boardfontsize={size}pt"]
    if flip: o.append("inverse")
    if green: o += ["pgfstyle=color", "color=cdmark", "colorbackfields={%s}" % ",".join(green)]
    if yellow: o += ["pgfstyle=color", "color=yellow!70", "colorbackfields={%s}" % ",".join(yellow)]
    if letters:
        o.append("pgfstyle=text")
        for sq, t in letters.items():
            o += [r"text=\bfseries\sffamily\large %s" % t, f"markfield={sq}"]
    if red: o += ["pgfstyle=border", "color=red", "linewidth=0.12em", "markfields={%s}" % ",".join(red)]
    if arrows:
        o += ["pgfstyle=straightmove", "arrow=to", "color=blue!70", "linewidth=0.15em", "markmoves={%s}" % ",".join(f"{a}-{b}" for a, b in arrows)]
    return r"\chessboard[%s]" % ", ".join(o)

def check_fen(fen, kings=True):
    b = chess.Board(fen if len(fen.split()) > 1 else fen + " w - - 0 1")
    if kings:
        st = b.status()
        bad = st & ~(chess.STATUS_BAD_CASTLING_RIGHTS | chess.STATUS_INVALID_EP_SQUARE)
        if bad: raise ValueError(f"illegal position {fen}: {st!r}")
    else:
        for sq in chess.SquareSet(b.pawns):
            if chess.square_rank(sq) in (0, 7): raise ValueError(f"pawn on back rank {fen}")
    return b

class Book:
    def __init__(self, n, title, kind, short=None):
        self.n, self.title, self.kind = n, title, kind
        hdr = short or title
        self.parts = []
        sub = "Theory Book" if kind == "theory" else "Daily Practice"
        tail = "" if kind == "theory" else " -- Practice"
        self.head = (PRE + r"""\fancyhead[L]{\textbf{ChessDepth Academy} -- \emph{Beginner II Session %d: %s%s}}
\fancyhead[R]{\thepage}
\fancyfoot[L]{\small www.chessdepth.in}
\fancyfoot[R]{\small info@chessdepth.in}
\begin{document}
\begin{center}{\LARGE\bfseries\color{cdnavy} Session %d: %s}\\[3pt]{\color{cdslate}\itshape Beginner II Course $\cdot$ %s}\end{center}
\vspace{8pt}
\noindent\begin{tabularx}{\linewidth}{@{}lX@{\hspace{1.2cm}}lX@{}}
\textbf{Student Name:} & \hrulefill & \textbf{Date:} & \hrulefill\\[10pt]
\textbf{Batch:} & \hrulefill & \textbf{Scholar No.:} & \hrulefill
\end{tabularx}
\vspace{6pt}
""" % (n, hdr, tail, n, title, sub))

    def add(self, s): self.parts.append(re.sub(r'\\par(?=[A-Z(\\])', r'\\par ', s))
    def box(self, label, text, color="cdbox"): self.add(r"\cdbox{%s}{\textbf{%s}}{%s}" % (color, label, text))
    def headbox(self, label): self.add(r"\par\smallskip\noindent\colorbox{cdbox}{\parbox{\dimexpr\linewidth-2\fboxsep}{\vspace{3pt}\textbf{\color{cdnavy}%s}\vspace{3pt}}}\par\smallskip" % label)
    def learn(self, items):
        self.headbox("In this session you will learn")
        self.add(r"\begin{itemize}" + "".join(r"\item " + i for i in items) + r"\end{itemize}\vspace{6pt}")
    def keywords(self, rows):
        self.add(r"\subsection*{Key words}\noindent\begin{tabularx}{\linewidth}{|l|X|}\hline\textbf{Word}&\textbf{Meaning}\\\hline " +
                 "".join(f"{w} & {m}\\\\\\hline " for w, m in rows) + r"\end{tabularx}")
    def section(self, t): self.add(r"\needspace{14\baselineskip}\section*{%s}" % t)
    def sub(self, t): self.add(r"\needspace{12\baselineskip}\subsection*{%s}" % t)
    def para(self, t): self.add(t + r"\par")
    def items(self, its, enum=False):
        e = "enumerate" if enum else "itemize"
        self.add(r"\begin{%s}" % e + "".join(r"\item " + i for i in its) + r"\end{%s}" % e)
    def diag(self, fen, text, kings=True, size=16, **kw):
        check_fen(fen, kings)
        self.add(r"\par\noindent\begin{minipage}[c]{0.38\linewidth}%s\end{minipage}\hfill\begin{minipage}[c]{0.57\linewidth}%s\end{minipage}\par\medskip" % (board(fen, size, **kw), text))
    def diag2(self, a, b, kings=True):
        """two boards side by side, each (fen, caption, kw)"""
        cells = []
        for fen, cap, kw in (a, b):
            check_fen(fen, kings)
            cells.append(r"\begin{minipage}[t]{0.47\linewidth}\centering %s\\[2pt]\small %s\end{minipage}" % (board(fen, 13, **kw), cap))
        self.add(r"\par\noindent" + r"\hfill".join(cells) + r"\par\medskip")
    def table(self, spec, header, rows):
        env, w = ("tabularx", r"{\linewidth}") if "X" in spec else ("tabular", "")
        self.add(r"\noindent\begin{%s}%s{%s}\hline %s\\\hline " % (env, w, spec, " & ".join(r"\textbf{%s}" % h for h in header)) +
                 "".join(" & ".join(r) + r"\\\hline " for r in rows) + r"\end{%s}\par\smallskip" % env)
    def summary(self, pts, qs, ans):
        self.section("Summary")
        self.items(pts, enum=True)
        self.headbox("Check yourself")
        self.items(qs, enum=True)
        self.add(r"\smallskip{\small\emph{Answers:} " + r"\quad ".join(f"{i+1}. {a}" for i, a in enumerate(ans)) + "}")
    def newpage(self): self.add(r"\newpage")

    # ---------- practice ----------
    def practice_cover(self, days):
        self.headbox("How to use this practice file")
        self.add(r"""\begin{itemize}\item Do \textbf{one day at a time}: six problems a day for five days.
\item Read each question carefully and look at the letters and numbers around the board.
\item Write your answers neatly on the lines. Then check them with the answer key at the back and write your score.
\item If you get a problem wrong, read that part of the theory book again.\end{itemize}\vspace{8pt}""")
        rows = "".join(f"{i+1} & {d} & \\hfill/ 6\\\\\\hline " for i, d in enumerate(days))
        self.add(r"\noindent\begin{tabular}{|l|p{4.2cm}|p{2cm}|}\hline\textbf{Day}&\textbf{Topic}&\textbf{Score}\\\hline " + rows + r"\textbf{Total} & & \hfill/ 30\\\hline\end{tabular}")
    def day(self, i, title, intro, probs):
        assert len(probs) == 6, (title, len(probs))
        self.newpage()
        self.add(r"\section*{Day %d: %s}" % (i, title))
        self.add(r"\noindent\textbf{Date:} \rule{2.8cm}{0.4pt}\hfill\textbf{Score:} \rule{1.4cm}{0.4pt} \ / 6\par\smallskip " + intro + r"\par\medskip")
        cells = []
        for k, p in enumerate(probs):
            check_fen(p["fen"], p.get("kings", True))
            kw = {x: p[x] for x in ("green", "red", "letters", "yellow", "arrows", "flip") if x in p}
            lines = p.get("lines", 1)
            cells.append(r"\begin{minipage}[t]{0.31\linewidth}%s\\[2pt]\small\raggedright\textbf{%d.} %s%s\end{minipage}" % (
                board(p["fen"], 14, **kw), k + 1, p["q"], r"\answerrule" * lines))
        self.add(r"\noindent" + r"\hfill".join(cells[:3]) + r"\par\vspace{18pt}\noindent" + r"\hfill".join(cells[3:]) + r"\par")
        self.answers = getattr(self, "answers", [])
        self.answers.append((i, title, [p["a"] for p in probs]))
    def answer_key(self, nxt):
        self.newpage()
        self.add(r"\section*{Answer Key}\small\titlespacing*{\subsection}{0pt}{8pt}{3pt}")
        for i, t, ans in self.answers:
            self.add(r"\subsection*{Day %d: %s}\begin{enumerate}" % (i, t) + "".join(r"\item " + a for a in ans) + r"\end{enumerate}")
        self.add(r"\par\vspace{18pt plus 1fill}\begin{center}\rule{4cm}{0.4pt}\\[4pt]{\small\color{cdslate}\itshape %s}\end{center}" % nxt)

    def build(self, name):
        tex = self.head + "\n".join(self.parts) + "\n\\end{document}\n"
        d = os.path.join(OUT, "tex"); os.makedirs(d, exist_ok=True)
        p = os.path.join(d, name + ".tex"); open(p, "w").write(tex)
        for _ in range(2):
            r = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "-output-directory", d, p], capture_output=True, text=True)
        if r.returncode:
            log = open(os.path.join(d, name + ".log")).read()
            raise RuntimeError(name + "\n" + "\n".join(l for l in log.splitlines() if l.startswith("!") or "l." in l)[:2000])
        os.replace(os.path.join(d, name + ".pdf"), os.path.join(OUT, name + ".pdf"))
        return os.path.join(OUT, name + ".pdf")

# ---------- chess helpers for checking answers ----------
def B(fen, turn="w"):
    f = fen if len(fen.split()) > 1 else f"{fen} {turn} - - 0 1"
    return chess.Board(f)
def mates_in_one(fen, turn="w"):
    b = B(fen, turn); out = []
    for m in b.legal_moves:
        b.push(m)
        if b.is_checkmate(): out.append(m)
        b.pop()
    return out
def sans(b, moves): return sorted(b.san(m) for m in moves)

import chess.engine
def analyse(fen, depth=20, multipv=3):
    b = chess.Board(fen)
    e = chess.engine.SimpleEngine.popen_uci("/usr/games/stockfish")
    try:
        r = e.analyse(b, chess.engine.Limit(depth=depth), multipv=multipv)
    finally:
        e.quit()
    return [(b.san(i["pv"][0]), i["score"].pov(b.turn), b.variation_san(i["pv"][:8])) for i in r]

VAL = {chess.PAWN: 1, chess.KNIGHT: 3, chess.BISHOP: 3, chess.ROOK: 5, chess.QUEEN: 9, chess.KING: 0}
NAME = {chess.PAWN: "pawn", chess.KNIGHT: "knight", chess.BISHOP: "bishop", chess.ROOK: "rook", chess.QUEEN: "queen", chess.KING: "king"}
def material(fen):
    b = chess.Board(fen)
    w = sum(VAL[p.piece_type] for p in b.piece_map().values() if p.color)
    k = sum(VAL[p.piece_type] for p in b.piece_map().values() if not p.color)
    return w, k
def hanging(fen, color):
    """pieces of `color` attacked by the other side and not defended"""
    b = chess.Board(fen); out = []
    for sq, p in b.piece_map().items():
        if p.color == color and p.piece_type != chess.KING and b.is_attacked_by(not color, sq) and not b.is_attacked_by(color, sq):
            out.append(chess.square_name(sq))
    return sorted(out)
def attdef(fen, sq):
    b = chess.Board(fen); s = chess.parse_square(sq); p = b.piece_at(s)
    return len(b.attackers(not p.color, s)), len(b.attackers(p.color, s))
def best(fen, depth=18, n=2):
    return analyse(fen, depth, n)
def see(fen, sq):
    """static exchange on square sq for the side to move (gain in points), simple swap algorithm"""
    b = chess.Board(fen); s = chess.parse_square(sq)
    def sm(b):
        att = [a for a in b.attackers(b.turn, s) if chess.Move(a, s) in b.legal_moves or chess.Move(a, s, chess.QUEEN) in b.legal_moves]
        if not att: return 0
        a = min(att, key=lambda x: VAL[b.piece_type_at(x)] or 100)
        v = VAL[b.piece_type_at(s)] if b.piece_at(s) else 0
        mv = chess.Move(a, s, chess.QUEEN if b.piece_type_at(a) == chess.PAWN and chess.square_rank(s) in (0, 7) else None)
        b.push(mv); g = v - sm(b); b.pop()
        return max(0, g)
    att = [a for a in b.attackers(b.turn, s)]
    if not att: return 0
    a = min(att, key=lambda x: VAL[b.piece_type_at(x)] or 100)
    v = VAL[b.piece_type_at(s)]
    b.push(chess.Move(a, s)); g = v - sm(b); b.pop()
    return g
def fastest(fen, depth=16):
    """all first moves that mate fastest, and the mate distance"""
    b = chess.Board(fen); n = b.legal_moves.count()
    e = chess.engine.SimpleEngine.popen_uci("/usr/games/stockfish")
    try:
        r = e.analyse(b, chess.engine.Limit(depth=depth), multipv=n)
    finally:
        e.quit()
    ms = [(i["score"].pov(b.turn).mate(), i["pv"][0]) for i in r if i["score"].pov(b.turn).mate() and i["score"].pov(b.turn).mate() > 0]
    if not ms: return None, []
    m = min(x[0] for x in ms)
    return m, sorted(b.san(x[1]) for x in ms if x[0] == m)
def box(fen):
    """squares the black king can reach without crossing squares attacked by White (white king ignored as a wall? no: all white attacks)"""
    b = chess.Board(fen); k = b.king(chess.BLACK); seen = {k}; todo = [k]
    while todo:
        s = todo.pop()
        for t in chess.SquareSet(chess.BB_KING_ATTACKS[s]):
            if t not in seen and not b.is_attacked_by(chess.WHITE, t) and not b.piece_at(t):
                seen.add(t); todo.append(t)
    return sorted(chess.square_name(s) for s in seen)
START = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
def pos(moves, fen=START):
    b = chess.Board(fen)
    for m in moves.split():
        if m[0].isdigit(): m = m.split(".")[-1]
        if m: b.push_san(m)
    return b.fen()
def cp_of(fen, san, depth=16):
    b = chess.Board(fen); b.push_san(san)
    r = analyse(b.fen(), depth, 1)[0][1]
    return -r.score(mate_score=10000)

import json as _json
_PZ = None
def puzzles():
    global _PZ
    if _PZ is None:
        _PZ = []; seen = set()
        for f in sorted(_glob.glob("/home/claude/site/repo/assets/lab/puzzles/shards/r*.json")) + [f"/home/claude/site/repo/assets/lab/puzzles/{lv}.json" for lv in ("beginner", "intermediate", "advanced")]:
            d = _json.load(open(f)); ps = d["puzzles"] if isinstance(d, dict) else d
            for p in ps:
                if p[0] not in seen: seen.add(p[0]); _PZ.append(p)
    return _PZ
import fcntl as _fcntl
USEDFILE = "/home/claude/b2/used.txt"
def _used_now():
    try: return set(open(USEDFILE).read().split())
    except FileNotFoundError: return set()
def _mark(pid, fen0):
    with open(USEDFILE, "a") as f:
        _fcntl.flock(f, _fcntl.LOCK_EX); f.write(pid + " " + fen0 + "\n"); _fcntl.flock(f, _fcntl.LOCK_UN)
def pz_prepare(p):
    """returns (fen after opponent's move, list of SAN solution moves incl. replies)"""
    pid, fen, moves, rating, themes = p
    b = chess.Board(fen); ms = moves.split()
    b.push(chess.Move.from_uci(ms[0])); start = b.fen(); sol = []
    for u in ms[1:]:
        m = chess.Move.from_uci(u); sol.append(b.san(m)); b.push(m)
    return start, sol
def line_text(fen, sol):
    b = chess.Board(fen); out = []; n = b.fullmove_number; first = True
    for s in sol:
        if b.turn == chess.WHITE: out.append(f"{b.fullmove_number}.{s}")
        elif first: out.append(f"{b.fullmove_number}...{s}")
        else: out.append(s)
        b.push_san(s); first = False
    return " ".join(out).replace("#", r"\#").replace("O-O-O", "0-0-0").replace("O-O", "0-0")
def attacked_by_moved(fen, san):
    b = chess.Board(fen); m = b.parse_san(san); b.push(m); to = m.to_square; me = not b.turn
    out = []
    for s in b.attacks(to):
        pc = b.piece_at(s)
        if pc and pc.color != me and (pc.piece_type == chess.KING or VAL[pc.piece_type] >= 3 or True):
            out.append((pc.piece_type, chess.square_name(s)))
    return out
import glob as _glob
SEENF = set()
for _f in _glob.glob('/home/claude/beg/out/tex/*.tex'):
    for _m in re.findall(r'setfen=(\S+) ', open(_f).read()): SEENF.add(_m)
def pick(theme, n, rmin=600, rmax=1500, maxlen=3, exclude=(), need=None, gap=150, used=set()):
    res = []; G = _used_now()
    for p in sorted(puzzles(), key=lambda p: p[3]):
        if theme not in p[4].split() or not (rmin <= p[3] <= rmax) or p[0] in used or p[0] in exclude or p[0] in G: continue
        start, sol = pz_prepare(p)
        if len(sol) > maxlen or start.split()[0] in SEENF or start.split()[0] in G: continue
        if need and not need(start, sol, p): continue
        r = analyse(start, 16, 2)
        if r[0][0] != sol[0]: continue
        s1 = r[0][1]; s2 = r[1][1] if len(r) > 1 else None
        if s1.is_mate() and s1.mate() > 0: okgap = not (s2 and s2.is_mate() and s2.mate() > 0)
        else:
            v1 = s1.score(); v2 = s2.score(mate_score=10000) if s2 else -10000
            okgap = v1 is not None and v1 >= 150 and v1 - v2 >= gap
        if not okgap: continue
        if p[0] in _used_now(): continue
        used.add(p[0]); SEENF.add(start.split()[0]); _mark(p[0], start.split()[0]); res.append(dict(id=p[0], fen=start, sol=sol, rating=p[3], themes=p[4]))
        if len(res) >= n: break
    return res
PN = {chess.PAWN: "pawn", chess.KNIGHT: "knight", chess.BISHOP: "bishop", chess.ROOK: "rook", chess.QUEEN: "queen", chess.KING: "king"}
def mover(fen, san):
    b = chess.Board(fen); m = b.parse_san(san); return b.piece_type_at(m.from_square)
def targets(fen, san, minval=3):
    return [(t, s) for t, s in attacked_by_moved(fen, san) if t == chess.KING or VAL[t] >= minval]
def side(fen): return "White" if chess.Board(fen).turn else "Black"
def tlist(ts):
    names = [f"the {PN[t]} on {s}" for t, s in sorted(ts, key=lambda x: (x[0] != chess.KING, -VAL[x[0]]))]
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]
def outcome(fen, depth=24):
    """'win' for side to move, 'loss', or 'draw' using Stockfish thresholds"""
    r = analyse(fen, depth, 1)[0][1]
    if r.is_mate(): return "win" if r.mate() > 0 else "loss"
    v = r.score()
    return "win" if v > 600 else "loss" if v < -600 else "draw" if abs(v) < 80 else "unclear"
def move_outcomes(fen, depth=22):
    b = chess.Board(fen); res = {}
    e = chess.engine.SimpleEngine.popen_uci("/usr/games/stockfish")
    try:
        for m in b.legal_moves:
            c = b.copy(); c.push(m)
            if c.is_game_over():
                res[b.san(m)] = "win" if c.is_checkmate() else "draw"; continue
            r = e.analyse(c, chess.engine.Limit(depth=depth))["score"].pov(c.turn)
            if r.is_mate(): o = "loss" if r.mate() > 0 else "win"
            else:
                v = r.score(); o = "loss" if v > 600 else "win" if v < -600 else "draw" if abs(v) < 80 else "unclear"
            res[b.san(m)] = o
    finally:
        e.quit()
    return res
def open_files(fen):
    b = chess.Board(fen); out = []
    for f in range(8):
        if not any(chess.square_file(s) == f for s in b.pieces(chess.PAWN, chess.WHITE) | b.pieces(chess.PAWN, chess.BLACK)): out.append("abcdefgh"[f])
    return out
def half_open(fen, color):
    b = chess.Board(fen); out = []
    for f in range(8):
        own = any(chess.square_file(s) == f for s in b.pieces(chess.PAWN, color)); opp = any(chess.square_file(s) == f for s in b.pieces(chess.PAWN, not color))
        if not own and opp: out.append("abcdefgh"[f])
    return out
def isolated(fen, color):
    b = chess.Board(fen); ps = list(b.pieces(chess.PAWN, color)); files = {chess.square_file(s) for s in ps}
    return sorted(chess.square_name(s) for s in ps if (chess.square_file(s) - 1 not in files) and (chess.square_file(s) + 1 not in files))
