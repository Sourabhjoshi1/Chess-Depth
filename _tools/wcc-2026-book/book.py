"""ChessDepth: 'Sindarov vs Gukesh: The 2026 World Championship, All 13 Games Annotated' (PDF product).
Reuses the Junior Tournament Chess layout (jtc.py): preamble, diagrams, boxes."""
import sys, re, glob, os, json
sys.path.insert(0, "/home/claude/jtc")
import chess, chess.pgn, chess.engine
import jtc
from jtc import Book, diagram, X, preamble, check_fen

REPO = "/home/claude/site/repo"
OUT = "/home/claude/wcc/out"; os.makedirs(OUT, exist_ok=True)
jtc.OUT = OUT; jtc.SERIES = "Sindarov vs Gukesh"
TITLE = "Sindarov vs Gukesh"
SUB = "The 2026 World Chess Championship: All 13 Games Annotated"

def tex(s):
    s = s.replace("\\", "/").replace("&", r"\&").replace("%", r"\%").replace("$", r"\$").replace("#", r"\#").replace("_", r"\_")
    s = s.replace("^", "").replace("~", "-").replace("<", "").replace(">", "")
    return s
def clean_comment(c):
    c = re.sub(r"\[%[^\]]*\]", "", c)
    c = c.replace("Stockfish says", "The computer says").replace("Stockfish rates", "The computer rates").replace("Stockfish prefers", "The computer prefers")
    c = c.replace("Stockfish gives", "The computer gives").replace("Stockfish:", "Computer evaluation:").replace("Stockfish", "the computer")
    c = c.replace("the engine move", "the computer's move").replace("engine move", "computer's move")
    c = c.replace("on the Chess.com broadcast", "during the broadcast")
    return re.sub(r"\s+", " ", c).strip()
def md(s):
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    s = tex(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", s)
    s = re.sub(r"\*(.+?)\*", r"\\emph{\1}", s)
    return s
def mv_tex(san): return san.replace("O-O-O", "0-0-0").replace("O-O", "0-0")
NAGS = {1: "!", 2: "?", 3: "!!", 4: "??", 5: "!?", 6: "?!"}

def movetext(node, first=True):
    """mainline from node with comments and one level of variations, as LaTeX."""
    out = []; force = first
    while node.variations:
        main = node.variations[0]; b = node.board()
        no = b.fullmove_number
        num = f"{no}." if b.turn else (f"{no}..." if force else "")
        nag = "".join(NAGS.get(n, "") for n in main.nags)
        out.append(r"\textbf{%s%s%s}" % (num, tex(mv_tex(main.san())), nag))
        force = False
        c = clean_comment(main.comment)
        if c: out.append(r"{\itshape\color{ink2} %s}" % tex(c)); force = True
        for alt in node.variations[1:]:
            ab = node.board(); ano = ab.fullmove_number
            seq = [(f"{ano}." if ab.turn else f"{ano}...") + tex(mv_tex(alt.san())) + "".join(NAGS.get(n, "") for n in alt.nags)]
            ac = clean_comment(alt.comment)
            if ac: seq.append(r"\emph{%s}" % tex(ac))
            n2 = alt
            while n2.variations:
                n3 = n2.variations[0]; bb = n2.board()
                seq.append((f"{bb.fullmove_number}." if bb.turn else "") + tex(mv_tex(n3.san())) + "".join(NAGS.get(n, "") for n in n3.nags))
                if clean_comment(n3.comment): seq.append(r"\emph{%s}" % tex(clean_comment(n3.comment)))
                n2 = n3
            out.append(r"{\small\color{black!70}(%s)}" % " ".join(seq)); force = True
        node = main
    return out, node

ENG = chess.engine.SimpleEngine.popen_uci("/usr/games/stockfish"); ENG.configure({"Threads": 2, "Hash": 256})
CACHE_F = "/home/claude/wcc/evals.json"; CACHE = json.load(open(CACHE_F)) if os.path.exists(CACHE_F) else {}
def top2(fen, depth=22):
    if fen in CACHE: return CACHE[fen]
    b = chess.Board(fen); r = ENG.analyse(b, chess.engine.Limit(depth=depth), multipv=2)
    res = [(b.san(i["pv"][0]), i["score"].pov(b.turn).score(mate_score=10000)) for i in r]
    CACHE[fen] = res; json.dump(CACHE, open(CACHE_F, "w")); return res

SCAN = json.load(open("/home/claude/wcc/scan.json"))
def fmt(cp):
    if cp is None: return ""
    if abs(cp) >= 9000: return "White mates" if cp > 0 else "Black mates"
    if abs(cp) < 5: return "0.0"
    return ("%+.1f" % (cp / 100)).replace("-", "$-$")
def scan_moments(n, g):
    """per game: list of dict(ply, node_before, move_node, best, best_cp, second_cp, after_cp, loss, gap)"""
    out = []; node = g; ply = 0
    while node.variations:
        m = node.variations[0]; d = SCAN.get(f"{n}:{ply}"); nx = SCAN.get(f"{n}:{ply+1}")
        if d and d["top"]:
            b = node.board(); sgn = 1 if b.turn else -1
            best_cp = d["top"][0][1]; sec = d["top"][1][1] if len(d["top"]) > 1 else None
            after = nx["top"][0][1] if nx and nx["top"] else None
            if after is None and m.board().is_checkmate(): after = 10000 * sgn
            loss = (best_cp - after) * sgn if after is not None else 0
            gap = (best_cp - sec) * sgn if sec is not None else 9999
            out.append(dict(ply=ply, nb=node, m=m, best=d["top"][0][0], pv=d["top"][0][2], best_cp=best_cp, after=after, loss=loss, gap=gap, fen=d["fen"]))
        node = m; ply += 1
    return out
def trivial(x):
    b = x["nb"].board()
    if b.is_check() and b.legal_moves.count() <= 3: return True
    prev = x["nb"].move
    if prev is not None:
        pb = x["nb"].parent.board()
        if pb.is_capture(prev):
            bm = b.parse_san(x["best"])
            if bm.to_square == prev.to_square: return True
    return abs(x["best_cp"]) >= 900 and abs(x["after"] or 0) >= 900

def key_moments(g):
    """positions before moves marked ! / !! or praised in the comment; returns [(node_before, move_node)]"""
    ks = []; node = g
    while node.variations:
        m = node.variations[0]; san = m.san(); c = m.comment
        good = any(n in (1, 3) for n in m.nags) or re.search(re.escape(san.rstrip("+#")) + r"[+#]?!", c or "") or re.search(r"\b(only move|winning move|best move)\b", c or "", re.I)
        if good: ks.append((node, m))
        node = m
    return ks

def lessons(post):
    t = open(post).read()
    m = re.search(r"^## Lessons[^\n]*\n(.*?)(?=^## |\Z)", t, re.S | re.M)
    if not m: return []
    out = []
    for line in m.group(1).splitlines():
        line = line.strip()
        mm = re.match(r"^(\d+\.|-)\s+(.*)", line)
        if mm and "Sources" not in line: out.append(md(mm.group(2)))
    return out

def lead(desc):
    parts = re.split(r"(?<=[.!])\s+(?=[A-Z])", desc)
    keep = [p for p in parts if not re.search(r"Stockfish|photos|what it means|checked|reports|Critical moments", p)]
    return md(" ".join(keep))

files = sorted(glob.glob(REPO + "/downloads/wcc-2026-game-*.pgn"), key=lambda x: int(re.search(r"game-(\d+)", x).group(1)))
posts = {int(re.search(r"game-(\d+)-", p).group(1)): p for p in glob.glob(REPO + "/_posts/*world-chess-championship-2026-game-*.md")}
SCORE = ["½–½", "1–1", "1½–1½", "2–2", "3–2", "4–2", "4½–2½", "5–3", "5½–3½", "6–4", "6–5", "7–5", "7½–5½"]

class WBook(Book):
    def front(self):
        self.add(r"""\thispagestyle{empty}
\begin{tikzpicture}[remember picture,overlay]
\fill[ink] (current page.south west) rectangle (current page.north east);
\node[anchor=south east,opacity=0.9] at ($(current page.south east)+(-1.4,4.0)$) {\includegraphics[width=9cm]{KNIGHT}};
\fill[brass] ($(current page.north west)+(2.2,-3.0)$) rectangle ++(1.6,0.08);
\node[anchor=north west,text width=15cm,align=left,text=brass] at ($(current page.north west)+(2.2,-3.4)$)
  {\sffamily\bfseries\small CHESSDEPTH \quad\textbar\quad WORLD CHAMPIONSHIP 2026};
\node[anchor=north west,text width=16.5cm,align=left,text=white] at ($(current page.north west)+(2.15,-4.3)$)
  {\fontsize{40}{44}\selectfont Sindarov\\[-2pt] vs Gukesh};
\node[anchor=north west,text width=14.5cm,align=left,text=white!85!brass] at ($(current page.north west)+(2.2,-7.9)$)
  {\fontsize{17}{21}\selectfont\itshape The 2026 World Chess Championship:\\ all 13 games annotated};
\node[anchor=north west,text width=12cm,align=left] at ($(current page.north west)+(2.2,-10.4)$)
  {{\sffamily\bfseries\Large\color{white}Geneva, 24 November -- 11 December 2026}\\[6pt]{\color{white!75}\large Javokhir Sindarov won 7\textonehalf--5\textonehalf\ to become World Champion}};
\node[anchor=south west,text width=12cm,align=left,text=white!70] at ($(current page.south west)+(2.2,2.2)$)
  {\sffamily\small Every game in full \quad\textbullet\quad Critical moments \quad\textbullet\quad Test yourself};
\node[anchor=south west,text=white] at ($(current page.south west)+(2.2,1.2)$) {\sffamily\scriptsize www.chessdepth.in};
\end{tikzpicture}
\null\newpage""".replace("KNIGHT", jtc._knight()))
        self.add(r"""\thispagestyle{empty}\null\vfill
{\small
\textbf{Sindarov vs Gukesh} \\ The 2026 World Chess Championship: All 13 Games Annotated \\[14pt]
\copyright\ 2026 ChessDepth Academy. All rights reserved. \\[6pt]
Annotations by Sourabh Joshi and the coaches of ChessDepth Academy. The moves, clock times and results are from the official broadcast of the Salesforce FIDE World Championship Match 2026. Evaluations were checked with a chess engine and are given from White's point of view (+1.0 means White is about a pawn better). \\[6pt]
This PDF is for personal use. Coaches may print copies for students in their own class. Please do not share the file online or resell it. \\[10pt]
\textbf{ChessDepth Academy} \\ www.chessdepth.in \quad info@chessdepth.in}
\newpage
{\renewcommand{\contentsname}{\sffamily\bfseries\color{ink}Contents}\tableofcontents}\thispagestyle{plain}\newpage""")

B = WBook(0, TITLE, SUB, "World Championship 2026", paper="a4")
B.front()
B.chapter("Introduction", "The Match", "Thirteen games, three decisive wins for the challenger and one for the champion: how Javokhir Sindarov took the world title from Gukesh D.")
B.p(r"The Salesforce FIDE World Championship Match 2026 was played in Cologny, Geneva, between the defending champion \textbf{Gukesh D} of India and the challenger \textbf{Javokhir Sindarov} of Uzbekistan, winner of the 2026 Candidates Tournament. The match was scheduled for 14 classical games. Sindarov reached 7\textonehalf\ points after Game 13, so the last game was not needed.")
B.p(r"Both players were 20 years old when the match began. Sindarov turned 21 on 8 December, the day he won Game 12. He won three games, two of them with Black; Gukesh won one, Game 11, a 68-move rook endgame; and nine games were drawn.")
rows = []
for i, f in enumerate(files):
    h = chess.pgn.read_headers(open(f)); r = h["Result"]
    res = "Draw" if r == "1/2-1/2" else (("%s won" % h["White"].split(",")[0].replace("Gukesh D", "Gukesh")) if r == "1-0" else ("%s won" % h["Black"].split(",")[0].replace("Gukesh D", "Gukesh")))
    if res != "Draw": res = r"\textbf{%s}" % res
    rows.append([str(i + 1), h["White"].split(",")[0].replace("Gukesh D", "Gukesh"), h["Black"].split(",")[0].replace("Gukesh D", "Gukesh"), tex(h.get("Opening", "").split(":")[0]), res, SCORE[i]])
B.section("Results")
B.table(r"|c|l|l|X|l|c|", ["Game", "White", "Black", "Opening", "Result", "Score (S--G)"], rows)
B.section("How to use this book")
B.items([r"Play through each game on a board. The \textbf{bold} moves are the game; \emph{italic} text is our comment; lines in brackets are alternatives.",
         r"At each diagram, stop and decide what you would play before reading on.",
         r"After every game, read the lessons. They are written for club and tournament players, not only for grandmasters.",
         r"The \textbf{Test yourself} chapter at the end has the critical positions of the match as puzzles, with answers."])

PUZ = []
for i, f in enumerate(files):
    n = i + 1
    g = chess.pgn.read_game(open(f)); h = g.headers
    W = h["White"].split(",")[0].replace("Gukesh D", "Gukesh"); Bk = h["Black"].split(",")[0].replace("Gukesh D", "Gukesh")
    desc = re.search(r'^description:\s*"(.*)"', open(posts[n]).read(), re.M).group(1)
    B.chapter("Game %d" % n, "%s -- %s" % (W, Bk), lead(desc), mark="Game %d" % n)
    plies = sum(1 for _ in g.mainline_moves()); moves = (plies + 1) // 2
    r = h["Result"].replace("1/2-1/2", r"\textonehalf{}--\textonehalf{}").replace("1-0", "1--0").replace("0-1", "0--1")
    B.table(r"|l|X|", ["Game details", ""], [["White", "%s (%s)" % (W, h.get("WhiteElo", ""))], ["Black", "%s (%s)" % (Bk, h.get("BlackElo", ""))],
                                   ["Opening", tex(h.get("Opening", "")) + (" (%s)" % h["ECO"] if h.get("ECO") else "")], ["Date", h["Date"].replace(".", "-")],
                                   ["Result", "%s in %d moves" % (r, moves)], ["Match score", "%s (Sindarov--Gukesh)" % SCORE[i]]])
    km = key_moments(g); SM = scan_moments(n, g)
    # turning points: the biggest evaluation drops, spread through the game
    pick = []; seen = set()
    for x in sorted([x for x in SM if x["loss"] >= 80 and not trivial(x)], key=lambda x: -x["loss"]):
        if all(abs(x["ply"] - p["ply"]) >= 10 for p in pick): pick.append(x)
        if len(pick) == 3: break
    for x in sorted([x for x in SM if not trivial(x) and x["gap"] >= 150 and x["m"].san() == x["best"] and x["ply"] >= 16], key=lambda x: -x["gap"]):
        if len(pick) >= 2: break
        if all(abs(x["ply"] - p["ply"]) >= 10 for p in pick): x = dict(x, label="KEY MOMENT"); pick.append(x)
    pick.sort(key=lambda x: x["ply"])
    if g.root().comment.strip(): B.p(r"{\itshape\color{ink2} %s}" % tex(clean_comment(g.root().comment)))
    # walk the game in chunks, breaking at diagram positions
    node = g; cut = {p['ply']: p for p in pick}
    chunk = []; force = True
    while node.variations:
        if node.ply() in cut and node.ply() > 0:
            if chunk: B.p(" ".join(chunk)); chunk = []
            x = cut[node.ply()]; nb, m = x["nb"], x["m"]; b = nb.board()
            num = f"{b.fullmove_number}." if b.turn else f"{b.fullmove_number}..."
            txt = r"{\sffamily\bfseries\small\color{brass}%s}\par What would you play here? The game continued \textbf{%s}. Then read on." % (x.get("label", "TURNING POINT"), num + tex(mv_tex(m.san())))
            prevtxt = ((f"{nb.parent.board().fullmove_number}." if nb.parent.board().turn else f"{nb.parent.board().fullmove_number}...") + tex(mv_tex(nb.san()))) if nb.parent else "the start"
            B.example(b.fen(), txt, caption="After %s: %s" % (prevtxt, jtc.tomove(b.fen())), flip=(not b.turn))
            force = True
        # one move (plus its comment and variations)
        sub = chess.pgn.Game(); sub.setup(node.board())
        nxt = node.variations[0]
        b = node.board(); no = b.fullmove_number
        num = f"{no}." if b.turn else (f"{no}..." if force else "")
        nag = "".join(NAGS.get(x, "") for x in nxt.nags)
        chunk.append(r"\textbf{%s%s%s}" % (num, tex(mv_tex(nxt.san())), nag)); force = False
        c = clean_comment(nxt.comment)
        if c: chunk.append(r"{\itshape\color{ink2} %s}" % tex(c)); force = True
        for alt in node.variations[1:]:
            ab = node.board(); seq = [(f"{ab.fullmove_number}." if ab.turn else f"{ab.fullmove_number}...") + tex(mv_tex(alt.san())) + "".join(NAGS.get(x, "") for x in alt.nags)]
            if clean_comment(alt.comment): seq.append(r"\emph{%s}" % tex(clean_comment(alt.comment)))
            n2 = alt
            while n2.variations:
                n3 = n2.variations[0]; bb = n2.board()
                seq.append((f"{bb.fullmove_number}." if bb.turn else "") + tex(mv_tex(n3.san())) + "".join(NAGS.get(x, "") for x in n3.nags))
                if clean_comment(n3.comment): seq.append(r"\emph{%s}" % tex(clean_comment(n3.comment)))
                n2 = n3
            chunk.append(r"{\small\color{black!70}(%s)}" % " ".join(seq)); force = True
        node = nxt
    chunk.append(r"\textbf{%s}" % h["Result"].replace("1/2-1/2", r"\textonehalf{}--\textonehalf{}").replace("1-0", "1--0").replace("0-1", "0--1"))
    B.p(" ".join(chunk))
    fb = node.board()
    B.example(fb.fen(), r"The final position of Game %d. %s" % (n, "The game was drawn." if h["Result"] == "1/2-1/2" else ("%s won." % (W if h["Result"] == "1-0" else Bk))), caption="Final position")
    L = lessons(posts[n])
    if L: B.keypoints(L, title="Lessons from Game %d" % n)
    # puzzles: one clear best move (gap >= 150), position not already decided; missed chances first, then only-moves found
    cand = [x for x in SM if not trivial(x) and x["gap"] >= 150 and abs(x["best_cp"]) < 700 and x["ply"] >= 16]
    found = sorted([x for x in cand if x["m"].san() == x["best"]], key=lambda x: -x["gap"])
    chosen = []
    for x in found:
        if len(chosen) == 3: break
        if not all(abs(x["ply"] - c["ply"]) >= 6 for c in chosen): continue
        t = top2(x["fen"])
        if t[0][0] != x["best"] or len(t) < 2 or (t[0][1] - t[1][1]) < 120: continue
        chosen.append(x)
    for x in sorted(chosen, key=lambda x: x["ply"]):
        b = x["nb"].board(); num = f"{b.fullmove_number}." if b.turn else f"{b.fullmove_number}..."
        line = x["pv"]
        if x["m"].san() == x["best"]:
            note = "%s found it in the game." % (W if b.turn else Bk)
        else:
            note = "In the game %s played %s (about %s afterwards)." % (W if b.turn else Bk, num + x["m"].san(), fmt(x["after"]).replace("$-$", "-"))
        PUZ.append(dict(fen=b.fen(), game=n, W=W, Bk=Bk, san=x["best"], num=num, line=line, ev=fmt(x["best_cp"]), note=note))

B.chapter("Test yourself", "Critical Positions", "Critical positions from all thirteen games. In each one there is a single clearly best move, and the player found it at the board. Can you?", mark="Test yourself")
probs = [dict(fen=p["fen"], q=r"Game %d, %s. %s to move." % (p["game"], tex("%s -- %s" % (p["W"], p["Bk"])), "White" if chess.Board(p["fen"]).turn else "Black"), flip=not chess.Board(p["fen"]).turn) for p in PUZ]
B.grid(probs, cols=2, lines=2)
B.chapter("Answers", "Answers", "The best move, the main line and the evaluation (from White's point of view).", mark="Answers")
B.add(r"\begin{enumerate}[label={\sffamily\bfseries\color{brass}\arabic*},leftmargin=1.8em,itemsep=4pt]" + "".join(
    r"\item \textbf{%s%s}. Main line: %s. Evaluation about %s. %s" % (p["num"], tex(mv_tex(p["san"])), tex(mv_tex(p["line"])), p["ev"], tex(p["note"]))
    for p in PUZ) + r"\end{enumerate}")
B.chapter("Afterword", "What the Match Taught Us", "Two 20-year-olds, thirteen hard games, and a new World Champion.", mark="Afterword")
B.p(r"\textbf{Sindarov's defence and speed were unmatched.} In Game 13 he found 46.Nxf7!, 58.Qc2+! and 59.h4! under heavy time pressure, each of them almost the only move. Throughout the match he never gave Gukesh the driver's seat: whenever Gukesh got close, Sindarov had an answer. His three wins came from punishing small mistakes, and his draws came from calm, accurate defence.")
B.p(r"\textbf{Gukesh kept fighting.} Two games down after Game 6, he kept playing for a win, struck back in Game 11 with a must-win rook endgame, and came to the final game ready to fight for 69 moves with Black. In that game the winning move was 56...Bf8, a quiet retreat that is very hard to see with little time on the clock.")
B.keypoints([r"\textbf{Defence wins matches.} Most of Sindarov's points came from calm, accurate defence and punishing small mistakes.",
             r"\textbf{The clock is part of the game.} Several critical moments in this match were decided with only seconds or minutes left.",
             r"\textbf{Quiet moves are the hardest to find.} 56...Bf8 in Game 13 shows that the winning move is not always a check or a capture.",
             r"\textbf{Keep fighting.} Gukesh's win in Game 11 came after two losses, in a long endgame."], title="Four lessons from the match")
path = B.build("Sindarov-vs-Gukesh-WCC-2026-Annotated")
ENG.quit()
print(path, len(PUZ))
