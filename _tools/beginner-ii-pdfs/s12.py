from b2lib import *

N, T = 12, "Decoy and Deflection: a First Look"
U = set()

t = Book(N, T, "theory", short="Decoy and Deflection")
t.learn([r"what a \textbf{deflection} is: chasing a defender away from its job;",
         r"what a \textbf{decoy} is: luring a piece onto a bad square;",
         r"how to spot an \textbf{overloaded} defender;",
         r"how these ideas lead to simple two-move combinations."])
t.keywords([("Deflection", "Forcing a defending piece to leave the square or line it guards."),
            ("Decoy", "Luring an enemy piece (often the king or queen) onto a square where it can be attacked."),
            ("Overloaded", "A defender with two jobs. When it does one, it gives up the other."),
            ("Combination", "A forcing series of moves, often with a sacrifice, that wins something.")])
t.box("Note.", r"This is a first look. You will study these ideas in depth in Intermediate I. For now, learn to ask one question: \emph{which enemy piece is doing an important job, and can I make it stop?}")
t.newpage()
t.section("1. Deflection")
DF = pick("deflection", 1, rmin=600, rmax=1100, maxlen=3, used=U, need=lambda st, so, p: white(st, so) and len(so) == 3 and no_mate(st, so))[0]
fen, sol = DF["fen"], DF["sol"]
t.diag(fen, rf"White to move. A black piece guards something important. \textbf{{1.{X(sol[0])}!}} forces it to leave: after \textbf{{1...{X(sol[1])}}}, White plays \textbf{{2.{X(sol[2])}}} and wins material.\par"
       r"Ask: \emph{what is this defender protecting?} Then attack it, check the king, or offer a piece it must take." + r" \textit{(From a real game.)}")
t.section("2. Decoy")
DC = pick("attraction", 1, rmin=600, rmax=1300, maxlen=3, used=U, need=lambda st, so, p: white(st, so) and len(so) == 3)[0]
fen, sol = DC["fen"], DC["sol"]
t.diag(fen, rf"White to move. \textbf{{1.{X(sol[0])}!}} is a sacrifice that \textbf{{lures}} a black piece onto a bad square. After \textbf{{1...{X(sol[1])}}}, \textbf{{2.{X(sol[2])}}} punishes it.\par"
       r"A decoy often brings the king or queen to a square where it can be checked, forked or mated." + r" \textit{(From a real game.)}")
t.newpage()
t.section("3. The Overloaded Defender")
t.para(r"Look at every enemy defender and list its jobs. If one piece defends \textbf{two} things, attack one of them. When the defender recaptures, the other thing is left without protection.")
t.items([r"Find the defenders of the enemy king, back rank, and loose pieces.",
         r"Give each defender a list of jobs.",
         r"Any defender with two jobs is \textbf{overloaded}: attack one of the jobs.",
         r"Check: after the defender leaves, what can you take or mate?"], enum=True)
t.newpage()
t.summary([r"Deflection: make a defender leave its post.",
           r"Decoy: lure a piece onto a square where it can be attacked.",
           r"An overloaded defender has two jobs and cannot do both.",
           r"Checks and sacrifices are the usual tools.",
           r"Always ask: which enemy piece is doing an important job?"],
          [r"What is the difference between a deflection and a decoy?", r"What is an overloaded piece?"],
          ["Deflection chases a defender away; a decoy lures a piece onto a bad square", "A piece with two jobs at once"])
t.build("S12_Decoy_and_Deflection_Theory")

p = Book(N, T, "practice", short="Decoy and Deflection")
p.practice_cover(["Deflection", "Decoy", "Black to Move", "Overloaded Defenders", "Mixed Review"])
C = [best_item(x, rf"{S(x['fen'])} to move. Deflect the defender.") for x in pick("deflection", 6, rmin=600, rmax=1200, maxlen=3, used=U, need=lambda st, so, p: white(st, so))]
p.day(1, "Deflection", r"Chase the defender away from its job." + SRC, C)
C = [best_item(x, rf"{S(x['fen'])} to move. Lure a piece onto a bad square.") for x in pick("attraction", 6, rmin=600, rmax=1400, maxlen=3, used=U)]
p.day(2, "Decoy", r"Sacrifice to bring an enemy piece where you want it." + SRC, C)
C = [best_item(x, rf"{S(x['fen'])} to move. Deflect or decoy.") for x in pick("deflection", 6, rmin=700, rmax=1300, maxlen=3, used=U, need=black)]
p.day(3, "Black to Move", r"Black to move. Which white piece has an important job?" + SRC, C)
C = [best_item(x, rf"{S(x['fen'])} to move. One defender has two jobs. Use it.") for x in pick("deflection", 6, rmin=800, rmax=1500, maxlen=3, used=U, need=lambda st, so, p: len(so) == 3 and no_mate(st, so))]
C = pad(C, "capturingDefender", lambda x: best_item(x, rf"{S(x['fen'])} to move. Remove the defender."), rmin=800, rmax=1600, maxlen=3, used=U)
p.day(4, "Overloaded Defenders", r"Attack one of the defender's jobs." + SRC, C)
C = [best_item(x) for x in pick("deflection", 3, rmin=1000, rmax=1600, maxlen=3, used=U)]
C += [best_item(x) for x in pick("attraction", 3, rmin=1000, rmax=1600, maxlen=3, used=U)]
p.day(5, "Mixed Review", r"Deflections and decoys from real games." + SRC, C)
p.answer_key("Next session: mid-course arena and checkpoint.")
p.build("S12_Decoy_and_Deflection_Practice")
print("ok")
