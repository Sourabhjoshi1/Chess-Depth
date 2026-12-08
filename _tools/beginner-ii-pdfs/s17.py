from b2lib import *

N, T = 17, "Passed Pawns"
U = set()

OP = "8/6pp/4k3/8/P7/4K3/6PP/8 w - - 0 1"
BT = "7k/ppp5/8/PPP5/8/8/8/7K w - - 0 1"
assert best(OP, 22, 1)[0][1].score() > 500 and best(BT, 24, 1)[0][0] == "b6"

t = Book(N, T, "theory")
t.learn([r"what a \textbf{passed pawn} is and how to create one;",
         r"why an \textbf{outside} passed pawn is so strong;",
         r"how to count a \textbf{pawn race};",
         r"the famous \textbf{breakthrough} with three pawns against three."])
t.keywords([("Passed pawn", "A pawn with no enemy pawns in front of it or on the files next to it."),
            ("Majority", "More pawns than the opponent on one side of the board."),
            ("Outside passed pawn", "A passed pawn far away from the other pawns, usually on the a- or h-file."),
            ("Breakthrough", "A pawn sacrifice that creates a passed pawn.")])
t.box("Remember.", r"``Passed pawns must be pushed.'' Every step forward makes a passed pawn stronger and harder to stop.")
t.newpage()
t.section("1. The Outside Passed Pawn")
t.diag(OP, r"Material is equal, but White's \textbf{a-pawn} is passed and far away from the other pawns.\par"
       r"White pushes it. The black king must run to the a-file to stop it, and then the white king walks to the kingside and eats Black's pawns.\par"
       r"An outside passed pawn works like a \textbf{decoy}: it pulls the enemy king away.", arrows=[("a4", "a8")], green=["a4"])
t.section("2. Making a Passed Pawn")
t.para(r"If you have a \textbf{majority} on one side (for example two pawns against one), you can make a passed pawn. Push the pawn that has \textbf{no enemy pawn in front of it} first, and support it with the other one. The pawn without an opponent is the ``candidate''.")
t.newpage()
t.section("3. The Breakthrough")
t.diag(BT, r"Three pawns against three, and the kings are far away. \textbf{1.b6!!} \par"
       r"If \textbf{1...axb6 2.c6! bxc6 3.a6} and the a-pawn queens. If \textbf{1...cxb6 2.a6! bxa6 3.c6} and the c-pawn queens.\par"
       r"White sacrifices two pawns to make one unstoppable passed pawn.", arrows=[("b5", "b6")], red=["b8"])
t.section("4. Counting a Pawn Race")
t.items([r"Count how many moves each pawn needs to promote.",
         r"Remember who is to move: that side is a move ahead.",
         r"Check if the new queen will give \textbf{check} or can be captured at once.",
         r"Use the \textbf{rule of the square} from Beginner I: can the king catch the pawn?"], enum=True)
t.newpage()
t.summary([r"A passed pawn has no enemy pawns in front or on the files next to it.",
           r"Make a passed pawn from a majority: push the candidate first.",
           r"An outside passed pawn pulls the enemy king away.",
           r"In a breakthrough, you sacrifice pawns to make one passed pawn.",
           r"Count pawn races move by move, and remember who is to move."],
          [r"What is a passed pawn?", r"Why is an outside passed pawn strong?", r"In Section 3, what does White play after 1...axb6?"],
          ["A pawn with no enemy pawns in front or beside it", "It pulls the enemy king away", "2.c6!"])
t.build("S17_Passed_Pawns_Theory")

p = Book(N, T, "practice")
p.practice_cover(["Promote!", "Push the Passed Pawn", "Pawn Endgames: White", "Pawn Endgames: Black", "Mixed Review"])
C = [best_item(x, rf"{S(x['fen'])} to move. Get a new queen.") for x in pick("promotion", 6, rmin=500, rmax=1300, maxlen=3, used=U, need=no_mate)]
p.day(1, "Promote!", r"Find the way to make a new queen." + SRC, C)
C = [best_item(x) for x in pick("advancedPawn", 6, rmin=600, rmax=1300, maxlen=3, used=U, need=no_mate)]
p.day(2, "Push the Passed Pawn", r"A pawn is close to promotion. Help it through." + SRC, C)
C = [best_item(x) for x in pick("pawnEndgame", 6, rmin=500, rmax=1600, maxlen=5, used=U, need=white)]
p.day(3, "Pawn Endgames: White", r"Only kings and pawns. White to move." + SRC, C)
C = [best_item(x) for x in pick("pawnEndgame", 6, rmin=500, rmax=1700, maxlen=5, used=U, need=black)]
p.day(4, "Pawn Endgames: Black", r"Only kings and pawns. Black to move." + SRC, C)
C = [best_item(x) for x in pick("promotion", 3, rmin=1100, rmax=1700, maxlen=3, used=U)]
C += [best_item(x) for x in pick("advancedPawn", 3, rmin=1100, rmax=1700, maxlen=3, used=U)]
p.day(5, "Mixed Review", r"Passed pawns in real games." + SRC, C)
p.answer_key("Next session: saving lost games.")
p.build("S17_Passed_Pawns_Practice")
print("ok")
