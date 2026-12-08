from cdb2 import *

N, T = 1, "Level Check and Loose Pieces"
USED = set()

def loose(fen, color, minval=1):
    """pieces of `color` (not the king) that are not defended at all"""
    b = chess.Board(fen); out = []
    for sq, p in b.piece_map().items():
        if p.color == color and p.piece_type != chess.KING and VAL[p.piece_type] >= minval and not b.is_attacked_by(color, sq):
            out.append((p.piece_type, chess.square_name(sq)))
    return sorted(out, key=lambda x: (-VAL[x[0]], x[1]))

def names(ps): return tlist(ps) if ps else "none"

# ---------------- theory ----------------
t = Book(N, T, "theory")
t.learn([r"what Beginner II is about, and a short \textbf{level check} on Beginner I;",
         r"the difference between a \textbf{hanging} piece and a \textbf{loose} piece;",
         r"why \textbf{loose pieces drop off};",
         r"how moving a defender can leave one of your own pieces hanging;",
         r"the \textbf{``Is it safe?''} check to use before every move."])
t.keywords([("Hanging piece", "A piece that is attacked and not defended. It can be taken for free."),
            ("Loose piece", "A piece that is not defended, even if nothing attacks it yet."),
            ("Defended", "Protected by another piece, so a capture can be answered by a recapture."),
            ("Blunder", "A bad mistake, often leaving a piece hanging or missing a mate."),
            ("Safety check", "A quick look at both sides' loose and hanging pieces before you move.")])
t.box("Welcome to Beginner II.", r"You already know how every piece moves, the basic checkmates, your first openings and the first tactics. In this course we make your play \textbf{safer} and \textbf{sharper}: fewer pieces given away, more mates found, and a plan in every game.")
t.newpage()

t.section("1. Hanging Pieces")
H = "4k3/8/8/3b4/8/8/8/3RK3 w - - 0 1"
assert hanging(H, chess.BLACK) == ["d5"]
t.diag(H, r"The rook on d1 attacks the bishop on d5, and \textbf{nothing defends it}. The bishop is \textbf{hanging}.\par"
       r"White simply plays \textbf{Rxd5} and wins 3 points for free.\par"
       r"At this level, most games are decided by hanging pieces. Before every move, look for them on \textbf{both} sides of the board.",
       arrows=[("d1", "d5")], red=["d5"])

t.section("2. Loose Pieces Drop Off")
L = "4k3/1p6/2n5/8/6b1/8/8/4K3 w - - 0 1"
assert loose(L, chess.BLACK, 3) == [(chess.BISHOP, "g4")]
t.diag(L, r"Nothing attacks Black's pieces yet. But the bishop on g4 is \textbf{loose}: no black piece defends it. The knight on c6 is defended by the pawn on b7.\par"
       r"A loose piece is not lost yet, but it is a \textbf{target}. Strong players have a saying: \emph{loose pieces drop off}.",
       red=["g4"], green=["c6"])
Q = "4k3/8/8/n6b/8/8/3Q4/4K3 w - - 0 1"
assert {s for _, s in targets(Q, "Qd5")} >= {"a5", "h5"} and sorted(loose(Q, chess.BLACK)) == sorted([(chess.BISHOP, "h5"), (chess.KNIGHT, "a5")])
assert not B(pos("Qd5", Q)).is_attacked_by(chess.BLACK, chess.D5)
t.diag(Q, r"Here the knight on a5 and the bishop on h5 are \textbf{both loose}.\par"
       r"\textbf{Qd5!} attacks both of them along the 5th rank. Black can save only one, and White wins a piece.\par"
       r"Two loose pieces are a gift for a \textbf{double attack}.",
       arrows=[("d2", "d5")], red=["a5", "h5"])
t.newpage()

t.section("3. Do Not Move Your Defender")
D = "4r1k1/8/8/4B3/3P4/8/8/6K1 w - - 0 1"
assert hanging(D, chess.WHITE) == [] and hanging(pos("d5", D), chess.WHITE) == ["e5"]
t.diag(D, r"The black rook attacks the bishop on e5, but the pawn on d4 \textbf{defends} it.\par"
       r"If White carelessly plays \textbf{d5?}, the pawn no longer defends e5, and Black takes the bishop with \textbf{...Rxe5}.\par"
       r"When a piece moves, ask: \emph{what was it defending?}",
       red=["e5"], green=["d4"], arrows=[("e8", "e5")])

t.section("4. The ``Is It Safe?'' Check")
t.para(r"Before every move, ask these four questions. It takes ten seconds and saves many games.")
t.items([r"\textbf{What does my opponent's last move attack?} Look at every square the moved piece now hits.",
         r"\textbf{Are any of my pieces hanging or loose?} Defend them or move them.",
         r"\textbf{Are any of my opponent's pieces hanging or loose?} Can I take one, or attack two at once?",
         r"\textbf{After my move, is everything still safe?} Is the moved piece defended? Did it stop defending something?"], enum=True)
t.box("Tip.", r"Count \textbf{attackers} and \textbf{defenders} on a square. If the enemy has more attackers than you have defenders, the piece is in danger. You will learn to count longer exchanges in Session 2.")

t.section("5. Level Check")
t.para(r"The first day of your practice file is a short test on Beginner I: mates, forks, pins and discovered attacks. Do it without help, then check your score. It shows your coach what to review before we go further.")
t.newpage()
t.summary([r"A hanging piece is attacked and not defended: it can be taken for free.",
           r"A loose piece is not defended, even if nothing attacks it yet.",
           r"Loose pieces drop off: they are perfect targets for forks and double attacks.",
           r"When you move a piece, check what it was defending.",
           r"Look for hanging and loose pieces on \textbf{both} sides of the board.",
           r"Use the four-question ``Is it safe?'' check before every move."],
          [r"What is a hanging piece?", r"What is a loose piece?", r"Why are two loose pieces dangerous?",
           r"In Section 3, why is d5 a mistake?", r"What is the first question of the ``Is it safe?'' check?"],
          ["Attacked and not defended", "Not defended (even if not attacked yet)", "One double attack can win one of them",
           "The pawn stops defending the bishop on e5", "What does my opponent's last move attack?"])
t.build("S01_Level_Check_and_Loose_Pieces_Theory")

# ---------------- practice ----------------
p = Book(N, T, "practice")
p.practice_cover(["Level Check", "Hanging Pieces", "Find the Loose Pieces", "Is the Capture Safe?", "Mixed Review"])
src = r" \textit{(Positions from real games, Lichess puzzle database.)}"

def best_item(x, q=None):
    fen, sol = x["fen"], x["sol"]; s = side(fen)
    return dict(fen=fen, q=q or rf"{s} to move. Find the best move.", a=rf"\textbf{{{sol[0].replace('#', chr(92) + '#')}}}" + (rf". {line_text(fen, sol)}." if len(sol) > 1 else "."))

# Day 1: level check on Beginner I
C = [best_item(x, rf"{side(x['fen'])} to move. Mate in one.") for x in pick("mateIn1", 2, rmax=1100, maxlen=1, used=USED)]
C += [best_item(x, rf"{side(x['fen'])} to move. Win material with a fork.") for x in pick("fork", 2, rmax=1100, maxlen=3, used=USED)]
C += [best_item(x, rf"{side(x['fen'])} to move. Use a pin to win material.") for x in pick("pin", 1, rmax=1300, maxlen=3, used=USED)]
C += [best_item(x, rf"{side(x['fen'])} to move. Find the discovered attack.") for x in pick("discoveredAttack", 1, rmax=1200, maxlen=3, used=USED)]
p.day(1, "Level Check", r"A short test on Beginner I. Work alone and do not move the pieces." + src, C)

# Day 2: hanging pieces
def take_free(start, sol, p):
    b = chess.Board(start); m = b.parse_san(sol[0]); return b.is_capture(m) and "=" not in sol[0] and not any(x.endswith('#') for x in sol) and VAL[b.piece_type_at(m.to_square) or chess.PAWN] >= 3
def hang_item(x):
    fen, sol = x["fen"], x["sol"]; b = chess.Board(fen); m = b.parse_san(sol[0]); cap = b.piece_type_at(m.to_square)
    mate = sol[-1].endswith('#')
    what = (r"takes the %s on %s and it is \textbf{checkmate}" % (PN[cap], chess.square_name(m.to_square))) if mate and len(sol) == 1 else ("wins the %s on %s" % (PN[cap], chess.square_name(m.to_square)))
    tail = (rf"{line_text(fen, sol)}" + (", and it is mate." if mate else ".")) if len(sol) > 1 else ""
    return dict(fen=fen, q=rf"{side(fen)} to move. Which piece is hanging? Take it.",
                a=rf"\textbf{{{sol[0].replace('#', chr(92) + '#')}}} {what}. " + tail)
C = [hang_item(x) for x in pick("hangingPiece", 6, rmax=1200, maxlen=3, need=take_free, used=USED)]
p.day(2, "Hanging Pieces", r"One enemy piece is hanging. Find it and take it." + src, C)

# Day 3: find the loose pieces (both colours)
def loose_positions(n, color):
    out = []
    for pz in sorted(puzzles(), key=lambda q: q[3]):
        if pz[0] in USED or not (600 <= pz[3] <= 1300): continue
        start, sol = pz_prepare(pz)
        if start.split()[0] in SEENF: continue
        L = loose(start, color, 3)
        if 1 <= len(L) <= 2 and len(chess.Board(start).piece_map()) <= 22:
            USED.add(pz[0]); SEENF.add(start.split()[0]); out.append((start, L))
        if len(out) >= n: break
    return out
C = []
for fen, L in loose_positions(3, chess.WHITE) :
    C.append(dict(fen=fen, q=r"Name every \textbf{White} knight, bishop, rook or queen that is \textbf{not defended}.", a=rf"{names(L)[0].upper() + names(L)[1:]}."))
for fen, L in loose_positions(3, chess.BLACK):
    C.append(dict(fen=fen, q=r"Name every \textbf{Black} knight, bishop, rook or queen that is \textbf{not defended}.", a=rf"{names(L)[0].upper() + names(L)[1:]}."))
p.day(3, "Find the Loose Pieces", r"Look at every piece of the colour asked. Which ones have no defender? (Pawns and kings do not count here.)" + src, C)

# Day 4: is the capture safe?
e = chess.engine.SimpleEngine.popen_uci("/usr/games/stockfish")
def ev(b):
    r = e.analyse(b, chess.engine.Limit(depth=14))["score"].pov(b.turn); return r.score(mate_score=10000)
def capture_q(want_safe, n):
    out = []
    for pz in sorted(puzzles(), key=lambda q: q[3]):
        if len(out) >= n: break
        if pz[0] in USED or not (600 <= pz[3] <= 1400): continue
        start, sol = pz_prepare(pz)
        if start.split()[0] in SEENF: continue
        b = chess.Board(start)
        for m in b.legal_moves:
            if not b.is_capture(m) or b.is_en_passant(m) or m.promotion or b.gives_check(m): continue
            tgt = b.piece_type_at(m.to_square); mv = b.piece_type_at(m.from_square)
            if VAL[mv] <= VAL[tgt] or VAL[tgt] < 1: continue  # only captures of a cheaper piece, where defence matters
            g = see(start, chess.square_name(m.to_square))
            if b.piece_type_at(min(b.attackers(b.turn, m.to_square), key=lambda x: VAL[b.piece_type_at(x)] or 100)) != mv: continue
            base = ev(b); c = b.copy(); c.push(m); after = -ev(c)
            if want_safe and g >= VAL[tgt] and not c.attackers(c.turn, m.to_square) and after >= base - 60 and after > 0:
                res = "Yes. Nothing can recapture, so it wins %d point%s." % (VAL[tgt], "" if VAL[tgt] == 1 else "s")
            elif not want_safe and g < 0 and after <= base - 200 and after < -150:
                rec = c.attackers(c.turn, m.to_square); rp = min(rec, key=lambda x: VAL[c.piece_type_at(x)] or 100)
                res = "No. The %s on %s takes back, so you give %d for %d." % (PN[c.piece_type_at(rp)], chess.square_name(rp), VAL[mv], VAL[tgt])
            else: continue
            san = b.san(m)
            USED.add(pz[0]); SEENF.add(start.split()[0])
            out.append(dict(fen=start, q=rf"{side(start)} to move. Is \textbf{{{san}}} safe? Write Yes or No, and why.", a=rf"\textbf{{{san}}}: {res}", lines=2))
            break
    return out
C = capture_q(True, 3) + capture_q(False, 3)
import random; random.seed(1); random.shuffle(C)
e.quit()
p.day(4, "Is the Capture Safe?", r"Count attackers and defenders on the square before you capture. A capture is only good if you do not lose more than you win." + src, C)

# Day 5: mixed review
C = [hang_item(x) for x in pick("hangingPiece", 4, rmin=900, rmax=1500, maxlen=3, need=take_free, used=USED)]
C += [best_item(x, rf"{side(x['fen'])} to move. Find a queen move that attacks two things at once.") for x in pick("fork", 2, rmin=900, rmax=1500, maxlen=3,
      need=lambda st, so, p: mover(st, so[0]) == chess.QUEEN and len(targets(st, so[0])) >= 2 and not any(x.endswith('#') for x in so), used=USED)]
p.day(5, "Mixed Review", r"Use the ``Is it safe?'' check. Find the free piece or the double attack." + src, C)
p.answer_key("Next session: counting exchanges.")
p.build("S01_Level_Check_and_Loose_Pieces_Practice")
print("ok", len(USED))
