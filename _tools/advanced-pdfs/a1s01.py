from alib import *
COURSE = "Advanced 1"; N, T = 1, "Level Check and a Calculation Routine"
USED = set()
# ---------- verify theory positions ----------
E1 = "1rb1qrk1/3n2p1/p1n1p1P1/3pPp2/1p1P1P2/2p1Q3/PPP1N1P1/1K1R1B1R w - - 1 19"
E2 = "2kr3r/ppp5/3p3p/8/3b1ppP/1Pn5/2PRBPPB/4KR2 w - - 0 27"
E3 = "2R5/1p3Kpk/7p/4NP2/8/6r1/pr6/8 w - - 0 44"
assert fastest(E1, 20) == (3, ["Rh8+"]), fastest(E1, 20)
r2 = analyse(E2, 20, 3); print(r2); assert r2[0][0] == "Bxg4+"
assert fastest(E3, 20) == (2, ["Ng6"]), fastest(E3, 20)
b2 = B(E2); b2.push_san("Rxd4"); r2b = analyse(b2.fen(), 20, 1); print("27.Rxd4", r2b)
t = ABook(COURSE, N, T, "theory", short="Calculation Routine")
t.learn([r"what Advanced 1 is about, and a short \textbf{level check} on Intermediate 3;",
         r"a four-step \textbf{calculation routine} to use in every critical position;",
         r"why \textbf{forcing moves} (checks, captures and threats) come first;",
         r"how to look for your \textbf{opponent's} forcing moves, including in-between moves;",
         r"how to \textbf{check the final position} of a line, and why the best move is sometimes quiet."])
t.keywords([("Forcing move", "A check, a capture or a direct threat. The opponent must answer it."),
            ("Candidate move", "One of the two or three moves you choose to calculate seriously."),
            ("In-between move", "A forcing move inserted before the expected move, such as a check before a recapture."),
            ("Quiet move", "A move that is not a check or capture but creates a threat that cannot be stopped."),
            ("Final position", "The position at the end of the line you calculate. Judge it before you play the first move."),
            ("Blunder check", "A last look at the opponent's checks, captures and threats before you press the clock.")])
t.box("Welcome to Advanced 1.", r"You can already spot most two-move tactics and you know the main openings, structures and endgames from the Intermediate courses. In Advanced 1 we turn this knowledge into \textbf{tournament results}: accurate calculation of longer lines, attacking and defending with a plan, a real tournament repertoire, and the key technical endgames.")
t.newpage()
t.section("1. A Calculation Routine")
t.para(r"Strong players do not calculate every move. They calculate in \textbf{critical positions}: when there are forcing moves, when the opponent has just changed the position, or when a decision cannot be undone. In those positions, use the same routine every time:")
t.items([r"\textbf{What does my opponent want?} Look at the last move. What does it attack, and what is the threat?",
         r"\textbf{Forcing moves for both sides.} List every check, capture and threat, for you \emph{and} for your opponent.",
         r"\textbf{Choose two or three candidates.} Start with the most forcing move, but always compare it with one alternative.",
         r"\textbf{Calculate to a quiet position, judge it, then blunder-check.} Count material, look at king safety, and make sure your opponent has no forcing reply at the end."], enum=True)
t.box("Tip.", r"Calculate each candidate \textbf{once}, carefully, to the end. Jumping between lines wastes time and leads to mistakes. In Advanced 2 you will learn Kotov's tree of analysis, which builds on this routine.")
t.section("2. Forcing Moves First")
t.diag(E1, r"White to move. White's queen and the g6 pawn are close to the black king, and the h-file is open.\par"
       r"The most forcing move is the check \textbf{Rh8+}, so calculate it first.\par"
       r"\textbf{19.Rh8+! Kxh8 20.Qh3+ Kg8 21.Qh7\#}. The rook sacrifice drags the king to h8, and the queen arrives on the h-file with check. Every white move is forcing, so Black never has time to defend.",
       arrows=[("h1", "h8")], red=["h8"])
t.para(r"Notice how short this calculation is when you only look at forcing moves: Black's replies are almost all forced. That is why we check forcing moves first. A slower move like 19.g4 keeps only a small edge (about +1.4), because Black gets time to defend.")
t.newpage()
t.section("3. Your Opponent's Forcing Moves")
t.diag(E2, r"White to move. Black's bishop on d4 is attacked by the rook on d2, and it looks natural to take it at once with \textbf{27.Rxd4?}.\par"
       r"But look at Black's forcing replies. After \textbf{27.Rxd4? Rde8!} the bishop on e2 is attacked by the rook and the knight, and it cannot move because of the pin to the king. Black wins it back, and Stockfish rates Black as clearly better (about \textbf{-3}).\par"
       r"The right move is the in-between move \textbf{27.Bxg4+!}: the bishop escapes \emph{with check} and wins a pawn. Only after \textbf{27...Kb8} does White take the bishop with \textbf{28.Rxd4}, and White is winning (about \textbf{+4.8}).",
       arrows=[("e2", "g4")], red=["d4", "g4"])
t.box("Remember.", r"Before you recapture, ask whether \emph{your opponent} has a check, capture or threat to insert first. In-between moves are easy to miss because we expect the game to continue ``normally''.")
t.section("4. Check the Final Position")
t.diag(E3, r"White to move. White has a rook and knight against two rooks, and Black's a-pawn is about to promote.\par"
       r"Checks like \textbf{Rh8+} lead nowhere: \textbf{44.Rh8+? Kxh8} and Black wins. The winning move is quiet: \textbf{44.Ng6!} The knight covers h8 and f8, and White threatens \textbf{Rh8\#}. Black cannot stop it, for example \textbf{44...h5 45.Rh8\#}.\par"
       r"When you calculate, do not stop at the first exciting move. Judge the final position, and if the forcing moves fail, look for a quiet move that creates a threat.",
       arrows=[("e5", "g6")], red=["h8"])
t.section("5. Level Check")
t.para(r"The first day of your practice file is a short test on Intermediate 3: tactics, defence and endgames. Do it without moving the pieces and without help, and write down your main line for each problem. Your coach will use it to plan your first weeks in Advanced 1.")
t.newpage()
t.summary([r"Calculate seriously in critical positions, not on every move.",
           r"Step 1: what does my opponent want? Step 2: forcing moves for both sides.",
           r"Step 3: choose two or three candidates and compare them. Step 4: calculate to a quiet position, judge it, blunder-check.",
           r"Forcing moves come first because they limit the opponent's replies.",
           r"Before recapturing, look for in-between moves, for you and for your opponent.",
           r"If the forcing moves fail, look for a quiet move that creates an unstoppable threat."],
          [r"Name the three kinds of forcing moves.", r"Why should you list your opponent's forcing moves too?",
           r"In Section 3, what is wrong with 27.Rxd4 at once?", r"In Section 4, what does 44.Ng6 threaten?",
           r"What is a blunder check?"],
          ["Checks, captures and threats", "To find their in-between moves and threats before they surprise you",
           "27.Rxd4? Rde8 wins White's pinned bishop; 27.Bxg4+ saves it with check first", "Rh8 mate", "A last look at the opponent's checks, captures and threats before you move"])
t.build("A1_S01_Level_Check_and_a_Calculation_Routine_Theory")

import sys
if "theory" in sys.argv: raise SystemExit
# ---------- practice ----------
p = ABook(COURSE, N, T, "practice", short="Calculation Routine")
p.practice_cover(["Level Check", "Forcing Moves First", "Compare Two Candidates", "What Is the Threat?", "Mixed Review"])
def ln(x): return line_text(x["fen"], x["sol"])
def item(x, q):
    return dict(fen=x["fen"], q=q.format(s=S(x["fen"])), a=rf"\textbf{{{X(x['sol'][0])}}}. {ln(x)}.", lines=2)
# Day 1 level check
C = []
for th, q in [("attraction", "{s} to move. Find the combination."), ("defensiveMove", "{s} to move. Find the only good defence."),
              ("rookEndgame", "{s} to move. Find the winning plan."), ("deflection", "{s} to move. Win material."),
              ("clearance", "{s} to move. Clear the way for a strong move."), ("pawnEndgame", "{s} to move and win.")]:
    C += [item(x, q) for x in pickc("a1s01-1-"+th, th, 1, rmin=1400, rmax=1700, maxlen=5, used=USED)]
p.day(1, "Level Check", r"A test on Intermediate 3. Work alone, do not move the pieces, and write your main line." + SRC, C)
# Day 2 forcing moves first: longer forcing lines
long3 = lambda st, so, p=None: len(so) >= 5
C = [item(x, "{s} to move. Use forcing moves only. Write the whole line.") for x in pickc("a1s01-2", "kingsideAttack", 4, rmin=1500, rmax=1800, maxlen=7, need=long3, used=USED)]
C = pad(C, "sacrifice", lambda x: item(x, "{s} to move. Use forcing moves only. Write the whole line."), rmin=1500, rmax=1800, maxlen=7, need=long3, used=USED)
p.day(2, "Forcing Moves First", r"Every solution is a chain of checks, captures and threats, at least three moves long. Write the full line before you check the answer." + SRC, C)
# Day 3 compare two candidates
def cmp_item(x):
    fen = x["fen"]; r = analyse(fen, 18, 2); good, bad = r[0][0], r[1][0]
    a, b_ = sorted([good, bad])
    return dict(fen=fen, q=rf"{S(fen)} to move. Compare \textbf{{{X(a)}}} and \textbf{{{X(b_)}}}. Which one is better, and why?", lines=2,
                a=rf"\textbf{{{X(good)}}} is better ({ev(r[0][1])}): {ln(x)}. After \textbf{{{X(bad)}}} the evaluation is only {ev(r[1][1])}.")
def two_good(st, so, p=None):
    r = analyse(st, 16, 2); return len(r) > 1 and (r[1][2].count(" ") > 0)
C = [cmp_item(x) for x in pickc("a1s01-3", "fork", 3, rmin=1500, rmax=1850, maxlen=5, used=USED)]
C += [cmp_item(x) for x in pickc("a1s01-4", "pin", 3, rmin=1500, rmax=1850, maxlen=5, used=USED)]
p.day(3, "Compare Two Candidates", r"Two moves are given. Calculate both before you decide. The evaluations in the answers are Stockfish scores from the side to move's point of view (+1.0 is about a pawn)." + SRC, C)
# Day 4 what is the threat
def thr_item(x):
    d = item(x, "{s} to move. First find your opponent's threat, then the best move."); th = threat(x["fen"])
    if th: d["a"] = rf"Threat: \textbf{{{X(th[0])}}}. Best: " + d["a"]
    elif chess.Board(x["fen"]).is_check(): d["a"] = r"You are in check, so first find the safest way out. Best: " + d["a"]
    return d
C = [thr_item(x) for x in pickc("a1s01-5", "defensiveMove", 6, rmin=1500, rmax=1900, maxlen=5, used=USED)]
p.day(4, "What Is the Threat?", r"Your opponent has a strong threat. Write the threat first, then find the move that deals with it." + SRC, C)
# Day 5 mixed review
C = []
for th, q in [("intermezzo", "{s} to move. Look for an in-between move."), ("quietMove", "{s} to move. The best move is quiet."),
              ("mateIn3", "{s} to move. Mate in three."), ("discoveredAttack", "{s} to move. Find the strongest line."),
              ("endgame", "{s} to move. Calculate to the end."), ("sacrifice", "{s} to move. Find the strongest line.")]:
    C += [item(x, q) for x in pickc("a1s01-6-"+th, th, 1, rmin=1650, rmax=2000, maxlen=7, used=USED)]
p.day(5, "Mixed Review", r"A mix of everything in this session. Use the four-step routine on every problem." + SRC, C)
p.answer_key(r"Next session: Quiet Moves Inside Combinations")
p.build("A1_S01_Level_Check_and_a_Calculation_Routine_Practice")
print("done")
