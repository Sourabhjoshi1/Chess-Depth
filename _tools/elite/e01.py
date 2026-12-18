from alib import *
import sys, gen, cdb2
COURSE = "Elite"; N, T = 1, "Level Check and Kotov's Tree of Analysis"; K = "e01"
USED = set()
P1 = "3r2k1/4bppp/pr1P4/1ppQ1q2/5B2/P4P2/1PPR2PP/5RK1 b - - 0 21"
P2 = "4r2k/p3Pqr1/1p2R3/4Qn1p/3P3P/2P3P1/P4P1K/4R3 b - - 6 41"
P3 = "3r3r/pp3Nq1/1bn3p1/5b1k/2Q1p3/2P4P/PP3PP1/4RRK1 w - - 4 24"
for pid, f in (("2mpqH", P1), ("o6hdM", P2), ("tSBSU", P3)): cdb2._mark(pid, f.split()[0])
r1 = analyse(P1, 22, 3); r2 = analyse(P2, 22, 3); r3 = analyse(P3, 22, 1)
assert [m for m, _, _ in r1] == ["Qxf4", "Qxd5", "Rbxd6"], r1
assert r2[0][0] == "Nxh4" and {r2[1][0], r2[2][0]} == {"Rxe7", "Nxe7"}, r2
assert r3[0][0] == "Qe2+" and r3[0][1].is_mate()
def wb(sc):
    """score from Black's point of view -> standard notation (+ is good for White) with words"""
    w = -sc.score() / 100
    word = "White winning" if w >= 3 else "White better" if w >= 1 else "Black winning" if w <= -3 else "Black better" if w <= -1 else "equal"
    return r"%s\newline(%s)" % (("%+.1f" % w).replace("-", "$-$"), word)
E = {m: wb(s) for m, s, _ in r1 + r2}
fix = lambda s: s
t = EBook(COURSE, N, T, "theory", short="Kotov's Tree")
t.learn([r"what the Elite course is about, and a short \textbf{level check} on Advanced 3;",
         r"how to build a \textbf{tree of analysis}: candidate moves first, then each branch once;",
         r"how to find the opponent's \textbf{best reply} in every branch, not the reply you hope for;",
         r"how to \textbf{evaluate the end} of each branch and compare the branches;",
         r"what \textbf{Kotov's syndrome} is, and how to avoid it."])
t.keywords([("Candidate move", "A move you will calculate seriously. List them all before you calculate any of them."),
            ("Branch", "One candidate move and the forced line that follows it."),
            ("Tree of analysis", "All the branches together, like a tree: one trunk (the position) and several branches."),
            ("Kotov's syndrome", "Calculating for a long time, finding that every line fails, then playing a new move you have not checked."),
            ("Evaluation", "Your judgement of the final position of a branch: winning, better, equal or worse.")])
t.box("Welcome to Elite.", r"Elite is ChessDepth's top course, for players rated about 2000 and above who are aiming at rating and title goals. Over 36 sessions in three terms you will train calculation at master level, material imbalances and sacrifices, the ideas AlphaZero brought to chess, professional preparation, the endgames title players need, and tournament play: planning a season, the clock, psychology and a full mock tournament.")
t.newpage()
t.section("1. The Tree of Analysis")
t.para(r"Grandmaster Alexander Kotov described a simple method in \emph{Think Like a Grandmaster} (1971). Strong players do not calculate by jumping from one idea to another. They work like this:")
t.items([r"\textbf{List the candidates.} Write down every serious move first: checks, captures, threats, and one quiet move if the position calls for it.",
         r"\textbf{Calculate each branch once.} Go to the end of the first branch, decide what you think of it, then move to the next. Do not go back and forth.",
         r"\textbf{Give the opponent their best reply.} In every branch, ask what a strong opponent would play, not what you want them to play.",
         r"\textbf{Evaluate the end of each branch}, then compare and choose."], enum=True)
t.box("Why it works.", r"Jumping between lines wastes time and makes you forget what you saw. A tree with clear branches lets you calculate each line once, deeply, and remember the result.")
t.section("2. A Tree with Three Branches")
t.diag(P1, r"Black to move. Black's queen on f5 and White's queen on d5 attack each other. White's pawn on d6 attacks the bishop on e7, and White's bishop on f4 is loose. Candidates: \textbf{21...Qxf4}, \textbf{21...Qxd5} and \textbf{21...Rbxd6}.", red=["f4", "d5", "d6"])
t.table(r"|p{2.3cm}|X|>{\raggedright\arraybackslash}p{2.6cm}|", ["Branch", "Main line", "Evaluation"],
        [[r"\textbf{21...Rbxd6?}", r"22.Qxf5! The black queen was loose. White wins it.", fix(E["Rbxd6"])],
         [r"\textbf{21...Qxd5}", r"22.Rxd5 Bf8 23.Rfd1. The d6 pawn is passed and strong, and Black is tied down.", "%s" % fix(E["Qxd5"])],
         [r"\textbf{21...Qxf4!}", r"22.dxe7 Qe3+ 23.Kh1 Rxd5 24.Rxd5 Qxe7, or 22.d7 Rd6 23.Re1 Rxd5 24.Rxd5. Black is a piece or more up.", fix(E["Qxf4"])]])
t.para(r"Notice the extra work in the third branch. After 21...Qxf4 White has \textbf{two serious replies}, 22.dxe7 and 22.d7, so the branch splits. A good tree checks both. Black's 22...Qe3+ is the key \emph{in-between check}: it gains the time to take White's queen with the d8 rook before White can take on d8.")
t.newpage()
t.section("3. The Tempting Capture")
t.diag(P2, r"Black to move. White's pawn on e7 is attacked twice. Candidates: \textbf{41...Nxe7}, \textbf{41...Rxe7} and \textbf{41...Nxh4}.", red=["e7", "h4"])
t.table(r"|p{2.3cm}|X|>{\raggedright\arraybackslash}p{2.6cm}|", ["Branch", "Main line", "Evaluation"],
        [[r"\textbf{41...Nxe7?}", r"42.Rh6+ Kg8 43.Rf6 chases the queen, and White's rooks and queen take over.", fix(E["Nxe7"])],
         [r"\textbf{41...Rxe7}", r"42.d5 Rxe6 43.dxe6. Safe, but nothing more.", fix(E["Rxe7"])],
         [r"\textbf{41...Nxh4!}", r"The threat is ...Nf3+, forking the king and the queen. 42.Rf6 Nf3+ 43.Rxf3 Qxf3 and Black wins the exchange.", fix(E["Nxh4"])]])
t.para(r"The capture on e7 looks natural: it wins a pawn. But the tree shows it is the \emph{worst} branch. The winning move does not take the pawn at all. It uses the knight fork on f3, which you only see if you list \textbf{every} candidate before you start calculating.")
t.section("4. Kotov's Syndrome")
t.para(r"Kotov warned about a common trap. A player calculates for 30 minutes, finds a problem in every line, gets tired, and then plays a \textbf{completely new move} without checking it. That move is often a blunder.")
t.items([r"If every branch fails, choose the \textbf{least bad} branch you have already checked.",
         r"If a new idea appears late, give it a short check of its own (the opponent's checks, captures and threats) before you play it.",
         r"Watch the clock: decide in advance roughly how much time a critical position deserves."])
r3b = analyse(P3, 20, 3); sg = {m: ("%+.1f" % (s.score() / 100)).replace("-", "$-$") for m, s, _ in r3b[1:]}
assert set(sg) == {"Rxe4", "g4+"}, sg
t.diag(P3, r"White to move. Before any long tree, look at every check first. 24.g4+? Kh4 lets the king slip away (about %s), and 24.Rxe4 Qxf7 leaves White worse (about %s). But \textbf{24.Qe2+! Kh4 25.g3+ Kxh3 26.Ng5\#} is mate. Checks are the most forcing branches, so they are the quickest to calculate and the first to check." % (sg["g4+"], sg["Rxe4"]), arrows=[("c4", "e2"), ("f7", "g5")])
t.section("5. Level Check")
t.para(r"Day 1 of your practice file is a test on Advanced 3. For each problem, write your candidates, the main line of each branch and your evaluation of the final position.")
t.summary([r"List all the candidate moves first: checks, captures, threats, then quiet moves.",
           r"Calculate each branch once, to the end, and do not jump between lines.",
           r"Give your opponent the best reply in every branch; a branch can split.",
           r"Evaluate the final position of each branch, then compare and choose.",
           r"Avoid Kotov's syndrome: never play a new, unchecked move after a long think."],
          [r"What is a branch?", r"In Section 2, why does 21...Rbxd6 fail?", r"In Section 2, what does 22...Qe3+ achieve?",
           r"In Section 3, which move wins, and what is the threat?", r"What is Kotov's syndrome?"],
          ["One candidate move and the forced line that follows it", "22.Qxf5: the black queen was loose",
           "It gains time to take White's queen with the d8 rook", "41...Nxh4, threatening ...Nf3+ forking king and queen",
           "Playing a new, unchecked move after a long think in which every line seemed to fail"])
t.build("E_S01_Level_Check_and_Kotovs_Tree_of_Analysis_Theory")
if "theory" in sys.argv: gen.done()
p = EBook(COURSE, N, T, "practice", short="Kotov's Tree")
p.practice_cover(["Level Check", "Build the Tree", "Find the Defence", "Evaluate the End", "Mixed Review"])
def res_item(x, q):
    d = item(x, q); d["a"] += " " + gen.outcome_text(x); return d
C = []
for th, q in [("sacrifice", "{s} to move. Find the strongest line."), ("defensiveMove", "{s} to move. Find the best defence."),
              ("rookEndgame", "{s} to move. Find the best plan."), ("quietMove", "{s} to move. The best move is quiet.")]:
    C += [item(x, q) for x in pickc(f"{K}-1-{th}", th, 1, rmin=2050, rmax=2300, maxlen=11, used=USED)]
p.day(1, "Level Check", r"A test on Advanced 3. Write your candidates and the full main line for each problem.", C)
C = [item(x, "{s} to move. Write at least three candidates, calculate each branch to the end, then choose.") for x in pickc(f"{K}-2", "middlegame", 4, rmin=2150, rmax=2400, maxlen=13, need=longer(7), used=USED)]
p.day(2, "Build the Tree", r"Every solution is at least four moves long. Build a full tree before you write your answer.", C)
C = [item(x, "{s} to move. Your opponent is attacking. Find the only defence.") for x in pickc(f"{K}-3", "defensiveMove", 4, rmin=2150, rmax=2400, maxlen=11, need=longer(3), used=USED)]
p.day(3, "Find the Defence", r"In these positions the natural moves lose. Check your opponent's best reply in every branch.", C)
C = [res_item(x, "{s} to move. Find the best line and evaluate the final position.") for x in pickc(f"{K}-4", "sacrifice", 4, rmin=2200, rmax=2450, maxlen=11, need=longer(5), used=USED)]
p.day(4, "Evaluate the End", r"Write the line, then judge the final position: winning, better, equal or worse, and why.", C)
C = []
for th, q in [("kingsideAttack", "{s} to move. Attack the king."), ("endgame", "{s} to move. Calculate to the end."),
              ("intermezzo", "{s} to move. Find the strongest line."), ("clearance", "{s} to move. Find the strongest line.")]:
    C += [item(x, q) for x in pickc(f"{K}-5-{th}", th, 1, rmin=2250, rmax=2500, maxlen=13, used=USED)]
p.day(5, "Mixed Review", r"The hardest day. Use the full tree method, and keep checks first.", C)
p.answer_key("Next session: Evaluating the Final Position")
p.build("E_S01_Level_Check_and_Kotovs_Tree_of_Analysis_Practice")
print("OK"); gen.done()
