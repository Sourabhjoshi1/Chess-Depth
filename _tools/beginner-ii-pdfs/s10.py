from b2lib import *

N, T = 10, "Discoveries and Double Check"
U = set()

t = Book(N, T, "theory", short="Discoveries and Double Check")
t.learn([r"how to \textbf{set up} a discovered attack;",
         r"why a \textbf{discovered check} wins so often;",
         r"why a \textbf{double check} can only be answered by a king move;",
         r"the idea of the \textbf{windmill}."])
t.keywords([("Discovered attack", "One piece moves away and uncovers an attack by the piece behind it."),
            ("Discovered check", "A discovered attack on the king."),
            ("Double check", "Two pieces give check at the same time."),
            ("Windmill", "A discovered check repeated again and again, winning something each time.")])
t.box("Remember.", r"In a discovered attack \textbf{two} pieces make threats: the one that moves and the one behind it. If the uncovered threat is a \textbf{check}, the moving piece can go almost anywhere and grab something.")
t.newpage()
t.section("1. Discovered Check")
DC = "4k3/8/8/1q6/4B3/8/8/4RK2 w - - 0 1"; assert best(DC, 16, 1)[0][0] == "Bd3+"
t.diag(DC, r"The bishop on e4 stands between the rook and the black king. \textbf{1.Bd3+!} uncovers check from the rook \emph{and} attacks the queen on b5.\par"
       r"Black must deal with the check, and then \textbf{2.Bxb5} wins the queen. (If Black blocks with 1...Qe5, then 2.Rxe5+ wins it anyway.)",
       arrows=[("e4", "d3"), ("e1", "e8")], red=["b5"])
t.section("2. Double Check")
DB = "3qkb2/3p1p2/8/8/4N3/8/8/4RK2 w - - 0 1"; assert "Nd6#" in fastest(DB, 14)[1]
t.diag(DB, r"\textbf{Nd6\#} is a \textbf{double check}: the knight checks from d6 and the rook checks along the e-file.\par"
       r"Against a double check you cannot block or capture, because you can only stop one of the two checks. The king \textbf{must move}, and here every square is blocked or attacked.",
       arrows=[("e4", "d6"), ("e1", "e8")])
t.newpage()
t.section("3. How to Set Up a Discovery")
t.items([r"Look for your \textbf{long-range piece} (queen, rook, bishop) pointing at an enemy king or queen with one of your own pieces in between.",
         r"Ask: where can the piece in front go with a \textbf{threat} of its own? A capture, a check or an attack on the queen.",
         r"If you can, line up your pieces like this on purpose: put a bishop or rook behind your knight on the line to the enemy king."], enum=True)
t.section("4. The Windmill")
t.para(r"A windmill is a series of discovered checks. The rook (or another piece) gives check, takes something with a discovered check, comes back with check, takes something else, and so on. The opponent can only move his king back and forth while he loses piece after piece. The most famous windmill was played by Carlos Torre against Emanuel Lasker in 1925.")
t.newpage()
t.summary([r"In a discovered attack, the moving piece and the piece behind both threaten something.",
           r"A discovered check lets the moving piece grab material for free.",
           r"Against a double check, only a king move helps.",
           r"Line up your long-range pieces behind your own pieces to prepare discoveries.",
           r"A windmill repeats discovered checks to win material again and again."],
          [r"What is a double check?", r"How can you answer a double check?", r"In Section 1, what does 1.Bd3+ attack?"],
          ["Two pieces give check at once", "Only by moving the king", "The king (with the rook) and the queen on b5"])
t.build("S10_Discoveries_and_Double_Check_Theory")

p = Book(N, T, "practice", short="Discoveries and Double Check")
p.practice_cover(["Discovered Attacks", "Discovered Check", "Double Check", "Black to Move", "Mixed Review"])
def disc_check(st, so, p):
    b = chess.Board(st); m = b.parse_san(so[0]); b.push(m)
    return b.is_check() and any(c != m.to_square for c in b.checkers())
C = [best_item(x, rf"{S(x['fen'])} to move. Find the discovered attack.") for x in pick("discoveredAttack", 6, rmin=600, rmax=1200, maxlen=3, used=U,
     need=lambda st, so, p: white(st, so) and no_mate(st, so) and not disc_check(st, so, p))]
p.day(1, "Discovered Attacks", r"Move one piece and uncover an attack by the piece behind it." + SRC, C)
C = [best_item(x, rf"{S(x['fen'])} to move. Use a discovered check.") for x in pick("discoveredAttack", 6, rmin=600, rmax=1400, maxlen=3, used=U,
     need=lambda st, so, p: disc_check(st, so, p) and no_mate(st, so))]
p.day(2, "Discovered Check", r"Uncover a check, and let the moving piece win something." + SRC, C)
C = [best_item(x, rf"{S(x['fen'])} to move. Find the double check.") for x in pick("doubleCheck", 6, rmin=600, rmax=1700, maxlen=3, used=U,
     need=lambda st, so, p: len(B(pos(so[0], st)).checkers()) == 2)]
p.day(3, "Double Check", r"Give check with two pieces at once. The king must move." + SRC, C)
C = [best_item(x, rf"{S(x['fen'])} to move. Find the discovery.") for x in pick("discoveredAttack", 6, rmin=700, rmax=1400, maxlen=3, used=U, need=black)]
p.day(4, "Black to Move", r"Black to move. Find the discovered attack." + SRC, C)
C = [best_item(x) for x in pick("discoveredAttack", 6, rmin=1000, rmax=1600, maxlen=3, used=U)]
p.day(5, "Mixed Review", r"Discoveries in real games. Some end in mate." + SRC, C)
p.answer_key("Next session: trapped pieces.")
p.build("S10_Discoveries_and_Double_Check_Practice")
print("ok")
