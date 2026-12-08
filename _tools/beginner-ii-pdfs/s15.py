from b2lib import *

N, T = 15, "A Setup Against 1.d4"
U = set()

QGD = pos("d4 d5 c4 e6 Nc3 Nf6 Bg5 Be7 e3 O-O")
QGA = pos("d4 d5 c4 dxc4 e3 b5 a4 c6 axb5 cxb5")
EL = pos("d4 d5 c4 e6 Nc3 Nf6 Bg5 Nbd7 cxd5 exd5 Nxd5")
assert best(QGA, 18, 1)[0][0] == "Qf3" and best(EL, 18, 1)[0][0] == "Nxd5"

t = Book(N, T, "theory", short="A Setup Against 1.d4")
t.learn([r"a simple, solid setup for Black against \textbf{1.d4}: ...d5, ...e6, ...Nf6, ...Be7 and castling;",
         r"what the \textbf{Queen's Gambit} is;",
         r"why grabbing the c4 pawn and holding on to it can be \textbf{risky};",
         r"the \textbf{Elephant trap}, a trick every ...e6 player should know."])
t.keywords([("Queen's Gambit", "1.d4 d5 2.c4: White offers the c-pawn to pull Black's d-pawn away from the centre."),
            ("Queen's Gambit Declined", "Black answers 2.c4 with 2...e6, keeping the pawn on d5."),
            ("Gambit", "An opening where a pawn is offered for quick development or the centre."),
            ("Elephant trap", "A trap where White wins a pawn on d5 but loses a piece.")])
t.box("Plan for Black.", r"Play \textbf{...d5}, \textbf{...e6}, \textbf{...Nf6}, \textbf{...Be7} and \textbf{...0-0}. Then free your game with \textbf{...c5} or \textbf{...e5}, or develop the queenside with ...Nbd7, ...b6 and ...Bb7.")
t.newpage()
t.section("1. The Queen's Gambit Declined Setup")
t.diag(QGD, r"\textbf{1.d4 d5 2.c4 e6 3.Nc3 Nf6 4.Bg5 Be7 5.e3 0-0}. Black has a strong pawn on d5, the king is safe, and every move follows the opening principles from Beginner I.\par"
       r"The only problem piece is the bishop on c8, behind the e6 pawn. Later Black frees it with ...b6 and ...Bb7, or with ...dxc4 and ...e5.", flip=True)
t.section("2. Why Holding the c4 Pawn Is Risky")
t.diag(QGA, r"After \textbf{2...dxc4} Black may take the pawn (the Queen's Gambit Accepted is a good opening). But trying to \textbf{keep} it is dangerous: \textbf{3.e3 b5? 4.a4 c6 5.axb5 cxb5??} and now \textbf{6.Qf3!} attacks the rook on a8 along the long diagonal. If \textbf{6...Nc6} blocks, \textbf{7.Qxc6+} wins the knight. Black loses a piece.\par"
       r"Rule: in the Queen's Gambit, do not chase a pawn with your queenside pawns. Develop instead.", arrows=[("d1", "f3"), ("f3", "a8")], red=["a8"])
t.newpage()
t.section("3. The Elephant Trap")
t.diag(EL, r"\textbf{1.d4 d5 2.c4 e6 3.Nc3 Nf6 4.Bg5 Nbd7 5.cxd5 exd5 6.Nxd5??} White thinks the knight on f6 is pinned and grabs a pawn.\par"
       r"But \textbf{6...Nxd5!} \textbf{7.Bxd8 Bb4+!} and White must give back the queen: \textbf{8.Qd2 Bxd2+ 9.Kxd2 Kxd8}. Black has won a knight.\par"
       r"The knight on f6 was only \emph{relatively} pinned. A check changed everything.", arrows=[("f6", "d5")], red=["d5"], flip=True)
t.section("4. Your Setup in Short")
t.table("|c|l|X|", ["Move", "Black plays", "Why"],
        [["1", "...d5", "Takes a share of the centre"], ["2", "...e6", "Keeps the d5 pawn strong"], ["3", "...Nf6", "Develops and controls e4"],
         ["4", "...Be7", "Develops and breaks any pin on f6"], ["5", "...0-0", "King safety"], ["Later", "...c5 or ...e5", "Strikes back in the centre"]])
t.newpage()
t.summary([r"Against 1.d4, play ...d5, ...e6, ...Nf6, ...Be7 and ...0-0.",
           r"Free your position later with ...c5 or ...e5.",
           r"After ...dxc4, do not try to hold the pawn with ...b5 and ...c6.",
           r"Qf3 can hit a8 along the long diagonal.",
           r"In the Elephant trap, ...Nxd5! and ...Bb4+ win a piece."],
          [r"What is the Queen's Gambit?", r"Which black piece is often a problem in this setup?", r"In the Elephant trap, which move saves Black after 7.Bxd8?"],
          ["1.d4 d5 2.c4", "The bishop on c8", "7...Bb4+"])
t.build("S15_A_Setup_Against_1d4_Theory")

p = Book(N, T, "practice", short="A Setup Against 1.d4")
p.practice_cover(["1.d4 Games: White", "1.d4 Games: Black", "Opening Traps", "Middlegame Tactics", "Mixed Review"])
def qg(color, maxmove=20):
    def f(st, so, p=None):
        b = chess.Board(st)
        return b.turn == color and b.fullmove_number <= maxmove and b.piece_at(chess.D4) == chess.Piece(chess.PAWN, True) and b.piece_at(chess.D5) == chess.Piece(chess.PAWN, False) and not b.piece_at(chess.E4) and not b.piece_at(chess.E5)
    return f
oi = lambda x: best_item(x, rf"{S(x['fen'])} to move. Find the best move.")
C = [oi(x) for x in pick("opening", 6, rmin=500, rmax=1800, maxlen=3, used=U, need=qg(True))]
C = pad(C, "fork", oi, rmin=500, rmax=1600, maxlen=3, used=U, need=qg(True, 30))
p.day(1, "1.d4 Games: White", r"Positions from games with pawns on d4 and d5. White to move." + SRC, C)
C = [oi(x) for x in pick("opening", 6, rmin=500, rmax=1800, maxlen=3, used=U, need=qg(False))]
C = pad(C, "fork", oi, rmin=500, rmax=1600, maxlen=3, used=U, need=qg(False, 30))
p.day(2, "1.d4 Games: Black", r"Positions from games with pawns on d4 and d5. Black to move." + SRC, C)
C = [oi(x) for x in pick("opening", 6, rmin=600, rmax=1300, maxlen=3, used=U, need=lambda st, so, p: chess.Board(st).fullmove_number <= 10 and black(st, so))]
p.day(3, "Opening Traps", r"Early mistakes in the opening. Black to move and punish them." + SRC, C)
C = [oi(x) for x in pick("pin", 6, rmin=600, rmax=1700, maxlen=3, used=U, need=lambda st, so, p: qg(chess.Board(st).turn, 30)(st, so))]
C = pad(C, "discoveredAttack", oi, rmin=600, rmax=1700, maxlen=3, used=U, need=lambda st, so, p: qg(chess.Board(st).turn, 30)(st, so))
C = pad(C, "hangingPiece", oi, rmin=600, rmax=1700, maxlen=3, used=U, need=lambda st, so, p: qg(chess.Board(st).turn, 30)(st, so))
p.day(4, "Middlegame Tactics", r"Tactics from the middlegame of 1.d4 games." + SRC, C)
C = [oi(x) for x in pick("opening", 6, rmin=1100, rmax=1700, maxlen=3, used=U, need=lambda st, so, p: chess.Board(st).fullmove_number <= 15 and not chess.Board(st).piece_at(chess.E4))]
p.day(5, "Mixed Review", r"Opening tactics from real games." + SRC, C)
p.answer_key("Next session: opening traps for both colours.")
p.build("S15_A_Setup_Against_1d4_Practice")
print("ok")
