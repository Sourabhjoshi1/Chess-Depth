from b2lib import *

N, T = 3, "Mate in One: Find Every Check"
U = set()

def checks(fen):
    b = chess.Board(fen); return sorted(b.san(m) for m in b.legal_moves if b.gives_check(m))
def mates(fen):
    return sans(chess.Board(fen), mates_in_one(fen, "w" if chess.Board(fen).turn else "b"))

t = Book(N, T, "theory", short="Mate in One")
t.learn([r"how to \textbf{list every check} in a position;",
         r"how to find the king's \textbf{escape squares};",
         r"how a mate \textbf{covers} every escape square;",
         r"why a check is not always a mate."])
t.keywords([("Check", "An attack on the king."),
            ("Checkmate", "Check, and the king has no way out: no escape square, no block, no capture."),
            ("Escape square", "An empty (or enemy-occupied) square next to the king that is not attacked."),
            ("Cover", "To attack a square so the king cannot go there.")])
t.box("Remember.", r"Strong players look at \textbf{every} check, even the ones that look silly. Checks are forcing: the opponent must answer them.")
t.newpage()

t.section("1. List Every Check")
D1 = "6k1/R4ppp/8/8/8/1Q6/5PPP/6K1 w - - 0 1"
c1, m1 = checks(D1), mates(D1)
assert [z.rstrip("+#") for z in c1] == ["Qb8", "Qxf7", "Ra8"] and m1 == ["Qb8#", "Ra8#"], (c1, m1)
t.diag(D1, r"White has \textbf{three} checks: \textbf{Qb8}, \textbf{Ra8} and \textbf{Qxf7+}.\par"
       r"Qxf7+ is only a check: the king escapes to h8.\par"
       r"Qb8 and Ra8 are both \textbf{checkmate}. The king cannot go to h8, because after it moves the queen or rook still attacks h8 along the 8th rank. The 7th rank is covered by the rook on a7 and blocked by Black's own pawns.",
       arrows=[("b3", "b8"), ("a7", "a8")])
t.section("2. Find the Escape Squares")
D2 = "7k/8/6K1/8/8/8/8/1Q6 w - - 0 1"
assert mates(D2) == ["Qb8#"] and "Qh1+" in checks(D2)
t.diag(D2, r"The black king on h8 has three neighbours: \textbf{g8}, \textbf{g7} and \textbf{h7}. The white king already covers g7 and h7.\par"
       r"\textbf{Qh1+?} is check, but the king escapes to \textbf{g8}.\par"
       r"\textbf{Qb8\#!} gives check \emph{and} covers g8. That is checkmate.", green=["g8"], red=["g7", "h7"], arrows=[("b1", "b8")])
t.newpage()
t.section("3. The Three Ways Out of Check")
t.para(r"Before you say ``mate'', check all three ways out of check:")
t.items([r"\textbf{Move} the king: is there an escape square?",
         r"\textbf{Block} the check: can a piece step in between? (Not possible against a knight or a check from the next square.)",
         r"\textbf{Capture} the checking piece: is it defended?"], enum=True)
D3 = "r1bqkb1r/pppp1ppp/2n2n2/4p2Q/2B1P3/8/PPPP1PPP/RNB1K1NR w KQkq - 4 4"
assert mates(D3) == ["Qxf7#"]
t.diag(D3, r"Scholar's mate, which you know from Beginner I. \textbf{Qxf7\#}: the queen gives check, the bishop on c4 \textbf{defends} it so the king cannot capture, nothing can block, and the king has no escape square.\par"
       r"A queen supported by another piece, right next to the king, is one of the most common mates.", arrows=[("h5", "f7"), ("c4", "f7")])
t.section("4. A Routine for Every Move")
t.items([r"Write down (in your head) \textbf{every check} you have.",
         r"For each one, ask the three questions: move, block, capture.",
         r"If one of them is mate, play it!",
         r"Then do the same for your \textbf{opponent}: does he have a mate in one against you?"], enum=True)
t.newpage()
t.summary([r"Look at every check, even the ones that seem silly.",
           r"For each check, test the three ways out: move, block, capture.",
           r"A mate must cover every escape square.",
           r"A check is not a mate if the king can escape, block or capture.",
           r"A queen next to the king, defended by another piece, is a common mate.",
           r"Always check your opponent's checks too."],
          [r"What are the three ways out of check?", r"Why is Qh1+ in Section 2 not mate?", r"In Scholar's mate, why can't the king take the queen?"],
          ["Move the king, block, capture", "The king escapes to g8", "The bishop on c4 defends f7"])
t.build("S03_Mate_in_One_Theory")

p = Book(N, T, "practice", short="Mate in One")
p.practice_cover(["Count the Checks", "Queen Mates", "Rook Mates", "Knight, Bishop and Pawn", "Black to Move"])
def count_item(x):
    fen, sol = x["fen"], x["sol"]; c = checks(fen); m = mates(fen)
    return dict(fen=fen, q=rf"{S(fen)} to move. How many checks are there? Which one is mate?",
                a=rf"{len(c)} checks: {', '.join(X(z) for z in c)}. Mate: \textbf{{{', '.join(X(z) for z in m)}}}.", lines=2)
C = [count_item(x) for x in pick("mateIn1", 6, rmin=600, rmax=1100, maxlen=1, used=U,
                                need=lambda st, so, p: 3 <= len(checks(st)) <= 6 and len(mates(st)) == 1)]
p.day(1, "Count the Checks", r"Write down every check first. Then find the one that is mate." + SRC, C)
C = [mate_item(x) for x in pick("mateIn1", 6, rmin=600, rmax=1200, maxlen=1, used=U, need=both(white, first_is(chess.QUEEN)))]
p.day(2, "Queen Mates", r"White to move. The queen gives mate." + SRC, C)
C = [mate_item(x) for x in pick("mateIn1", 6, rmin=600, rmax=1200, maxlen=1, used=U, need=both(white, first_is(chess.ROOK)))]
p.day(3, "Rook Mates", r"White to move. A rook gives mate." + SRC, C)
C = [mate_item(x) for x in pick("mateIn1", 6, rmin=600, rmax=1400, maxlen=1, used=U,
                               need=lambda st, so, p: mover(st, so[0]) in (chess.KNIGHT, chess.BISHOP, chess.PAWN))]
p.day(4, "Knight, Bishop and Pawn", r"The small pieces can give mate too." + SRC, C)
C = [mate_item(x) for x in pick("mateIn1", 6, rmin=700, rmax=1300, maxlen=1, used=U, need=black)]
p.day(5, "Black to Move", r"Look at the board from Black's side. Find the mate." + SRC, C)
p.answer_key("Next session: mate in two.")
p.build("S03_Mate_in_One_Practice")
print("ok")
