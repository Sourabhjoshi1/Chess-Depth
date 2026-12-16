"""Shared bits: pools split, narration, positions built from moves."""
import json, chess
from jtc import *
from cdb2 import attacked_by_moved, PN

def pool(w):
    return json.load(open(f"{ROOT}/pools/w{w:02d}.json"))

def split(w):
    """examples (5), your-turn (6), workbook days (5 x 6) for week w. Deterministic."""
    P = pool(w)
    topics = []
    for x in P:
        if x["topic"] not in topics: topics.append(x["topic"])
    by = {t: sorted([x for x in P if x["topic"] == t], key=lambda x: x["rating"]) for t in topics}
    def rr(k):
        out = []
        while len(out) < k:
            for t in topics:
                if by[t] and len(out) < k: out.append(by[t].pop(0))
        return out
    ex = rr(5); yt = rr(6)
    rest = sorted([x for t in topics for x in by[t]], key=lambda x: x["rating"])
    assert len(rest) >= 30, (w, len(rest))
    rest = rest[:30]
    days = [sorted(rest[i::5], key=lambda x: x["rating"]) for i in range(5)]
    # make day 1 easiest .. day 5 hardest overall
    days.sort(key=lambda d: sum(x["rating"] for x in d))
    return ex, yt, days

def num_first(x):
    """first move with its move number, e.g. 1...Nf2+"""
    return line_text(x["fen"], x["sol"][:1])

def narrate(x):
    """Accurate plain-English explanation of a picked puzzle's solution."""
    fen, sol = x["fen"], x["sol"]
    b = chess.Board(fen); me = b.turn
    m = b.parse_san(sol[0])
    piece = PN[b.piece_type_at(m.from_square)]
    to = chess.square_name(m.to_square)
    cap = b.piece_at(m.to_square)
    if b.is_en_passant(m): cap = chess.Piece(chess.PAWN, not me)
    chk = b.gives_check(m)
    b2 = b.copy(); b2.push(m)
    tg = [(t, s) for t, s in attacked_by_moved(fen, sol[0]) if (VAL[t] >= 3 and t != chess.KING)]
    if cap: tg = [z for z in tg if z[1] != to]
    parts = []
    if m.promotion:
        what = "promotes to a " + PN[m.promotion]
        parts.append(("The pawn " + ("captures on %s and " % to if cap else "") + what))
    elif sol[0] in ("O-O", "O-O-O"):
        parts.append("Castling brings the rook into play")
    elif cap:
        parts.append("The %s takes the %s on %s" % (piece, PN[cap.piece_type], to))
    else:
        parts.append("The %s goes to %s" % (piece, to))
    if b2.is_checkmate():
        s = parts[0] + ", and it is checkmate."
        return s
    if chk and tg: parts.append("gives check and attacks " + tlist2(tg))
    elif chk: parts.append("gives check")
    elif tg: parts.append("attacks " + tlist2(tg))
    s = parts[0] + (" and " + " and ".join(parts[1:]) if len(parts) > 1 else "") + "."
    if len(sol) > 1:
        s += " The full line is " + line_text(fen, sol) + ", " + outcome_note(x) + "."
    else:
        s += " " + outcome_note(x).capitalize() + "."
    return s

def tlist2(ts):
    names = ["the %s on %s" % (PN[t], s) for t, s in sorted(ts, key=lambda z: -VAL[z[0]])]
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]

def answer(x):
    """answer-key line: the main line with the key move in bold, then what it wins"""
    lt = line_text(x["fen"], x["sol"]).split(" ", 1)
    a = r"\textbf{%s}" % lt[0] + (" " + lt[1] if len(lt) > 1 else "")
    note = outcome_note(x).replace("and it is checkmate", "checkmate")
    return a + r" \textit{(%s)}" % note

def pos(moves, fen=chess.STARTING_FEN):
    b = chess.Board(fen)
    for t in moves.split():
        t = t.split(".")[-1]
        if t: b.push_san(t)
    return b.fen()

def ev(fen, depth=22):
    """engine score in pawns from White's point of view (mate as +/-99)"""
    r = analyse(fen, depth, 1)[0][1]
    b = chess.Board(fen)
    s = r if b.turn else -r
    if s.is_mate(): return 99 if s.mate() > 0 else -99
    return s.score() / 100

def q_for(x):
    t = tomove(x["fen"])
    if x["sol"][-1].endswith("#") and len(x["sol"]) <= 5:
        n = (len(x["sol"]) + 1) // 2
        return t + ". Mate in %s." % {1: "one", 2: "two", 3: "three"}[n]
    return t + ". Find the best move."
