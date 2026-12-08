from b2lib import *

N, T = 20, "Graduation: Final Test and Arena"
U = set()

t = Book(N, T, "theory", short="Graduation")
t.learn([r"a \textbf{review} of everything in Beginner II;",
         r"how the \textbf{final test} and the \textbf{graduation arena} work;",
         r"how to read your results;",
         r"what comes next in \textbf{Intermediate I}."])
t.keywords([("Final test", "30 problems on the whole course, done over five days."),
            ("Graduation arena", "Coached tournament games that finish the course."),
            ("Roadmap", "Your personal plan for the next level, made with your coach.")])
t.box("Congratulations!", r"You have reached the last session of Beginner II. Today you show what you have learnt.")
t.newpage()
t.section("1. Beginner II in One Page")
t.table("|c|X|", ["Session", "Key idea"],
        [["1--2", "Loose and hanging pieces; count attackers and defenders; capture with the cheapest piece first."],
         ["3--4", "List every check; mate in one; forcing moves first in a mate in two; quiet moves."],
         ["5--7", "Back-rank mate and luft; smothered, Anastasia's and Arabian mates; queen and bishop mates, Boden's mate."],
         ["8--10", "Double attacks with every piece; win pinned pieces with pawns; discovered and double check."],
         ["11--12", "Trap pieces on the edge; first look at decoy and deflection."],
         ["13", "Mid-course arena and checkpoint."],
         ["14--16", "Italian plans (c3--d4, Two Knights, ...Na5); a setup against 1.d4; opening traps."],
         ["17--18", "Passed pawns and breakthroughs; avoid stalemate, find stalemate tricks and perpetual checks."],
         ["19", "Ask what your opponent wants; trade when ahead; use your clock."]])
t.newpage()
t.section("2. The Final Test")
t.items([r"Five days, six problems a day, 30 problems in all.",
         r"Work alone, without moving the pieces. Write your answers in notation.",
         r"Then check with the answer key and add up your score."], enum=True)
t.table("|c|X|", ["Score", "What it means"],
        [["25--30", "Excellent. You are ready for Intermediate I."],
         ["18--24", "Good. Your coach will give you extra practice on your weakest topics."],
         ["Below 18", "Repeat the theory books and practice files of your weakest sessions before moving up."]])
t.section("3. The Graduation Arena")
t.para(r"You will play coached games with a 15+10 time control. Write down every move. After each game, you and your coach look at it together and write down one strength and one thing to improve.")
t.newpage()
t.section("4. What Comes Next: Intermediate I")
t.items([r"A full ``Checks, Captures, Attacks'' scan before every move.",
         r"Deflection, decoy and removing the guard in depth.",
         r"A complete opening repertoire for White and Black.",
         r"Pawn structures, prophylaxis and rook endgames."])
t.box("Keep going.", r"Every day: three puzzle streaks. Every week: two rapid games (15+10) and one review of your own game before you use an engine.")
t.newpage()
t.summary([r"Safety first: look for loose pieces and count exchanges.",
           r"Look at every check: mates in one and two.",
           r"Know the mating patterns.",
           r"Use double attacks, pins, discoveries, traps and deflections.",
           r"Play the opening with a plan, push passed pawns, never give up, and watch your clock."],
          [r"Which question do you ask after every move of your opponent?", r"How many problems are in the final test?"],
          ["What does my opponent want?", "30"])
t.build("S20_Graduation_Theory")

p = Book(N, T, "practice", short="Graduation")
p.practice_cover(["Safe Play", "Mates and Patterns", "Tactics", "Openings and Endgames", "Defence"])
C = [best_item(x, rf"{S(x['fen'])} to move. Win material.") for x in pick("hangingPiece", 3, rmin=1000, rmax=1600, maxlen=3, used=U, need=no_mate)]
C += [best_item(x, rf"{S(x['fen'])} to move. Win material.") for x in pick("capturingDefender", 3, rmin=900, rmax=1700, maxlen=3, used=U, need=no_mate)]
p.day(1, "Safe Play", r"Final test, part 1. Sessions 1 and 2." + SRC, C)
C = [mate_item(x, 2) for x in pick("mateIn2", 2, rmin=1100, rmax=1600, maxlen=3, used=U)]
C += [mate_item(x, (len(x['sol']) + 1) // 2) for x in pick("backRankMate", 2, rmin=1100, rmax=1700, maxlen=3, used=U, need=lambda st, so, p: is_back_rank(st, so))]
C += [mate_item(x, (len(x['sol']) + 1) // 2) for x in pick("smotheredMate", 1, rmin=600, rmax=2200, maxlen=3, used=U, need=lambda st, so, p: is_smothered(st, so))]
C += [mate_item(x, (len(x['sol']) + 1) // 2) for x in pick("mateIn2", 1, rmin=900, rmax=1700, maxlen=3, used=U, need=lambda st, so, p: is_queen_bishop(st, so))]
C = pad(C, "mateIn2", lambda x: mate_item(x, 2), rmin=1100, rmax=1700, maxlen=3, used=U)
p.day(2, "Mates and Patterns", r"Final test, part 2. Sessions 3 to 7." + SRC, C)
C = [best_item(x) for x in pick("fork", 1, rmin=1100, rmax=1600, maxlen=3, used=U, need=no_mate)]
C += [best_item(x) for x in pick("pin", 1, rmin=1100, rmax=1600, maxlen=3, used=U, need=no_mate)]
C += [best_item(x) for x in pick("discoveredAttack", 1, rmin=1100, rmax=1600, maxlen=3, used=U, need=no_mate)]
C += [best_item(x) for x in pick("trappedPiece", 1, rmin=600, rmax=2400, maxlen=5, used=U, need=no_mate)]
C += [best_item(x) for x in pick("deflection", 1, rmin=1100, rmax=1600, maxlen=3, used=U)]
C += [best_item(x) for x in pick("attraction", 1, rmin=1100, rmax=1700, maxlen=3, used=U)]
C = pad(C, "fork", best_item, rmin=1100, rmax=1700, maxlen=3, used=U, need=no_mate)
p.day(3, "Tactics", r"Final test, part 3. Sessions 8 to 12." + SRC, C)
C = [best_item(x) for x in pick("opening", 3, rmin=1000, rmax=1600, maxlen=3, used=U, need=lambda st, so, p: chess.Board(st).fullmove_number <= 12)]
C += [best_item(x) for x in pick("pawnEndgame", 2, rmin=900, rmax=1800, maxlen=5, used=U)]
C += [best_item(x) for x in pick("promotion", 1, rmin=1100, rmax=1700, maxlen=3, used=U)]
C = pad(C, "advancedPawn", best_item, rmin=1100, rmax=1700, maxlen=3, used=U)
p.day(4, "Openings and Endgames", r"Final test, part 4. Sessions 14 to 17." + SRC, C)
C = [best_item(x, rf"{S(x['fen'])} to move. Your opponent has a threat. Find the only good move.") for x in pick("defensiveMove", 4, rmin=1000, rmax=1700, maxlen=3, used=U)]
C += [best_item(x, rf"{S(x['fen'])} to move. Find the quiet move.") for x in pick("quietMove", 2, rmin=1000, rmax=1900, maxlen=3, used=U)]
C = pad(C, "defensiveMove", lambda x: best_item(x, rf"{S(x['fen'])} to move. Your opponent has a threat. Find the only good move."), rmin=1000, rmax=2000, maxlen=3, used=U)
p.day(5, "Defence", r"Final test, part 5. Sessions 18 and 19." + SRC, C)
p.answer_key("Well done! Next level: Intermediate I.")
p.build("S20_Graduation_Practice")
print("ok")
