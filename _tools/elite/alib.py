"""ChessDepth Academy - Advanced course generator (theory book + daily practice), same template as Beginner II."""
import sys; sys.path.insert(0, "/home/claude/b2/gen")
import cdb2
from cdb2 import *
from b2lib import best_item, X, S, fill, pad
cdb2.OUT = OUT = "/home/claude/adv/out"
class ABook(Book):
    def __init__(self, course, n, title, kind, short=None):
        super().__init__(n, title, kind, short)
        self.head = self.head.replace("Beginner II Session", course + " Session").replace("Beginner II Course", course + " Course")
    def build(self, name):
        cdb2.OUT = OUT; return super().build(name)
class EBook(ABook):
    """Elite: four deeper problems a day, two boards per row, more room to write."""
    def practice_cover(self, days):
        self.headbox("How to use this practice file")
        self.add(r"""\begin{itemize}\item Do \textbf{one day at a time}: four deep problems a day for five days.
\item Solve without moving the pieces. Write your candidate moves first, then the main line of each one to the end.
\item Write your evaluation of the final position (winning, better, equal or worse) before you check the answer key.
\item If a line goes wrong, find the exact move where your calculation broke down.\end{itemize}\vspace{8pt}""")
        rows = "".join(f"{i+1} & {d} & \\hfill/ 4\\\\\\hline " for i, d in enumerate(days))
        self.add(r"\noindent\begin{tabular}{|l|p{4.6cm}|p{2cm}|}\hline\textbf{Day}&\textbf{Topic}&\textbf{Score}\\\hline " + rows + r"\textbf{Total} & & \hfill/ 20\\\hline\end{tabular}")
    def day(self, i, title, intro, probs):
        assert len(probs) == 4, (title, len(probs))
        self.newpage()
        self.add(r"\section*{Day %d: %s}" % (i, title))
        self.add(r"\noindent\textbf{Date:} \rule{2.8cm}{0.4pt}\hfill\textbf{Score:} \rule{1.4cm}{0.4pt} \ / 4\par\smallskip " + intro + r"\par\medskip")
        cells = []
        for k, p in enumerate(probs):
            cdb2.check_fen(p["fen"], p.get("kings", True))
            kw = {x: p[x] for x in ("green", "red", "letters", "yellow", "arrows", "flip") if x in p}
            cells.append(r"\begin{minipage}[t]{0.47\linewidth}\centering %s\\[3pt]\raggedright\small\textbf{%d.} %s%s\end{minipage}" % (
                cdb2.board(p["fen"], 21, **kw), k + 1, p["q"], r"\answerrule" * 3))
        self.add(r"\noindent" + r"\hfill".join(cells[:2]) + r"\par\vspace{14pt}\noindent" + r"\hfill".join(cells[2:]) + r"\par")
        self.answers = getattr(self, "answers", [])
        self.answers.append((i, title, [p["a"] for p in probs]))
SRC = ""
def second(fen, depth=18):
    r = analyse(fen, depth, 2); return r
def ev(s):
    if s.is_mate(): return ("mate in %d" % abs(s.mate())) if s.mate() > 0 else ("mated in %d" % abs(s.mate()))
    if abs(s.score()) >= 900: return "winning" if s.score() > 0 else "losing"
    return "%+.1f" % (s.score() / 100)
import json as _j, os as _os
_CF = "/home/claude/adv/pickcache.json"
def pickc(key, theme, n, **kw):
    c = _j.load(open(_CF)) if _os.path.exists(_CF) else {}
    if key in c: return c[key]
    r = pick(theme, n, **kw); c[key] = r; _j.dump(c, open(_CF, "w")); return r
def threat(fen, depth=18):
    """opponent's best move if it were their turn (None if side to move is in check)"""
    b = chess.Board(fen)
    if b.is_check(): return None
    b.push(chess.Move.null()); r = analyse(b.fen(), depth, 1)[0]
    s = r[1]; strong = (s.is_mate() and s.mate() > 0) or (not s.is_mate() and s.score() >= 150)
    if not strong: return None
    return (r[0] if b.turn else "..." + r[0]), r[2]
def ln(x): return line_text(x["fen"], x["sol"])
def item(x, q, lines=2):
    return dict(fen=x["fen"], q=q.format(s=S(x["fen"])), a=rf"\textbf{{{X(x['sol'][0])}}}. {ln(x)}.", lines=lines)
def thr_item(x, q="{s} to move. First find your opponent's threat, then the best move."):
    d = item(x, q); th = threat(x["fen"])
    if th: d["a"] = rf"Threat: \textbf{{{X(th[0])}}}. Best: " + d["a"]
    elif chess.Board(x["fen"]).is_check(): d["a"] = r"You are in check, so first find the safest way out. Best: " + d["a"]
    return d
def cmp_item(x, k=2):
    fen = x["fen"]; r = analyse(fen, 18, k); ms = sorted(m for m, _, _ in r)
    q = rf"{S(fen)} to move. Compare " + ", ".join(rf"\textbf{{{X(m)}}}" for m in ms[:-1]) + rf" and \textbf{{{X(ms[-1])}}}. Which one is best, and why?"
    others = "; ".join(rf"\textbf{{{X(m)}}} {ev(s)}" for m, s, _ in r[1:])
    return dict(fen=fen, q=q, lines=2, a=rf"\textbf{{{X(r[0][0])}}} is best ({ev(r[0][1])}): {ln(x)}. Others: {others}.")
def longer(n): return lambda st, so, p=None: len(so) >= n
