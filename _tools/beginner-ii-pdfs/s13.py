from b2lib import *

N, T = 13, "Mid-Course Arena and Checkpoint"
U = set()

t = Book(N, T, "theory", short="Mid-Course Checkpoint")
t.learn([r"how the \textbf{mid-course arena} works;",
         r"how to use your \textbf{safety check} in every move of a real game;",
         r"what is in the \textbf{30-problem checkpoint test};",
         r"how to review your own games after the arena."])
t.keywords([("Arena", "A short coached tournament inside the class."),
            ("Checkpoint", "A test halfway through the course that shows what to review."),
            ("Score sheet", "The paper where you write down every move of your game."),
            ("Review", "Looking back at your game to find your mistakes and good moves.")])
t.box("Today.", r"There is no new theory today. You will \textbf{play} and you will \textbf{test} yourself on Sessions 1 to 12.")
t.newpage()
t.section("1. Arena Rules")
t.items([r"Time control: \textbf{15 minutes} for each player, plus \textbf{10 seconds} per move (or as your coach says).",
         r"Write down \textbf{every move} on your score sheet.",
         r"Before every move, do the ``Is it safe?'' check from Session 1.",
         r"Touch-move and good manners apply, as in a real tournament.",
         r"After each game, shake hands and look at the game together for two minutes."], enum=True)
t.section("2. What the Checkpoint Covers")
t.table("|c|X|", ["Day", "Topics"],
        [["1", "Loose pieces, hanging pieces and counting exchanges (Sessions 1--2)"],
         ["2", "Mate in one and mate in two (Sessions 3--4)"],
         ["3", "Back-rank, knight, rook, queen and bishop mates (Sessions 5--7)"],
         ["4", "Double attacks, pins and discoveries (Sessions 8--10)"],
         ["5", "Trapped pieces, decoy and deflection (Sessions 11--12)"]])
t.newpage()
t.section("3. Reviewing Your Arena Games")
t.items([r"Find the moment where the \textbf{material changed}. Who lost a piece, and why?",
         r"Was a piece \textbf{hanging} or \textbf{loose}? Did you or your opponent miss it?",
         r"Did anyone miss a \textbf{check}, a \textbf{mate} or a \textbf{double attack}?",
         r"Write one sentence: \emph{In my next game I will \dots}"], enum=True)
t.section("4. Your Score")
t.table("|c|X|", ["Score", "What it means"],
        [["25--30", "Excellent. You are ready for the second half of the course."],
         ["18--24", "Good. Review the days where you lost the most points."],
         ["Below 18", "Read the theory books for your weakest topics again, and redo those practice files."]])
t.newpage()
t.summary([r"Play with a safety check on every move.",
           r"Write down your games, then review them.",
           r"The checkpoint tests Sessions 1 to 12.",
           r"Use your score to choose what to review."],
          [r"What do you do before every move in the arena?", r"What is the first thing to look for when you review a game?"],
          [r"The ``Is it safe?'' check", "The moment the material changed"])
t.build("S13_Mid_Course_Checkpoint_Theory")

p = Book(N, T, "practice", short="Mid-Course Checkpoint")
p.practice_cover(["Safe Play", "Mates", "Mating Patterns", "Tactics", "Traps and Deflection"])
C = [best_item(x, rf"{S(x['fen'])} to move. Win material.") for x in pick("hangingPiece", 6, rmin=700, rmax=1300, maxlen=3, used=U, need=no_mate)]
p.day(1, "Safe Play", r"Test: Sessions 1 and 2. Find the free piece or the winning exchange." + SRC, C)
C = [mate_item(x) for x in pick("mateIn1", 3, rmin=900, rmax=1400, maxlen=1, used=U)]
C += [mate_item(x, 2) for x in pick("mateIn2", 3, rmin=900, rmax=1400, maxlen=3, used=U)]
p.day(2, "Mates", r"Test: Sessions 3 and 4." + SRC, C)
C = [mate_item(x, (len(x['sol']) + 1) // 2) for x in pick("backRankMate", 2, rmin=900, rmax=1500, maxlen=3, used=U, need=lambda st, so, p: is_back_rank(st, so))]
C += [mate_item(x, (len(x['sol']) + 1) // 2) for x in pick("smotheredMate", 2, rmin=600, rmax=2000, maxlen=3, used=U, need=lambda st, so, p: is_smothered(st, so))]
C += [mate_item(x, (len(x['sol']) + 1) // 2) for x in pick("mateIn2", 2, rmin=900, rmax=1500, maxlen=3, used=U, need=lambda st, so, p: is_queen_bishop(st, so))]
p.day(3, "Mating Patterns", r"Test: Sessions 5 to 7." + SRC, C)
C = [best_item(x, rf"{S(x['fen'])} to move. Find the double attack.") for x in pick("fork", 2, rmin=900, rmax=1400, maxlen=3, used=U, need=no_mate)]
C += [best_item(x, rf"{S(x['fen'])} to move. Use the pin.") for x in pick("pin", 2, rmin=900, rmax=1400, maxlen=3, used=U, need=no_mate)]
C += [best_item(x, rf"{S(x['fen'])} to move. Find the discovery.") for x in pick("discoveredAttack", 2, rmin=900, rmax=1400, maxlen=3, used=U, need=no_mate)]
p.day(4, "Tactics", r"Test: Sessions 8 to 10." + SRC, C)
C = [best_item(x, rf"{S(x['fen'])} to move. Trap a piece.") for x in pick("trappedPiece", 3, rmin=600, rmax=2200, maxlen=5, used=U, need=no_mate)]
C += [best_item(x, rf"{S(x['fen'])} to move. Deflect or decoy.") for x in pick("deflection", 3, rmin=900, rmax=1500, maxlen=3, used=U)]
C = pad(C, "attraction", lambda x: best_item(x, rf"{S(x['fen'])} to move. Deflect or decoy."), rmin=900, rmax=1700, maxlen=3, used=U)
p.day(5, "Traps and Deflection", r"Test: Sessions 11 and 12." + SRC, C)
p.answer_key("Next session: Italian Game plans.")
p.build("S13_Mid_Course_Checkpoint_Practice")
print("ok")
