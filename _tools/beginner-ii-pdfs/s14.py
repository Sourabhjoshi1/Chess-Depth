from b2lib import *

N, T = 14, "Italian Game Plans"
U = set()

GP = pos("e4 e5 Nf3 Nc6 Bc4 Bc5 c3 Nf6")
TK = pos("e4 e5 Nf3 Nc6 Bc4 Nf6 Ng5")
FL = pos("e4 e5 Nf3 Nc6 Bc4 Nf6 Ng5 d5 exd5 Nxd5")
NA = pos("e4 e5 Nf3 Nc6 Bc4 Nf6 Ng5 d5 exd5")
assert [m for m, *_ in best(TK, 18, 1)] == ["d5"] and best(NA, 18, 1)[0][0] == "Na5" and best(FL, 18, 1)[0][0] in ("Nxf7", "d4")

t = Book(N, T, "theory")
t.learn([r"the plan with \textbf{c3 and d4} in the Giuoco Piano;",
         r"the \textbf{Two Knights Defence} and the attack \textbf{4.Ng5} on f7;",
         r"the correct reply \textbf{...d5} and \textbf{...Na5};",
         r"why \textbf{...Nxd5?} allows the dangerous \textbf{Fried Liver} attack."])
t.keywords([("Giuoco Piano", "Italian for ``quiet game'': 1.e4 e5 2.Nf3 Nc6 3.Bc4 Bc5."),
            ("Two Knights Defence", "1.e4 e5 2.Nf3 Nc6 3.Bc4 Nf6: Black develops the second knight instead of the bishop."),
            ("Fried Liver", "An attack where White sacrifices a knight on f7 to drag the black king into the open."),
            ("Pawn centre", "White pawns on d4 and e4 side by side.")])
t.box("From Beginner I.", r"You already know the moves 1.e4 e5 2.Nf3 Nc6 3.Bc4. Now we learn \textbf{what to do next}, with White and with Black.")
t.newpage()
t.section("1. The Giuoco Piano: c3 and d4")
t.diag(GP, r"After \textbf{1.e4 e5 2.Nf3 Nc6 3.Bc4 Bc5 4.c3 Nf6}, White's idea is \textbf{5.d4}: with c3 played, d4 is supported, and after \textbf{5...exd4 6.cxd4} White has two pawns in the centre.\par"
       r"Black must hit back at once, for example with \textbf{6...Bb4+}, so the centre does not roll forward with e5 and d5.\par"
       r"Many players today choose the slower \textbf{5.d3} instead and keep the pieces in play. Both plans are good.",
       arrows=[("c2", "c3"), ("d2", "d4")])
t.section("2. Two Knights: 4.Ng5")
t.diag(TK, r"After \textbf{3...Nf6 4.Ng5}, White attacks \textbf{f7} with the knight and the bishop. f7 is defended only by the king.\par"
       r"Black's best is \textbf{4...d5!}, blocking the bishop. After \textbf{5.exd5} Black must be careful.", arrows=[("g5", "f7"), ("c4", "f7")], red=["f7"], flip=True)
t.newpage()
t.section("3. The Right Way: 5...Na5")
t.diag(NA, r"After \textbf{5.exd5} the safe move is \textbf{5...Na5!}, attacking the bishop on c4. Black gives a pawn but gets quick development and chances. For example \textbf{6.Bb5+ c6 7.dxc6 bxc6}.", arrows=[("c6", "a5")], red=["c4"], flip=True)
t.section("4. The Wrong Way: 5...Nxd5? and the Fried Liver")
t.diag(FL, r"Taking back with \textbf{5...Nxd5?} looks natural, but now \textbf{6.Nxf7!} (the Fried Liver) or \textbf{6.d4} gives White a strong attack.\par"
       r"After \textbf{6.Nxf7 Kxf7 7.Qf3+} the black king must come to e6 to protect the knight on d5, and it stays in danger for the rest of the game.", arrows=[("g5", "f7")], red=["f7"])
t.newpage()
t.summary([r"Giuoco Piano: c3 prepares d4 to build a pawn centre.",
           r"Black answers the centre at once, for example with ...exd4 and ...Bb4+.",
           r"In the Two Knights, 4.Ng5 attacks f7 twice.",
           r"Black's best is 4...d5, and after 5.exd5 the move 5...Na5.",
           r"5...Nxd5? allows the Fried Liver attack with Nxf7."],
          [r"Why does White play c3 in the Giuoco Piano?", r"Which square does 4.Ng5 attack?", r"What should Black play after 4.Ng5 d5 5.exd5?"],
          ["To support d4", "f7", "5...Na5"])
t.build("S14_Italian_Game_Plans_Theory")

p = Book(N, T, "practice")
p.practice_cover(["Italian: White", "Italian: Black", "Attack on f7", "Opening Mistakes", "Mixed Review"])
def italian(color):
    def f(st, so, p=None):
        b = chess.Board(st)
        if b.turn != color or b.fullmove_number > 20: return False
        wb = b.piece_at(chess.C4) == chess.Piece(chess.BISHOP, True) or b.piece_at(chess.B3) == chess.Piece(chess.BISHOP, True)
        bb = b.piece_at(chess.C5) == chess.Piece(chess.BISHOP, False) or b.piece_at(chess.B6) == chess.Piece(chess.BISHOP, False)
        pawns = b.piece_at(chess.E4) == chess.Piece(chess.PAWN, True) and b.piece_at(chess.E5) == chess.Piece(chess.PAWN, False)
        return pawns and (wb or bb)
    return f
oi = lambda x: best_item(x, rf"{S(x['fen'])} to move. Find the best move.")
C = [oi(x) for x in pick("opening", 6, rmin=500, rmax=1800, maxlen=3, used=U, need=italian(True))]
C = pad(C, "opening", oi, rmin=500, rmax=1500, maxlen=3, used=U, need=lambda st, so, p: white(st, so) and chess.Board(st).fullmove_number <= 12)
p.day(1, "Italian: White", r"Positions from games that started with 1.e4 e5. White to move." + SRC, C)
C = [oi(x) for x in pick("opening", 6, rmin=500, rmax=1800, maxlen=3, used=U, need=italian(False))]
C = pad(C, "opening", oi, rmin=500, rmax=1500, maxlen=3, used=U, need=lambda st, so, p: black(st, so) and chess.Board(st).fullmove_number <= 12)
p.day(2, "Italian: Black", r"Positions from games that started with 1.e4 e5. Black to move." + SRC, C)
def hits_f7(st, so, p=None):
    b = chess.Board(st); m = b.parse_san(so[0])
    return b.fullmove_number <= 15 and chess.square_name(m.to_square) in ("f7", "f2")
C = [oi(x) for x in pick("opening", 6, rmin=500, rmax=1800, maxlen=3, used=U, need=hits_f7)]
C = pad(C, "mateIn2", oi, rmin=500, rmax=1600, maxlen=3, used=U, need=lambda st, so, p: chess.Board(st).fullmove_number <= 15 and hits_f7(st, so))
C = pad(C, "fork", oi, rmin=500, rmax=1600, maxlen=3, used=U, need=hits_f7)
p.day(3, "Attack on f7", r"The weak f7 (or f2) square in the opening." + SRC, C)
C = [oi(x) for x in pick("opening", 6, rmin=600, rmax=1100, maxlen=3, used=U, need=lambda st, so, p: chess.Board(st).fullmove_number <= 12)]
p.day(4, "Opening Mistakes", r"Your opponent has just made a mistake in the opening. Punish it." + SRC, C)
C = [oi(x) for x in pick("opening", 6, rmin=1100, rmax=1600, maxlen=3, used=U, need=lambda st, so, p: chess.Board(st).fullmove_number <= 15)]
p.day(5, "Mixed Review", r"Opening tactics from real games." + SRC, C)
p.answer_key("Next session: a setup against 1.d4.")
p.build("S14_Italian_Game_Plans_Practice")
print("ok")
