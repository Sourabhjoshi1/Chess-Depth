from alib import *
import sys
COURSE = "Advanced 3"; N, T = 1, "Level Check and Deep Calculation"; K = "a3s01"
USED = set()
E1 = "6k1/5pb1/4p1b1/1q1pP1Q1/2p5/r1P2B2/7R/4R1K1 w - - 2 41"
E2 = "r4rk1/pp4pp/3Pq3/2pnP3/8/2B4R/PPQ3PP/5RK1 b - - 1 25"
r1 = analyse(E1, 22, 2); r2 = analyse(E2, 22, 2); print(r1, r2)
assert r1[0][0] == "Qd8+" and r2[0][0] == "Rxf1+"
t = ABook(COURSE, N, T, "theory", short="Deep Calculation")
t.learn([r"what Advanced 3 is about, and a short \textbf{level check} on Advanced 2;",
         r"how to calculate \textbf{six to eight half-moves} accurately;",
         r"how to hold the position in your head by \textbf{fixing landmarks} along the line;",
         r"how to \textbf{count material} at the end of a long combination;",
         r"how to check the \textbf{final position} for your opponent's last resource."])
t.keywords([("Half-move", "One move by one side. Six half-moves are three moves for each player."),
            ("Landmark", "A key change in the line (a capture, a check, a piece leaving a square) that you fix in your mind."),
            ("Deflection", "Forcing a piece away from the square or line it defends."),
            ("Desperado", "A piece that is lost anyway and takes as much as it can before it goes."),
            ("Resource", "A hidden defensive or counterattacking move at the end of a line.")])
t.box("Welcome to Advanced 3.", r"This is the last Advanced level before Elite. You already calculate well and know your structures and endgames. In Advanced 3 we prepare you for \textbf{strong tournaments}: deep and accurate calculation, preparing for opponents with databases and engines, expert strategy, lessons from World Champions and endgame mastery.")
t.newpage()
t.section("1. Calculating Deeper")
t.para(r"Most mistakes in long lines do not come from missing the first move. They come from \textbf{losing track of the position} after four or five half-moves: a piece you think is on d5 has already been captured, or a square you think is covered is now free. Three habits help:")
t.items([r"\textbf{Fix landmarks.} After each capture or check, say to yourself what changed: ``the f8 bishop is gone'', ``the a3 rook is now loose''.",
         r"\textbf{Count material at the end}, not on the way. Add up what each side gave and took.",
         r"\textbf{Look at the final position as if it were a new puzzle.} Does your opponent have a check, a capture or a desperado?"], enum=True)
t.section("2. A Seven Half-Move Deflection")
t.diag(E1, r"White to move. Black's rook on a3 is loose, but it is not attacked. White's queen and rook are close to the black king.\par"
       r"\textbf{41.Qd8+ Bf8 42.Rh8+!! Kxh8 43.Qxf8+ Kh7 44.Qxa3}.\par"
       r"Landmarks: after 41...Bf8 the bishop blocks the check; 42.Rh8+ deflects the king; 43.Qxf8+ takes the bishop \emph{with check}, so Black has no time; 44.Qxa3 picks up the loose rook.",
       arrows=[("g5", "d8"), ("h2", "h8")], red=["a3", "f8"])
t.para(r"\textbf{Count:} White gave a rook (5) and won a bishop (3) and a rook (5), so White is a \textbf{piece up}. Stockfish rates it about \textbf{%s}. A quieter move like 41.%s is only about %s." % (ev(r1[0][1]), r1[1][0], ev(r1[1][1])))
t.newpage()
t.section("3. Check the Final Position")
t.diag(E2, r"Black to move. White's rook on h3 aims at the king, but White's queen on c2 and king on g1 are on squares a black knight can reach.\par"
       r"\textbf{25...Rxf1+ 26.Kxf1 Qxh3! 27.gxh3 Ne3+ 28.Ke2 Nxc2}.\par"
       r"Landmarks: the rook trade drags the king to f1; the queen sacrifice removes the h3 rook and opens the way; the knight forks king and queen from e3.",
       arrows=[("e6", "h3"), ("d5", "e3")], red=["f1", "c2"])
t.para(r"\textbf{Count:} the rooks were exchanged, Black gave the queen for a rook and then won White's queen. Black is a \textbf{rook up} (Stockfish about %s). Before playing 25...Rxf1+, Black must check the final position: is the knight on c2 trapped after 29.Kd3? No: 29...Nb4+ comes with check, and the knight is protected by the c5 pawn. The combination works." % ev(r2[0][1]))
t.box("Remember.", r"A combination is only finished when the final position is safe. Check for a trapped piece, a back-rank mate or a desperado before you start.")
t.section("4. Level Check")
t.para(r"Day 1 of your practice file is a test on Advanced 2. Write the full line for each problem, with landmarks, and count the material at the end.")
t.newpage()
t.summary([r"Deep calculation fails when you lose track of the position, not of the first move.",
           r"Fix landmarks after every capture and check.",
           r"Count material at the end of the line.",
           r"Look at the final position as a new puzzle: checks, captures, desperados, trapped pieces.",
           r"Check the final position before you play the first move."],
          [r"How many half-moves are three moves for each side?", r"What is a landmark?", r"In Section 2, why is 43.Qxf8 played with check so important?",
           r"In Section 3, what does Black check before playing 25...Rxf1+?", r"What is a desperado?"],
          ["Six", "A key change in the line that you fix in your mind", "Black has no time to save the rook on a3",
           "That the knight on c2 is not trapped after 29.Kd3 (29...Nb4+)", "A lost piece that takes as much as it can before it goes"])
t.build("A3_S01_Level_Check_and_Deep_Calculation_Theory")
if "theory" in sys.argv: raise SystemExit
p = ABook(COURSE, N, T, "practice", short="Deep Calculation")
p.practice_cover(["Level Check", "Deep Forcing Lines", "Count at the End", "Endgame Calculation", "Mixed Review"])
C = []
for th, q in [("sacrifice", "{s} to move. Find the strongest line."), ("defensiveMove", "{s} to move. Find the best defence."),
              ("rookEndgame", "{s} to move. Find the best plan."), ("exposedKing", "{s} to move. Attack the king."),
              ("intermezzo", "{s} to move. Find the strongest line."), ("pawnEndgame", "{s} to move and win.")]:
    C += [item(x, q) for x in pickc(f"{K}-1-{th}", th, 1, rmin=1700, rmax=1950, maxlen=9, used=USED)]
p.day(1, "Level Check", r"A test on Advanced 2. Write your candidates and your full main line for each problem." + SRC, C)
C = [item(x, "{s} to move. Calculate the whole forcing line.") for x in pickc(f"{K}-2", "middlegame", 6, rmin=1850, rmax=2150, maxlen=11, need=longer(7), used=USED)]
p.day(2, "Deep Forcing Lines", r"Every solution is at least four moves long. Fix your landmarks and write the full line." + SRC, C)
def count_item(x):
    d = item(x, "{s} to move. Find the combination and count the material at the end.")
    b = chess.Board(x["fen"]); w0, k0 = material(x["fen"])
    for m in x["sol"]: b.push_san(m)
    w1, k1 = material(b.fen()); me = chess.Board(x["fen"]).turn
    gain = ((w1 - k1) - (w0 - k0)) * (1 if me else -1)
    if gain > 0: d["a"] += f" Net gain at the end of the line: about {gain} point{'s' if gain != 1 else ''}."
    return d
C = [count_item(x) for x in pickc(f"{K}-3", "fork", 6, rmin=1850, rmax=2150, maxlen=9, need=longer(5), used=USED)]
p.day(3, "Count at the End", r"Each combination wins material. Write the line, then add up what each side gave and took." + SRC, C)
C = [item(x, "{s} to move. Calculate to the end.") for x in pickc(f"{K}-4", "endgame", 6, rmin=1850, rmax=2150, maxlen=11, need=longer(5), used=USED)]
p.day(4, "Endgame Calculation", r"Endgames demand exact calculation: count tempi, king routes and queening squares." + SRC, C)
C = []
for th, q in [("quietMove", "{s} to move. The best move is quiet."), ("mateIn3", "{s} to move. Mate in three."),
              ("clearance", "{s} to move. Find the strongest line."), ("deflection", "{s} to move. Find the strongest line."),
              ("discoveredAttack", "{s} to move. Find the strongest line."), ("promotion", "{s} to move. Calculate to the end.")]:
    C += [item(x, q) for x in pickc(f"{K}-5-{th}", th, 1, rmin=1950, rmax=2250, maxlen=11, used=USED)]
p.day(5, "Mixed Review", r"A mix of everything. Use landmarks and check every final position." + SRC, C)
p.answer_key(r"Next session: Endgame Studies for Calculation")
p.build("A3_S01_Level_Check_and_Deep_Calculation_Practice")
print("done")
