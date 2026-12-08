from b2lib import *

N, T = 16, "Opening Traps for Both Colours"
U = set()

BS = pos("e4 e5 Nf3 Nc6 Bc4 Nd4 Nxe5")
EN = pos("d4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Bc3")
LG = pos("e4 e5 Nf3 d6 Bc4 Bg4 Nc3 g6")
for line in ["e4 e5 Nf3 Nc6 Bc4 Nd4 Nxe5 Qg5 Nxf7 Qxg2 Rf1 Qxe4+ Be2 Nf3#", "d4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Bc3 Bb4 Qd2 Bxc3 Qxc3 Qc1#",
             "e4 e5 Nf3 d6 Bc4 Bg4 Nc3 g6 Nxe5 Bxd1 Bxf7+ Ke7 Nd5#"]:
    assert chess.Board(pos(line)).is_checkmate()
assert best(BS, 18, 1)[0][0] == "Qg5" and best(EN, 18, 1)[0][0] == "Bb4" and best(LG, 18, 1)[0][0] == "Nxe5"

t = Book(N, T, "theory", short="Opening Traps")
t.learn([r"the \textbf{Blackburne Shilling} trap after 3...Nd4;",
         r"the \textbf{Englund} trap after 1.d4 e5;",
         r"\textbf{Légal's} trap, where White gives up the queen and mates;",
         r"how to \textbf{avoid} traps: develop, and check every move your opponent makes."])
t.keywords([("Trap", "A move that invites a natural-looking mistake."),
            ("Bait", "The pawn or piece offered to tempt the opponent."),
            ("Greed", "Grabbing material without checking the danger."),
            ("Refute", "Show why a move is a mistake by finding the right answer.")])
t.box("Warning.", r"Traps work against players who do not check. Do not play a bad move just because it sets a trap: if your opponent sees it, you are worse. Learn traps mainly so you do \textbf{not} fall into them.")
t.newpage()
t.section("1. The Blackburne Shilling Trap")
t.diag(BS, r"\textbf{1.e4 e5 2.Nf3 Nc6 3.Bc4 Nd4 4.Nxe5?} White grabs the pawn. Now \textbf{4...Qg5!} attacks the knight on e5 and the pawn on g2.\par"
       r"The natural \textbf{5.Nxf7??} loses: \textbf{5...Qxg2 6.Rf1 Qxe4+ 7.Be2 Nf3\#}, a smothered mate.\par"
       r"White's best is 5.Bxf7+ Kd8 6.0-0 Qxe5, and Black has won back the pawn with a good game.", arrows=[("d8", "g5")], red=["e5", "g2"], flip=True)
t.section("2. The Englund Trap")
t.diag(EN, r"\textbf{1.d4 e5 2.dxe5 Nc6 3.Nf3 Qe7 4.Bf4? Qb4+ 5.Bd2 Qxb2 6.Bc3?} White attacks the queen. Now \textbf{6...Bb4!} pins the bishop and threatens the rook.\par"
       r"If \textbf{7.Qd2 Bxc3 8.Qxc3??} then \textbf{8...Qc1\#}.\par"
       r"The Englund is not a good opening for Black, but every 1.d4 player should know this trap.", arrows=[("f8", "b4")], red=["c3", "a1"], flip=True)
t.newpage()
t.section("3. Légal's Trap")
t.diag(LG, r"\textbf{1.e4 e5 2.Nf3 d6 3.Bc4 Bg4 4.Nc3 g6?} Now \textbf{5.Nxe5!} The knight on f3 was only \emph{relatively} pinned.\par"
       r"If Black greedily takes the queen with \textbf{5...Bxd1??}, then \textbf{6.Bxf7+ Ke7 7.Nd5\#}.\par"
       r"The right reply is 5...dxe5 6.Qxg4, and White is just a pawn up.", arrows=[("f3", "e5")], red=["d1"])
t.section("4. How Not to Fall Into Traps")
t.items([r"After every move of your opponent, ask: \emph{what does it attack? Is it a check, a capture or a threat?}",
         r"Be suspicious of free material in the opening. Ask why it is free.",
         r"Develop your pieces and castle before you go pawn-hunting.",
         r"Check the squares around your king, especially f7 and f2."], enum=True)
t.newpage()
t.summary([r"Blackburne Shilling: 4.Nxe5? Qg5! and 5.Nxf7?? loses to a smothered mate.",
           r"Englund: 6.Bc3? Bb4! and 8.Qxc3?? Qc1\#.",
           r"Légal: 5.Nxe5! and 5...Bxd1?? 6.Bxf7+ Ke7 7.Nd5\#.",
           r"Relative pins can be broken when it is worth it.",
           r"Learn traps so that you do not fall into them."],
          [r"In the Blackburne Shilling trap, what does 4...Qg5 attack?", r"Why can White play 5.Nxe5 in Légal's trap?", r"What is the best way to avoid traps?"],
          ["The knight on e5 and the pawn on g2", "The pin on f3 is only relative, and taking the queen allows mate", "Check every move your opponent makes"])
t.build("S16_Opening_Traps_Theory")

p = Book(N, T, "practice", short="Opening Traps")
p.practice_cover(["White Springs the Trap", "Black Springs the Trap", "Queen in Danger", "Early Mates", "Mixed Review"])
oi = lambda x: best_item(x, rf"{S(x['fen'])} to move. Punish the mistake.")
early = lambda n: (lambda st, so, p=None: chess.Board(st).fullmove_number <= n)
C = [oi(x) for x in pick("opening", 6, rmin=500, rmax=1400, maxlen=3, used=U, need=lambda st, so, p: white(st, so) and early(9)(st, so))]
p.day(1, "White Springs the Trap", r"Very early in the game. White to move." + SRC, C)
C = [oi(x) for x in pick("opening", 6, rmin=500, rmax=1400, maxlen=3, used=U, need=lambda st, so, p: black(st, so) and early(9)(st, so))]
p.day(2, "Black Springs the Trap", r"Very early in the game. Black to move." + SRC, C)
def qwin(st, so, p=None):
    a = chess.Board(st); b = final_board(st, so)
    return len(b.pieces(chess.QUEEN, not a.turn)) < len(a.pieces(chess.QUEEN, not a.turn)) and len(b.pieces(chess.QUEEN, a.turn)) == len(a.pieces(chess.QUEEN, a.turn))
C = [best_item(x, rf"{S(x['fen'])} to move. Win the queen.") for x in pick("opening", 6, rmin=500, rmax=1800, maxlen=3, used=U, need=lambda st, so, p: early(14)(st, so) and qwin(st, so))]
C = pad(C, "fork", lambda x: best_item(x, rf"{S(x['fen'])} to move. Win the queen."), rmin=500, rmax=1800, maxlen=3, used=U, need=lambda st, so, p: early(14)(st, so) and qwin(st, so))
p.day(3, "Queen in Danger", r"The queen came out too early. Win it." + SRC, C)
C = [mate_item(x, (len(x['sol']) + 1) // 2) for x in pick("mateIn1", 3, rmin=500, rmax=1500, maxlen=1, used=U, need=early(10))]
C += [mate_item(x, 2) for x in pick("mateIn2", 3, rmin=500, rmax=1600, maxlen=3, used=U, need=early(12))]
p.day(4, "Early Mates", r"The king is still in the middle. Find the mate." + SRC, C)
C = [oi(x) for x in pick("opening", 6, rmin=1100, rmax=1800, maxlen=3, used=U, need=early(12))]
p.day(5, "Mixed Review", r"Harder opening traps from real games." + SRC, C)
p.answer_key("Next session: passed pawns.")
p.build("S16_Opening_Traps_Practice")
print("ok")
