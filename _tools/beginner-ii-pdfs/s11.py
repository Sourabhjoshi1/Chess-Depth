from b2lib import *

N, T = 11, "Trapped Pieces"
U = set()

t = Book(N, T, "theory")
t.learn([r"what a \textbf{trapped piece} is;",
         r"the bishop that grabs a pawn on \textbf{a2} (or a7) and gets trapped;",
         r"why ``a \textbf{knight on the rim} is dim'';",
         r"how the queen can be trapped when she goes pawn-grabbing;",
         r"how to keep \textbf{escape squares} for your own pieces."])
t.keywords([("Trapped piece", "A piece that is attacked, or will be, and has no safe square to go to."),
            ("Rim", "The edge of the board: the a- and h-files and the 1st and 8th ranks."),
            ("Escape square", "A safe square a piece can run to."),
            ("Poisoned pawn", "A pawn that looks free, but taking it gets your piece trapped.")])
t.box("Remember.", r"Before you grab a pawn on the edge of the board, ask: \emph{how will my piece get back?}")
t.newpage()
t.section("1. The Bishop on a2")
BA = "4k3/p4ppp/8/8/8/8/bPP2PPP/2K5 w - - 0 1"; assert best(BA, 20, 1)[0][0] == "b3"
t.diag(BA, r"Black's bishop has taken a pawn on a2. Now \textbf{1.b3!} shuts it in: b3 is blocked by the pawn, and b1 is covered by the white king.\par"
       r"Next White plays \textbf{Kb2} and wins the bishop. Black's best is to give it up for a pawn with 1...Bxb3 2.cxb3.\par"
       r"The same trap works against a white bishop on a7 with ...b6.", arrows=[("b2", "b3")], red=["a2"], green=["b1"])
t.section("2. Pieces on the Edge")
TP = pick("trappedPiece", 1, rmin=600, rmax=1400, maxlen=3, used=U, need=lambda st, so, p: white(st, so) and no_mate(st, so))[0]
fen, sol = TP["fen"], TP["sol"]
t.diag(fen, rf"White to move. One black piece has very few squares. \textbf{{1.{X(sol[0])}!}} takes them away. The game went {line_text(fen, sol)}.\par"
       r"Knights, bishops and even queens on the edge of the board have fewer squares, so they are easier to trap." + r" \textit{(From a real game.)}")
t.newpage()
t.section("3. How to Trap a Piece")
t.items([r"Find an enemy piece with \textbf{few safe squares}, often on the edge.",
         r"Count its squares. Can one move take away the last ones?",
         r"Then attack it, often with a pawn, which it cannot take back safely.",
         r"Make sure the trapped piece cannot escape by \textbf{capturing} something."], enum=True)
t.section("4. Do Not Get Trapped Yourself")
t.items([r"Do not grab edge pawns (a2, a7, h2, h7, b2, b7) without checking the way back.",
         r"Keep your queen near your own pieces in the opening.",
         r"Before you move a piece forward, count its escape squares."])
t.box("Saying.", r"``A knight on the rim is dim.'' A knight on the edge controls at most four squares, and in the corner only two.")
t.newpage()
t.summary([r"A trapped piece has no safe square to go to.",
           r"Pieces on the edge of the board are the easiest to trap.",
           r"The bishop on a2 (or a7) can be shut in with b3 (or ...b6).",
           r"Use pawns to take away the last squares.",
           r"Before you grab a pawn on the edge, check your way back."],
          [r"Why are pieces on the edge easier to trap?", r"In Section 1, why can't the bishop escape to b1?", r"What is a poisoned pawn?"],
          ["They have fewer squares", "The white king covers b1", "A pawn that gets your piece trapped if you take it"])
t.build("S11_Trapped_Pieces_Theory")

p = Book(N, T, "practice")
p.practice_cover(["Trap It", "Black to Move", "Trap the Queen", "Harder Traps", "Mixed Review"])
def trap_item(x):
    return best_item(x, rf"{S(x['fen'])} to move. Trap a piece and win it.")
C = [trap_item(x) for x in pick("trappedPiece", 6, rmin=500, rmax=1400, maxlen=3, used=U, need=lambda st, so, p: white(st, so) and no_mate(st, so))]
p.day(1, "Trap It", r"White to move. One enemy piece has nowhere to go." + SRC, C)
C = [trap_item(x) for x in pick("trappedPiece", 6, rmin=500, rmax=1500, maxlen=3, used=U, need=lambda st, so, p: black(st, so) and no_mate(st, so))]
p.day(2, "Black to Move", r"Black to move. Trap a white piece." + SRC, C)
def queen_trap(st, so, p):
    b = final_board(st, so); a = chess.Board(st)
    return len(b.pieces(chess.QUEEN, not a.turn)) < len(a.pieces(chess.QUEEN, not a.turn))
C = [best_item(x, rf"{S(x['fen'])} to move. The enemy queen is in danger. Win it.") for x in pick("trappedPiece", 6, rmin=500, rmax=1900, maxlen=5, used=U, need=lambda st, so, p: queen_trap(st, so, p) and no_mate(st, so))]
C = pad(C, "trappedPiece", lambda x: best_item(x, rf"{S(x['fen'])} to move. Trap a piece and win it."), rmin=1300, rmax=2200, maxlen=5, used=U, need=no_mate)
p.day(3, "Trap the Queen", r"The queen went too far. Take away her squares." + SRC, C)
C = [trap_item(x) for x in pick("trappedPiece", 6, rmin=1200, rmax=1900, maxlen=5, used=U, need=no_mate)]
C = pad(C, "trappedPiece", trap_item, rmin=1500, rmax=2400, maxlen=5, used=U, need=no_mate)
p.day(4, "Harder Traps", r"These traps take a few moves. Count the escape squares." + SRC, C)
C = [best_item(x, rf"{S(x['fen'])} to move. Win material.") for x in pick("trappedPiece", 3, rmin=600, rmax=2000, maxlen=5, used=U, need=no_mate)]
C += [best_item(x, rf"{S(x['fen'])} to move. Win material.") for x in pick("hangingPiece", 3, rmin=1000, rmax=1600, maxlen=3, used=U, need=no_mate)]
C = pad(C, "hangingPiece", lambda x: best_item(x, rf"{S(x['fen'])} to move. Win material."), rmin=1000, rmax=1800, maxlen=3, used=U, need=no_mate)
p.day(5, "Mixed Review", r"Trap a piece or take a free one." + SRC, C)
p.answer_key("Next session: decoy and deflection.")
p.build("S11_Trapped_Pieces_Practice")
print("ok")
