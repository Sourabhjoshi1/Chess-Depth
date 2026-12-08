from b2lib import *

N, T = 9, "Winning Pinned Pieces"
U = set()

def pinned_pieces(fen):
    """enemy pieces (of the side NOT to move) that are pinned to their king"""
    b = chess.Board(fen); out = []
    for sq, pc in b.piece_map().items():
        if pc.piece_type != chess.KING and pc.color != b.turn and b.is_pinned(pc.color, sq): out.append(chess.square_name(sq))
    return out

t = Book(N, T, "theory", short="Winning Pinned Pieces")
t.learn([r"how to \textbf{attack a pinned piece} again, especially with a pawn;",
         r"how to \textbf{pile up} on a pinned piece;",
         r"the difference between an \textbf{absolute} and a \textbf{relative} pin (review);",
         r"how to \textbf{escape} from a pin yourself."])
t.keywords([("Pin", "A piece cannot move (or should not move) because a more valuable piece stands behind it."),
            ("Absolute pin", "The piece behind is the king. The pinned piece is not allowed to move."),
            ("Relative pin", "The piece behind is not the king. Moving is legal but loses material."),
            ("Pile up", "Attack the pinned piece with more and more pieces.")])
t.box("Remember.", r"A pinned piece is \textbf{frozen}. It cannot run away, so attack it again! The best attacker is usually a \textbf{pawn}, because it is the cheapest piece.")
t.newpage()
t.section("1. Attack the Pinned Piece With a Pawn")
AP = "4k3/pp3ppp/3p4/4n3/8/8/PP3PPP/4R1K1 w - - 0 1"
assert pinned_pieces(AP) == ["e5"] and best(AP, 18, 1)[0][0] == "f4"
t.diag(AP, r"The rook on e1 pins the black knight to the king. The knight is defended by the pawn on d6, so Rxe5+ would only trade.\par"
       r"\textbf{1.f4!} attacks the pinned knight with a pawn. The knight cannot move, and on the next move \textbf{2.fxe5} wins it.\par"
       r"White gives a pawn (1) and wins a knight (3).", arrows=[("f2", "f4")], red=["e5"])
t.section("2. Pile Up")
PU = pick("pin", 1, rmin=700, rmax=1300, maxlen=3, used=U,
          need=lambda st, so, p: white(st, so) and pinned_pieces(st) and chess.Board(st).parse_san(so[0]).to_square != None and no_mate(st, so)
          and any(chess.parse_square(s) in B(pos(so[0], st)).attacks(B(st).parse_san(so[0]).to_square) for s in pinned_pieces(st)))[0]
fen, sol = PU["fen"], PU["sol"]
t.diag(fen, rf"White to move. A black piece is pinned. \textbf{{1.{X(sol[0])}!}} attacks it again. " + rf"The game went {line_text(fen, sol)}, and White won material.\par"
       r"Count the attackers and defenders of the pinned piece, just like in an exchange. If you have more, you win it." + r" \textit{(From a real game.)}")
t.newpage()
t.section("3. How to Escape From a Pin")
t.items([r"\textbf{Move the piece behind.} If the king or queen steps off the line, the pin is gone. Sometimes castling does this.",
         r"\textbf{Block with a defended piece.} Put another piece between, so that the pinning piece cannot win anything.",
         r"\textbf{Chase the pinning piece.} A move like ...h6 against a bishop on g5 asks: take, or go back?",
         r"\textbf{Counter-attack.} Create a bigger threat somewhere else."], enum=True)
t.box("Tip.", r"Do not wait until your opponent piles up. Break a pin early, while you still have time.")
t.newpage()
t.summary([r"A pinned piece cannot run away, so attack it again.",
           r"A pawn is the best piece to attack a pinned piece.",
           r"Pile up: bring more attackers than there are defenders.",
           r"Absolute pin: the king is behind. Relative pin: another piece is behind.",
           r"Escape a pin by moving the piece behind, blocking, chasing or counter-attacking."],
          [r"Why is a pawn the best attacker of a pinned piece?", r"In Section 1, why can't the knight move?", r"Name one way to escape a pin."],
          ["It is the cheapest piece", "It is pinned to the king (absolute pin)", "Move the piece behind, block, chase or counter-attack"])
t.build("S09_Winning_Pinned_Pieces_Theory")

p = Book(N, T, "practice", short="Winning Pinned Pieces")
p.practice_cover(["Win the Pinned Piece", "Attack With a Pawn", "Make the Pin", "Black to Move", "Mixed Review"])
def pin_item(x, q=None):
    return best_item(x, q or rf"{S(x['fen'])} to move. Use the pin to win material.")
has_pin = lambda st, so, p: bool(pinned_pieces(st)) and no_mate(st, so)
C = [pin_item(x) for x in pick("pin", 6, rmin=600, rmax=1200, maxlen=3, used=U, need=lambda st, so, p: white(st, so) and has_pin(st, so, p))]
p.day(1, "Win the Pinned Piece", r"A piece is already pinned. Attack it and win it." + SRC, C)
C = [pin_item(x, rf"{S(x['fen'])} to move. Attack the pinned piece with a pawn.") for x in pick("pin", 6, rmin=600, rmax=1700, maxlen=3, used=U,
     need=lambda st, so, p: has_pin(st, so, p) and mover(st, so[0]) == chess.PAWN)]
p.day(2, "Attack With a Pawn", r"The cheapest attacker is the best one." + SRC, C)
C = [pin_item(x, rf"{S(x['fen'])} to move. Pin a piece and win material.") for x in pick("pin", 6, rmin=700, rmax=1400, maxlen=3, used=U,
     need=lambda st, so, p: not pinned_pieces(st) and any(c.is_pinned(c.turn, s) for c in [B(pos(so[0], st))] for s in chess.SquareSet(c.occupied_co[c.turn]) if c.piece_type_at(s) != chess.KING) and no_mate(st, so))]
p.day(3, "Make the Pin", r"No piece is pinned yet. Find the move that creates a winning pin." + SRC, C)
C = [pin_item(x) for x in pick("pin", 6, rmin=700, rmax=1400, maxlen=3, used=U, need=lambda st, so, p: black(st, so) and no_mate(st, so))]
p.day(4, "Black to Move", r"Black to move. Find the pin." + SRC, C)
C = [best_item(x) for x in pick("pin", 6, rmin=1000, rmax=1600, maxlen=3, used=U)]
p.day(5, "Mixed Review", r"Pins with a twist: some end in mate." + SRC, C)
p.answer_key("Next session: discoveries and double check.")
p.build("S09_Winning_Pinned_Pieces_Practice")
print("ok")
