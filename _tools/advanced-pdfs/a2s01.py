from alib import *
import sys
COURSE = "Advanced 2"; N, T = 1, "Level Check and Kotov's Tree of Analysis"; K = "a2s01"
USED = set()
E1 = "r3r3/2q2pk1/p4npp/1bp3Q1/1p3N1P/5N2/PPP2PP1/3R2KR w - - 0 21"
r = analyse(E1, 22, 4); print(r); assert [m for m, _, _ in r[:1]] == ["Qxf6+"]
ev1 = {m: s for m, s, _ in r}
t = ABook(COURSE, N, T, "theory", short="Kotov's Tree of Analysis")
t.learn([r"what Advanced 2 is about, and a short \textbf{level check} on Advanced 1;",
         r"how to build a \textbf{tree of analysis}: candidate moves first, then each branch once;",
         r"how to choose between branches by comparing their \textbf{final positions};",
         r"\textbf{Kotov's syndrome}: calculating for a long time and then playing a move you never checked;",
         r"how to look for your opponent's \textbf{best reply} in every branch."])
t.keywords([("Tree of analysis", "The candidate moves and the main replies to each, calculated in an orderly way."),
            ("Branch", "One candidate move together with the line that follows it."),
            ("Trunk", "The current position, where the tree starts."),
            ("Kotov's syndrome", "After long calculation in a complicated position, playing an unchecked move in a hurry."),
            ("Evaluation", "Your judgement of the final position of a branch: winning, better, equal, worse or losing.")])
t.box("Welcome to Advanced 2.", r"In Advanced 1 you built a calculation routine, a tournament repertoire and a feeling for the main pawn structures. Advanced 2 is about \textbf{decisions in complicated positions}: calculating several candidate moves without getting lost, handling imbalances and the initiative, adding a second opening weapon, and analysing your games like a master.")
t.newpage()
t.section("1. Kotov's Tree of Analysis")
t.para(r"Grandmaster Alexander Kotov taught a simple discipline for calculation. In a critical position:")
t.items([r"\textbf{List all the candidate moves first}, before you calculate any of them. Write them down mentally, most forcing first.",
         r"\textbf{Calculate each branch once}, carefully, to a position you can judge. Do not jump back and forth between branches.",
         r"\textbf{Give each branch an evaluation} and compare them. Then play the move with the best final position."], enum=True)
t.box("Tip.", r"Three candidate moves are usually enough. If a branch clearly loses, stop calculating it and move on to the next one.")
t.section("2. A Tree in Practice")
t.diag(E1, r"White to move. Three captures and checks catch the eye: \textbf{Qxf6+}, \textbf{Nd5} and \textbf{Ne6+}. Build the tree before you choose.\par"
       r"The black king on g7 and queen on c7 are on squares a knight can fork from \textbf{d5} and \textbf{e6}. The knight on f6 guards d5, so how can White remove it?",
       red=["g7", "c7", "f6"])
t.table(r"|l|>{\raggedright\arraybackslash}X|c|", ["Branch", "Main line", "Stockfish"],
        [[r"\textbf{21.Qxf6+!}", r"21...Kxf6 22.Nd5+ Kf5 23.Nxc7: the queen sacrifice removes the defender and the knight forks king and queen. White gets the queen back and ends up a piece ahead.", ev(ev1["Qxf6+"])],
         [r"21.Nd5?", r"21...Nxd5! 22.Qxd5 Red8: the f6 knight takes on d5, and the fork never happens.", ev(ev1["Nd5"])],
         [r"21.Ne6+?", r"21...Rxe6: the rook simply takes the knight.", ev(ev1["Ne6+"])]])
t.para(r"Only after comparing all three final positions do we know that \textbf{21.Qxf6+!} is the move. The most spectacular branch is also the best here, but it is the tree, not the excitement, that tells us so.")
t.newpage()
t.section("3. Kotov's Syndrome")
t.para(r"Kotov described a common tournament disaster. A player calculates one candidate for twenty minutes and finds a problem. Then a second candidate, and another problem. Short of time and tired, the player suddenly plays a \textbf{third move that was never calculated}, and it loses at once.")
t.box("The cure.", r"Decide your candidate list at the start. If every branch has problems, choose the one with the \emph{least bad} final position, but never play a move you have not checked. Use your blunder check from Advanced 1 before pressing the clock.")
t.section("4. The Opponent's Best Reply")
t.para(r"A tree is only as good as the replies you consider. In each branch, look for your opponent's strongest answer, not the one you hope for. Check especially:")
t.items([r"\textbf{checks and captures} for the opponent, including in-between moves;",
         r"\textbf{backward and long moves}, which are easy to overlook;",
         r"\textbf{quiet defensive moves} that cover the key square, like 21...Nxd5 in branch two above."])
t.section("5. Level Check")
t.para(r"Day 1 of your practice file is a test on Advanced 1: calculation, attack and defence, structures and endgames. Work alone and write your candidate moves for every problem, not only the answer.")
t.newpage()
t.summary([r"List all candidate moves first, most forcing first.",
           r"Calculate each branch once, to a position you can judge.",
           r"Compare the final positions and play the best one.",
           r"Kotov's syndrome: never play a move you have not calculated, even when short of time.",
           r"In every branch, look for the opponent's best reply, including quiet and backward moves."],
          [r"What is a branch?", r"Why should you list candidates before calculating?", r"In Section 2, why does 21.Nd5 fail?",
           r"What is Kotov's syndrome?", r"Name two kinds of replies that are easy to overlook."],
          ["A candidate move and the line that follows", "So that you calculate each once and do not forget a move",
           "21...Nxd5 removes the knight before it can fork", "Playing an unchecked move after long calculation", "Backward moves and quiet defensive moves"])
t.build("A2_S01_Level_Check_and_Kotovs_Tree_of_Analysis_Theory")
if "theory" in sys.argv: raise SystemExit
p = ABook(COURSE, N, T, "practice", short="Kotov's Tree of Analysis")
p.practice_cover(["Level Check", "Build the Tree", "The Best Reply", "Longer Branches", "Mixed Review"])
C = []
for th, q in [("sacrifice", "{s} to move. Find the strongest line."), ("defensiveMove", "{s} to move. Find the best defence."),
              ("rookEndgame", "{s} to move. Find the best plan."), ("kingsideAttack", "{s} to move. Attack!"),
              ("pin", "{s} to move. Win material."), ("pawnEndgame", "{s} to move and win.")]:
    C += [item(x, q) for x in pickc(f"{K}-1-{th}", th, 1, rmin=1550, rmax=1800, maxlen=7, used=USED)]
p.day(1, "Level Check", r"A test on Advanced 1. For each problem write your candidate moves, then your main line." + SRC, C)
C = [cmp_item(x, 3) for x in pickc(f"{K}-2a", "fork", 3, rmin=1650, rmax=1950, maxlen=7, used=USED)]
C += [cmp_item(x, 3) for x in pickc(f"{K}-2b", "attraction", 3, rmin=1650, rmax=1950, maxlen=7, used=USED)]
p.day(2, "Build the Tree", r"Three candidate moves are given. Calculate each branch once, write its evaluation, then choose. Evaluations in the answers are Stockfish scores for the side to move (+1.0 is about a pawn)." + SRC, C)
C = [thr_item(x) for x in pickc(f"{K}-3", "defensiveMove", 6, rmin=1650, rmax=1950, maxlen=7, used=USED)]
p.day(3, "The Best Reply", r"Your opponent is threatening something. Find the threat, then the move that meets it best." + SRC, C)
C = [item(x, "{s} to move. Calculate the whole line.") for x in pickc(f"{K}-4", "middlegame", 6, rmin=1700, rmax=1950, maxlen=9, need=longer(5), used=USED)]
p.day(4, "Longer Branches", r"Each solution is at least three moves long. Write the full line, including your opponent's best replies." + SRC, C)
C = []
for th, q in [("intermezzo", "{s} to move. Look for an in-between move."), ("quietMove", "{s} to move. The best move is quiet."),
              ("mateIn3", "{s} to move. Mate in three."), ("deflection", "{s} to move. Find the strongest line."),
              ("endgame", "{s} to move. Calculate to the end."), ("clearance", "{s} to move. Find the strongest line.")]:
    C += [item(x, q) for x in pickc(f"{K}-5-{th}", th, 1, rmin=1800, rmax=2050, maxlen=9, used=USED)]
p.day(5, "Mixed Review", r"A mix of everything. Build a small tree for each problem." + SRC, C)
p.answer_key(r"Next session: Defensive Resources in Calculation")
p.build("A2_S01_Level_Check_and_Kotovs_Tree_of_Analysis_Practice")
print("done")
