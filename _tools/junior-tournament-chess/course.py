"""Book 1: Course Book."""
import sys
from common import *

def plan(b, w, extra=None):
    test = {3: 1, 6: 2, 9: 3, 12: 4}.get(w)
    rows = [
        ["Day 1", "Read the first half of this chapter. Set up every diagram on a real board and play through the moves.", "30 min"],
        ["Day 2", "Finish the chapter and solve \\emph{Your turn}. Then Workbook, Week %d, Day 1." % w, "45 min"],
        ["Day 3", "Workbook Day 2. Play two games at a slow time control (15 minutes + 10 seconds or longer).", "60 min"],
        ["Day 4", "Workbook Day 3. Review one of your games with the Game Review sheet in Book 3.", "45 min"],
        ["Day 5", "Workbook Day 4. Read the key points again.", "30 min"],
        ["Day 6", "Workbook Day 5. Play two more slow games.", "60 min"],
        ["Day 7", ("Test %d in Book 4 (45 minutes), then mark it with the answers." % test) if test else "Rest day, or play in a tournament if there is one this week.", "45 min" if test else "--"],
    ]
    if extra: rows[extra[0]][1] = extra[1]
    b.sub("Your week")
    b.table("l X l", ["Day", "What to do", "Time"], [[r[0], r[1], r[2]] for r in rows])
    b.add(r"{\small\color{black!60} Tick each day off on the tracker in Book 5. Missed a day? Do it tomorrow. Finishing all twelve weeks matters more than finishing each week on time.}")

YT = []   # (week, start number, [puzzles]) for the answers appendix
def yourturn(b, w, yt):
    b.section("Your turn")
    b.p("Solve these six positions before you start the workbook. Write your answer under each board, then check it in the answers at the back of this book.")
    YT.append((w, yt))
    b.grid([dict(fen=x["fen"], q=q_for(x)) for x in yt], cols=3, lines=1)

def ex(b, x, lead, wide=False):
    if x["sol"][-1].endswith("#") and not any(w in lead.lower() for w in ("mate", "king", "ends the game", "escape")):
        lead = lead + " (This one ends the game.)"
    nf = num_first(x)
    t = r"%s\par\smallskip\textbf{Solution: %s%s}\enspace %s" % (lead, nf, "" if nf.endswith("\\#") else "!", narrate(x))
    (b.example_wide if wide else b.example)(x["fen"], t)

# =====================================================================
def week1(b):
    e, yt, _ = split(1)
    b.chapter("Week 1", "Safety First: How to Stop Blundering",
              "Most junior games are not won by brilliant moves. They are lost by one careless move. This week you build the habit that stops that happening.",
              ["learn a short thinking routine to use before every move",
               "check every capture, check and threat on the board",
               "take free pieces and stop giving pieces away",
               "use the routine in your own games, not only in puzzles"])
    b.section("Why players lose games")
    b.p("Look at any junior tournament. Most games between players rated 800 to 1500 are decided by a piece left loose, a fork that nobody noticed or a mate in one that was missed. The player who makes fewer of these mistakes usually wins, even if the other player knows more openings.")
    b.p("That is good news. You do not need to know everything about chess to win more games. You need to stop giving away material and start taking what your opponent gives you. That is a habit, and habits can be trained.")
    b.section("The CCT check: checks, captures, threats")
    b.p("Before you choose a move, look at the board through your opponent's eyes and then through your own. Strong players check three kinds of forcing moves first, because forcing moves change the game fastest:")
    b.items([r"\textbf{Checks.} Every check, for both sides. A check forces a reply, so it can set up a fork, a mate or a winning capture.",
             r"\textbf{Captures.} Every capture, for both sides. Ask: is this piece defended? Who wins the exchange?",
             r"\textbf{Threats.} What does my opponent want to do next move? What can I attack?"])
    b.coach(r"Say it in your head before every move: \emph{checks, captures, threats}. At first it feels slow. After two weeks it takes a few seconds and you will be surprised how many free pieces you see.")
    b.section("Take what is given")
    b.p("Your opponent will often leave a piece undefended. Before you play your plan, always ask: is anything free? Here is a typical example.")
    ex(b, e[0], "Is any piece loose? Look at every capture.")
    b.p("Free pieces are not always easy to see, because the piece that captures may be far away. Look along every line from your queen, rooks and bishops, and check every knight jump.")
    ex(b, e[4], "Before you think about plans, check every capture.")
    b.section("Checks first: look for mate")
    b.p("Every move, look at every check you can give. Most checks lead nowhere, but sometimes one of them is mate. It only takes a moment to look.")
    ex(b, e[1], "There is a check here that ends the game.")
    b.section("The blunder check")
    b.p("After you have chosen your move, stop. Before you touch a piece, do one last check:")
    b.items(["Imagine the move on the board.", "What can my opponent capture now?", "What checks can my opponent give now?", "Did my move leave a piece or a square undefended?"],
            enum=True)
    b.p("If the answer to any of these worries you, look again. This ten-second check is the most valuable habit in this whole course.")
    ex(b, e[2], "Pieces can also be trapped: attacked with nowhere to go.")
    b.watch(r"The most common blunder is moving a piece that was \emph{defending} something. Before you move a piece, ask: what was it guarding?")
    ex(b, e[3], "Use the full routine: checks, captures, threats.")
    b.tourn(r"In a tournament game, keep your hands in your lap while you think. Only reach for a piece after the blunder check, because a touched piece must be moved. Then move, press the clock and write the move down. (Under FIDE rules you must not write your move before you play it. Book 3 explains the rules for score sheets.)")
    yourturn(b, 1, yt)
    b.keypoints(["Most junior games are lost by blunders, not won by brilliance.",
                 "Before every move: checks, captures, threats, for both sides.",
                 "Always ask: is anything free?",
                 "Look at every check. Sometimes one is mate.",
                 "Before you touch a piece, do the blunder check."])
    plan(b, 1)

def week2(b):
    e, yt, _ = split(2)
    b.chapter("Week 2", "Forks: Attack Two Things at Once",
              "One move, two targets. Your opponent can only save one of them, so you win the other.",
              ["understand why a fork wins material", "find knight, queen and pawn forks", "use a check to set up a fork", "spot forks your opponent is planning"])
    b.section("What is a fork?")
    b.p("A fork is a move that attacks two or more enemy pieces at the same time. Your opponent can usually move only one of them, so you capture the other. Any piece can fork, even a pawn or the king.")
    b.p("The best forks include a check. Your opponent must answer the check first, so the second piece is lost for sure.")
    ex(b, e[0], "Look for a piece that can attack two targets at once.")
    b.section("Knight forks")
    b.p("Knights are the best forking pieces. A knight attacks up to eight squares, it jumps over other pieces, and a queen or rook attacked by a knight cannot attack it back.")
    b.p("Knight forks are hard to see because the targets are not on the same line. Train your eye: when two enemy pieces are a knight's jump apart from the same square, look for a way to put your knight there.")
    ex(b, e[1], "Find the square that attacks two pieces at once.")
    b.coach(r"Learn the \emph{forking squares}. If the enemy king is on g8 and the queen on d8, which squares attack both with a knight? (Answer: e7 and f6 are worth checking; there are others.) Doing this in your head trains your eye for forks.")
    b.section("Queen and pawn forks")
    b.p("The queen moves in eight directions, so she can fork pieces that are far apart. Queen forks often hit a loose piece and the king at the same time.")
    ex(b, e[2], "Which piece can attack two targets at once?")
    b.p("A pawn fork is very strong because the pawn is worth so little. If a pawn attacks two pieces, you win one of them for almost nothing.")
    ex(b, e[3], "Check every forcing move.")
    b.section("Setting up a fork")
    b.p("Sometimes the fork is not there yet. A check, a capture or a sacrifice can drive a piece onto a forking square first. When you see two targets that are nearly forkable, look for a forcing move that puts them in the right place.")
    ex(b, e[4], "Think about which forcing move comes first.")
    b.watch("Forks work for your opponent too. When your king and queen are a knight's jump apart, check every square an enemy knight could reach.")
    b.tourn("In time trouble, forks are the tactic players miss most. When the clock is low, check knight jumps first.")
    yourturn(b, 2, yt)
    b.keypoints(["A fork attacks two or more pieces at once.", "Forks with check are the strongest.", "Knights are the best forking pieces.",
                 "Look for forcing moves that set up a fork.", "Check for enemy knight forks against your king and queen."])
    plan(b, 2)

def week3(b):
    e, yt, _ = split(3)
    b.chapter("Week 3", "Pins and Skewers: Tactics on a Line",
              "Bishops, rooks and queens attack along lines. When two enemy pieces stand on the same line, something good is usually possible.",
              ["tell the difference between a pin and a skewer", "use pins to win material", "attack pinned pieces", "use skewers against the king and queen"])
    b.section("The pin")
    b.p(r"A pin attacks a piece that cannot move without exposing a more valuable piece behind it. If the piece behind is the king, the pinned piece is not allowed to move at all: this is an \textbf{absolute pin}. If the piece behind is the queen or a rook, moving is legal but loses material: this is a \textbf{relative pin}.")
    ex(b, e[0], "Find two enemy pieces on the same line.")
    b.section("Attack the pinned piece")
    b.p("A pinned piece is a weak piece. It cannot run away, so attack it again, often with a pawn. Your opponent may lose it because it is stuck.")
    ex(b, e[2], "Use the line between two enemy pieces.")
    b.coach("When you pin a piece, ask: can I attack it one more time? When your piece is pinned, ask: how do I break the pin before it costs me?")
    b.section("The skewer")
    b.p("A skewer is a pin in reverse. You attack a valuable piece, it moves away, and you capture the piece behind it. Skewers often start with a check on the king, with the queen or a rook standing behind.")
    ex(b, e[1], "The more valuable piece is in front. Attack it.")
    ex(b, e[3], "Look along the lines from your rooks and queen.")
    b.section("Lines open up")
    b.p("Pins and skewers often appear after a capture opens a file or diagonal. When pieces come off the board, look along every new line.")
    ex(b, e[4], "Which line has two enemy pieces on it?")
    b.watch("Do not put your king and queen on the same line as an enemy bishop or rook, even if pieces are between them. When those pieces move, the pin appears.")
    b.tourn("After this week you will take Test 1 in Book 4. It covers weeks 1 to 3. Do it in one sitting with no help, then mark it.")
    yourturn(b, 3, yt)
    b.keypoints(["A pin holds a piece in front of a more valuable one.", "Attack a pinned piece again: it cannot run.",
                 "A skewer attacks the valuable piece first and wins the one behind.", "Pins and skewers live on open lines.",
                 "Keep your king and queen off the same line as enemy long-range pieces."])
    plan(b, 3)

def week4(b):
    e, yt, _ = split(4)
    b.chapter("Week 4", "Discovered Attacks and Double Check",
              "Move one piece and reveal an attack from another. Two attacks for the price of one move.",
              ["understand how a discovered attack works", "use discovered checks to win material", "find double checks", "spot discovered attacks against you"])
    b.section("How it works")
    b.p("A discovered attack happens when one piece moves out of the way and uncovers an attack by a piece behind it. The moving piece can make its own threat at the same time, so the opponent faces two problems at once.")
    ex(b, e[0], "Which piece is blocking one of your lines?")
    b.section("Discovered check")
    b.p("When the uncovered attack is a check, your opponent must deal with it, and the piece that moved can do almost anything: capture a queen, attack a rook or move to safety. Discovered checks are among the most powerful moves in chess.")
    ex(b, e[2], "Move the front piece. What does it uncover?")
    ex(b, e[1], "Two attacks at once: one from the moving piece, one from behind.")
    b.section("Double check")
    b.p(r"A \textbf{double check} is a discovered check where the moving piece also gives check. Two pieces check the king at once. The only legal reply is to move the king, because you cannot block or capture two checking pieces with one move.")
    ex(b, e[3], "Two pieces can check at once.")
    b.coach("When you see a double check, look at the king's escape squares. If it has none, it is mate, even if both checking pieces can be captured.")
    b.section("Battery set-ups")
    b.p("Look for your own pieces lined up behind each other with an enemy target at the end of the line. Moving the front piece with a threat is often winning.")
    ex(b, e[4], "Line up the pieces and look at what moving the front one does.")
    b.watch("Your opponent can set up discoveries too. If an enemy bishop, rook or queen points at your king or queen through one of their own pieces, be careful.")
    yourturn(b, 4, yt)
    b.keypoints(["A discovered attack uncovers a line by moving a piece out of the way.", "The moving piece can make its own threat at the same time.",
                 "A discovered check lets the moving piece do almost anything.", "In a double check, only a king move helps.",
                 "Watch for enemy pieces lined up against your king or queen."])
    plan(b, 4)

def week5(b):
    e, yt, _ = split(5)
    b.chapter("Week 5", "Remove the Defender",
              "Many pieces are safe only because one other piece guards them. Take away the guard and the piece falls.",
              ["find which enemy piece is doing an important job", "capture or chase away a defender", "deflect a piece away from its duty", "attract a piece onto a bad square"])
    b.section("Every defender has a job")
    b.p("When you see an enemy piece that looks safe, ask why it is safe. Usually one piece is defending it. If you can capture that defender, chase it away or distract it, the target becomes loose.")
    ex(b, e[0], "Which piece is holding the position together?")
    b.section("Capture the defender")
    b.p("The simplest way is to take the defender, even if you give up material to do it. After the defender is gone, you win the piece it was guarding, or you give mate.")
    ex(b, e[3], "Take away the guard first.")
    b.section("Deflection")
    b.p(r"\textbf{Deflection} means forcing a defender to move away from the square or piece it guards, usually with a check or a capture it must answer.")
    ex(b, e[1], "Force a defender away from its job.")
    b.coach(r"A piece with two jobs is \emph{overloaded}. If a rook guards both the back rank and a knight, attack one of them and the other falls.")
    b.section("Attraction")
    b.p(r"\textbf{Attraction} is the opposite: you force a piece, often the king, onto a square where it can be forked, mated or skewered. It usually starts with a sacrifice.")
    ex(b, e[2], "Sometimes you lure a piece onto the wrong square.")
    ex(b, e[4], "Combine the ideas: remove, deflect or attract.")
    b.watch("Before you move one of your own defenders, check what it was guarding. Most lost pieces at junior level were lost because a defender moved.")
    yourturn(b, 5, yt)
    b.keypoints(["Ask why an enemy piece is safe. Find its defender.", "Capture the defender, even with a sacrifice, if the target falls.",
                 "Deflection forces a defender away; attraction lures a piece onto a bad square.", "A piece with two jobs is overloaded.",
                 "Check what your own pieces are guarding before you move them."])
    plan(b, 5)

def week6(b):
    e, yt, _ = split(6)
    b.chapter("Week 6", "Checkmate Patterns Every Junior Needs",
              "Strong players do not calculate every mate from scratch. They recognise the pattern. This week you learn the patterns that come up again and again.",
              ["recognise the back-rank mate and how to defend it", "know the smothered mate", "find mates in two", "make luft for your own king"])
    b.section("The back-rank mate")
    b.p("A king on its back rank behind its own pawns has no escape squares. A rook or queen that reaches that rank gives mate. This is the most common mate in junior chess.")
    ex(b, e[0], "The king has no escape squares. Look at the back rank.")
    b.coach(r"Defend against it early: when you have time, push one pawn in front of your castled king, such as h3 (or ...h6). This gives your king a square to escape to. Coaches call it \emph{making luft}, from the German word for air.")
    b.section("The smothered mate")
    b.p("When the king is completely surrounded by its own pieces, a knight check can be mate because nothing can block a knight. The classic version starts with a queen sacrifice that forces a rook to fill the last free square.")
    ex(b, e[1], "The king is surrounded by its own pieces.")
    b.section("Mate in two")
    b.p("A mate in two starts with a forcing move: a check, a capture or a quiet move that leaves no defence. Check every forcing move, then look at each reply.")
    ex(b, e[2], "Start with the most forcing move.")
    b.section("Count the escape squares")
    b.p("When you attack the king, count its escape squares. Every square you cover, and every square its own pieces block, brings mate closer. When the count reaches zero, any check is mate.")
    ex(b, e[3], "How many squares does the king have?")
    ex(b, e[4], "Use the patterns from this chapter.")
    b.tourn("Test 2 comes at the end of this week. It covers weeks 4 to 6. If you score below 13 out of 20, repeat the workbook days you found hardest before moving on.")
    yourturn(b, 6, yt)
    b.keypoints(["Back-rank mates are the most common mate in junior chess.", "Make luft for your king when you have a quiet moment.",
                 "A knight check against a surrounded king can be smothered mate.", "For a mate in two, start with forcing moves.",
                 "Count the king's escape squares. Zero means any check is mate."])
    plan(b, 6)

def week7(b):
    e, yt, _ = split(7)
    b.chapter("Week 7", "Openings for Tournament Players",
              "You do not need to memorise long lines. You need a simple plan, a few safe set-ups, and an eye for the traps.",
              ["play the opening by principles, not memory", "build a simple repertoire with White and Black", "avoid the most common opening traps", "punish opponents who break the rules"])
    b.section("The five opening rules")
    b.items([r"\textbf{Control the centre} with pawns and pieces (e4, d4, e5, d5).",
             r"\textbf{Develop knights and bishops} before moving the same piece twice.",
             r"\textbf{Castle early}, usually within the first ten moves.",
             r"\textbf{Do not bring the queen out early}. It gets chased and you lose time.",
             r"\textbf{Connect your rooks} and then start making a plan."], enum=True)
    b.p("Players who follow these rules reach a good middlegame almost every time. Players who break them often lose quickly, as the examples below show.")
    b.section("A repertoire with White: the Italian Game")
    b.p(r"Play \textbf{1.e4 e5 2.Nf3 Nc6 3.Bc4}. Your bishop aims at f7, the weakest square near Black's king. A simple, solid set-up follows: c3, d3, castle, Re1, and later push d4 when you are ready.")
    f = pos("1.e4 e5 2.Nf3 Nc6 3.Bc4 Bc5 4.c3 Nf6 5.d3 d6 6.O-O O-O")
    b.example(f, r"After \textbf{1.e4 e5 2.Nf3 Nc6 3.Bc4 Bc5 4.c3 Nf6 5.d3 d6 6.0-0 0-0}. Both sides have followed the rules. White plans \textbf{Re1}, \textbf{Nbd2--f1--g3} and \textbf{h3}, then breaks with \textbf{d4} at the right moment. This calm plan works at every level.", caption="White to move")
    b.p(r"If Black plays \textbf{3...Nf6}, keep it simple with \textbf{4.d3}. The sharper \textbf{4.Ng5} leads to tricky positions that suit players who have studied them.")
    b.section("A repertoire with Black")
    b.p(r"Against \textbf{1.e4}, answer \textbf{1...e5} and develop: \textbf{2...Nc6}, then \textbf{...Bc5} or \textbf{...Nf6}, castle and fight for the centre. Against \textbf{1.d4}, play \textbf{1...d5} with \textbf{...Nf6}, \textbf{...e6}, \textbf{...Be7} and castle. This solid set-up is called the Queen's Gambit Declined when White plays \textbf{2.c4}.")
    f2 = pos("1.d4 d5 2.c4 e6 3.Nc3 Nf6 4.Bg5 Be7 5.e3 O-O 6.Nf3")
    b.example(f2, r"\textbf{1.d4 d5 2.c4 e6 3.Nc3 Nf6 4.Bg5 Be7 5.e3 0-0 6.Nf3}. Black's king is safe and the centre is solid. Black's usual plans are \textbf{...Nbd7} with \textbf{...c5} or \textbf{...c6} and later \textbf{...dxc4} followed by \textbf{...e5} or \textbf{...c5}, to free the light-squared bishop.", caption="Black to move")
    b.section("Traps you must know")
    b.p(r"\textbf{The early queen attack.} After \textbf{1.e4 e5 2.Qh5 Nc6 3.Bc4}, White threatens \textbf{4.Qxf7\#}. The safe answer is \textbf{3...g6}, and after \textbf{4.Qf3 Nf6} Black develops with tempo and stands well.")
    f3 = pos("1.e4 e5 2.Qh5 Nc6 3.Bc4")
    b.example(f3, r"White threatens \textbf{Qxf7\#}. Defend with \textbf{3...g6!}, chasing the queen next move. Do \emph{not} play \textbf{3...Nf6??}, which loses to \textbf{4.Qxf7\#}.", caption="Black to move", arrows=[("h5", "f7", "r"), ("c4", "f7", "r")])
    b.p(r"\textbf{The Fried Liver.} After \textbf{1.e4 e5 2.Nf3 Nc6 3.Bc4 Nf6 4.Ng5 d5 5.exd5}, the natural \textbf{5...Nxd5?} allows \textbf{6.Nxf7!} Kxf7 7.Qf3+ and Black's king is in danger. The main move is \textbf{5...Na5!}, attacking the bishop.")
    f4 = pos("1.e4 e5 2.Nf3 Nc6 3.Bc4 Nf6 4.Ng5 d5 5.exd5")
    b.example(f4, r"Black to move. Play \textbf{5...Na5!} and Black gets fast development for the pawn. Avoid \textbf{5...Nxd5?}, which lets White sacrifice on f7.", caption="Black to move")
    b.section("Punish rule-breakers")
    b.p("When your opponent breaks the opening rules, look for tactics. Most of the puzzles this week come from the first fifteen moves of real games. Here are two of them.")
    ex(b, e[0], "Someone broke an opening rule. Punish it.")
    ex(b, e[1], "Look for loose pieces and an exposed king.")
    b.coach("Do not spend your study time memorising twenty moves of theory. Learn the plans behind your openings, and when you lose a game in the opening, look up that one position afterwards. That is how a repertoire grows.")
    yourturn(b, 7, yt)
    b.keypoints(["Centre, develop, castle, keep the queen home, connect the rooks.", "With White, the Italian Game gives a simple plan: c3, d3, castle, Re1, then d4.",
                 "With Black, 1...e5 against 1.e4 and 1...d5 with ...e6 against 1.d4.", "Know the early queen trap and the Fried Liver.",
                 "When your opponent breaks the rules, look for tactics."])
    plan(b, 7, (1, "Finish the chapter and set up the two repertoire positions on a board. Play them out against a family member or friend. Then Workbook Day 1."))

def week8(b):
    e, yt, _ = split(8)
    b.chapter("Week 8", "Attacking the King",
              "When the enemy king is short of defenders, your pieces can break through. Attacks are won by bringing more pieces than your opponent can defend with.",
              ["know when an attack is justified", "bring more attackers than defenders", "use sacrifices to open the king", "finish the attack with a mating pattern"])
    b.section("When to attack")
    b.p("Attack the king when you have more pieces near it than your opponent has defending it. Good signs are: the enemy king has few pawns in front of it, its defenders have been traded or chased away, or your opponent's pieces are far away on the other side of the board.")
    b.p("Do not attack just because you want to. An attack with too few pieces runs out of steam and leaves your own position weak.")
    b.section("Count attackers and defenders")
    b.p("Before you start, count. How many of your pieces can join the attack in the next two or three moves? How many enemy pieces can defend? If you have more, attack. If not, bring more pieces first.")
    ex(b, e[0], "Count the attackers near the king.")
    b.section("Sacrifices that open the king")
    b.p("A sacrifice gives up material to open lines towards the king or to remove a defender. Calculate to the end: a sacrifice must lead to mate or win back more than it gives.")
    ex(b, e[1], "A sacrifice can open the door.")
    ex(b, e[3], "Give something to get something more.")
    b.coach(r"Before a sacrifice, ask three questions. \emph{What checks do I have after it? What is my opponent's best defence? Am I sure I win back more than I gave?} If you cannot answer the third question, do not sacrifice.")
    b.section("Finishing the attack")
    b.p("Most attacks end with one of the mating patterns from Week 6. As you attack, keep looking for back-rank mates, queen-and-bishop mates and mates with a knight close to the king.")
    ex(b, e[2], "Bring one more piece into the attack.")
    ex(b, e[4], "Keep the attack going with forcing moves.")
    b.watch("When you are attacking, the clock matters. Do not spend all your time on one move. If you are not sure, keep improving your pieces: the attack will still be there next move.")
    yourturn(b, 8, yt)
    b.keypoints(["Attack when you have more pieces near the king than your opponent has defending it.", "Count attackers and defenders before you start.",
                 "A sacrifice must lead to mate or win back more than it gives.", "Finish attacks with known mating patterns.",
                 "If an attack is not ready, bring one more piece first."])
    plan(b, 8)

def week9(b):
    e, yt, _ = split(9)
    b.chapter("Week 9", "Converting an Advantage",
              "Winning material is only half the job. This week you learn how to turn an extra pawn or piece into a won game without giving chances back.",
              ["know the plan when you are ahead in material", "trade pieces, not pawns, when ahead", "create and push a passed pawn", "put your rook behind the passed pawn"])
    b.section("The plan when you are ahead")
    b.items([r"\textbf{Make your position safe first.} Check for back-rank threats and loose pieces. Your opponent will now look for tricks.",
             r"\textbf{Trade pieces.} Every trade makes your extra material count for more. A knight up with all the pieces on is good; a knight up with only kings and pawns left is easily winning.",
             r"\textbf{Do not trade pawns if you can help it.} Pawns become queens. With no pawns left, even an extra piece may not be enough to win.",
             r"\textbf{Create a passed pawn} and push it, supported by your king and pieces."], enum=True)
    b.coach("When you are winning, play simple moves. You do not need the most beautiful move, only a safe one that keeps your advantage.")
    b.section("Passed pawns")
    b.p(r"A \textbf{passed pawn} has no enemy pawns in front of it or on the files next to it. Nothing but pieces can stop it. In the endgame, a passed pawn ties down your opponent's pieces and often decides the game.")
    f = "8/8/4k3/6p1/P3K3/6P1/8/8 w - - 0 1"
    b.example(f, r"An \textbf{outside passed pawn}. White's a-pawn is passed and far from the kings. When it runs, Black's king must go and stop it, and White's king walks over to win the g-pawn: for example \textbf{1.a5} Kd6 2.Kf5 Kc6 3.Kxg5 Kb5 4.Kf6 Kxa5 5.g4 and White queens first. A passed pawn far from the kings pulls the enemy king away.", caption="White to move")
    b.section("Rooks belong behind passed pawns")
    b.p("Put your rook behind a passed pawn, whether it is yours or your opponent's. Behind your own pawn, the rook supports it all the way to the queening square. Behind the enemy pawn, the rook attacks it more and more as it moves forward.")
    f2 = "8/8/4k3/P7/8/5K2/7r/R7 w - - 0 1"
    b.example(f2, r"White's rook is behind the a-pawn. Every time the pawn moves forward, the rook supports it from further back and Black's rook gets less room. This is the ideal set-up.", caption="White to move", arrows=[("a1", "a5"), ("a5", "a8")])
    b.section("Promotion tactics")
    b.p("Near the end of the game, look for tactics that help a pawn queen: deflecting the piece that guards the queening square, blocking a check, or giving up a piece so the pawn can run.")
    ex(b, e[0], "A pawn close to promotion can be decisive.")
    ex(b, e[1], "What stands between the pawn and a new queen?")
    ex(b, e[2], "Look for a way to clear the path.")
    b.tourn("Test 3 is at the end of this week and covers weeks 7 to 9. After it, look at your tracker in Book 5: which weeks gave you the most trouble?")
    yourturn(b, 9, yt)
    b.keypoints(["When ahead, make your position safe first.", "Trade pieces, not pawns.", "Create a passed pawn and push it with support.",
                 "Rooks belong behind passed pawns.", "Near promotion, look for deflections and clearing moves."])
    plan(b, 9)

def week10(b):
    e, yt, _ = split(10)
    b.chapter("Week 10", "King and Pawn Endgames",
              "When the pieces come off, the king becomes a fighting piece. A few simple rules decide most king and pawn endings.",
              ["use the rule of the square", "understand the opposition", "know when the king in front of the pawn wins", "use your king actively in every endgame"])
    b.section("The king is a strong piece")
    b.p("In the middlegame the king hides. In the endgame it must come out and fight. With few pieces left, it is safe from mating attacks, and it is worth about as much as a minor piece. Bring it towards the centre and towards the pawns.")
    b.section("The rule of the square")
    b.p("Can a king catch a passed pawn? Draw a square from the pawn to its queening square, as wide as it is long. If the king can step into the square on its move, it catches the pawn. If not, the pawn queens.")
    fw = "8/8/8/P3k3/8/8/8/7K w - - 0 1"; fb = "8/8/8/P3k3/8/8/8/7K b - - 0 1"
    b.two((fw, r"White to move: \textbf{1.a6!} and the pawn is outside the square. White queens.", dict(green=["a5", "a6", "a7", "a8", "b5", "b6", "b7", "b8", "c5", "c6", "c7", "c8", "d5", "d6", "d7", "d8"])),
          (fb, r"Black to move: \textbf{1...Kd6!} steps into the square and catches the pawn: 2.a6 Kc7 3.a7 Kb7.", dict(green=["a5", "a6", "a7", "a8", "b5", "b6", "b7", "b8", "c5", "c6", "c7", "c8", "d5", "d6", "d7", "d8"])))
    b.section("The opposition")
    b.p(r"Two kings facing each other with one square between them are in \textbf{opposition}. The side that does \emph{not} have to move has the opposition, and that is usually an advantage, because the other king must step aside.")
    f1 = "4k3/8/4K3/4P3/8/8/8/8 w - - 0 1"
    b.example(f1, r"White's king is in front of the pawn on the sixth rank. This wins whoever moves. For example: \textbf{1.Kd6} Kd8 2.e6 Ke8 3.e7 Kf7 4.Kd7 and the pawn queens. Learn this rule: \emph{king on the sixth rank in front of its pawn wins} (except with a rook pawn).", caption="White to move")
    f3 = "4k3/8/4K3/8/4P3/8/8/8 b - - 0 1"
    b.two((f3, r"Black to move. White has the opposition, and the king is two squares ahead of its pawn. White wins: \textbf{1...Kf8 2.Kd7} and the pawn walks up.", {}),
          ("8/4k3/8/4K3/4P3/8/8/8 w - - 0 1", r"White to move. Black has the opposition. With best play, Black holds the draw by always keeping the opposition.", {}))
    b.section("Rook pawns are different")
    b.p("With a pawn on the a- or h-file, the defending king only needs to reach the corner in front of the pawn. Even with an extra pawn, it is usually a draw if the defending king gets there.")
    b.section("Endgame tactics")
    b.p("Endgames have tactics too: pawn breakthroughs, decoys and races. In races, count moves carefully: who queens first, and does the new queen give check?")
    ex(b, e[0], "Count carefully: every tempo matters.")
    ex(b, e[1], "Look for the most forcing move.")
    ex(b, e[2], "Calculate to the end of the line.")
    b.coach("In every endgame, ask: where does my king belong? Usually the answer is closer to the pawns and closer to the centre.")
    yourturn(b, 10, yt)
    b.keypoints(["In the endgame, the king is a fighting piece.", "The rule of the square tells you if a king catches a pawn.",
                 "The side not to move in an opposition usually wins the battle.", "King on the sixth in front of its pawn wins (except rook pawns).",
                 "With a rook pawn, the defender's king in the corner usually draws."])
    plan(b, 10)

def week11(b):
    e, yt, _ = split(11)
    b.chapter("Week 11", "Rook Endgames and Basic Mates",
              "Rook endings are the most common endings in chess. Two positions, the Lucena and the Philidor, are worth knowing by heart.",
              ["mate with king and queen, and king and rook", "win the Lucena position by building a bridge", "draw the Philidor position", "keep your rook active"])
    b.section("Basic mates")
    b.p("Every tournament player must be able to mate with king and queen, and with king and rook, against a lone king, within the 50-move rule. The method is the same: use your queen or rook to cut the king off, push it to the edge, and bring your own king up to help.")
    b.two(("3k4/R7/3K4/8/8/8/8/8 w - - 0 1", r"White to move: \textbf{1.Ra8\#}. The white king covers the escape squares and the rook checks along the edge.", dict(arrows=[("a7", "a8")])),
          ("6k1/8/6K1/8/8/8/8/1Q6 w - - 0 1", r"White to move: \textbf{1.Qb8\#}. A queen and king working together. Careful with queen mates: never take the last free square without giving check, or it is stalemate.", dict(arrows=[("b1", "b8")])))
    b.watch("Stalemate is the danger in basic mates. Before every queen move, count the enemy king's legal moves. If it has none and is not in check, the game is drawn.")
    b.section("The Lucena position: build a bridge")
    f = "1K6/1P1k4/8/8/8/8/r7/2R5 w - - 0 1"
    b.example(f, r"White's king is on b8 in front of the pawn and Black's king is cut off on the d-file. White wins by \textbf{building a bridge}: \textbf{1.Rd1+} Ke7 2.\textbf{Rd4!} and the rook will block the side checks. For example 2...Rb2 3.Kc7 Rc2+ 4.Kb6 Rb2+ 5.Kc6 Rc2+ 6.Kb5 Rb2+ 7.Rb4 and the pawn queens.", caption="White to move")
    b.section("The Philidor position: the third-rank defence")
    f2 = "3k4/7R/r7/3PK3/8/8/8/8 b - - 0 1"
    b.example(f2, r"Black is a pawn down but draws by keeping the rook on the sixth rank (\textbf{...Ra6}) so White's king cannot advance. If White pushes \textbf{d6}, the rook drops back to \textbf{...Ra1} and checks from behind, because White's king now has no shelter. The defender's king stays in front of the pawn.", caption="Black to move")
    b.coach("In rook endgames, an active rook is worth about a pawn. Attack pawns, check the king from far away, and avoid passive defence when you can.")
    b.section("Rook endgame tactics")
    ex(b, e[0], "Rooks attack from long distance.")
    ex(b, e[1], "Even in the endgame, look for mate.")
    ex(b, e[2], "Make your rook as active as possible.")
    yourturn(b, 11, yt)
    b.keypoints(["Push the lone king to the edge, then mate with your king's help.", "Avoid stalemate: count the king's moves before every queen move.",
                 "Lucena: build a bridge with your rook on the fourth rank.", "Philidor: defend on the third rank, then check from behind.",
                 "Keep your rook active. Passive rooks lose."])
    plan(b, 11)

def week12(b):
    e, yt, _ = split(12)
    b.chapter("Week 12", "Defence, the Clock and Putting It All Together",
              "Tournaments are won by players who fight in bad positions, manage their time and keep their nerve. This week brings all twelve weeks together.",
              ["defend difficult positions instead of giving up", "use in-between moves", "manage the clock through a whole game", "prepare for your next tournament"])
    b.section("Defend like a fighter")
    b.p("Everyone gets bad positions. The players who improve fastest keep fighting and make the win as hard as possible. Look for checks, counterattacks and ways to trade into a drawn endgame. Many junior games are saved because the winning side relaxed.")
    ex(b, e[1], "First find the threat, then the defence.")
    b.section("In-between moves")
    b.p(r"An \textbf{in-between move} (also called a zwischenzug) is a forcing move played before the expected recapture. Instead of taking back at once, you first give a check or make a bigger threat, and then recapture.")
    ex(b, e[0], "Before you recapture, is there something stronger?")
    b.coach("Whenever a capture seems automatic, pause and ask: do I have a check or a bigger threat first?")
    b.section("Managing the clock")
    b.items([r"\textbf{Opening:} play the moves you know at a steady pace. Save your time for the middlegame.",
             r"\textbf{Middlegame:} spend the most time at the critical moments: before a capture sequence, an attack or a pawn break.",
             r"\textbf{Every move:} keep the blunder check, even when you are short of time.",
             r"\textbf{Time trouble:} play safe, simple moves. Keep your pieces defended and your king safe."])
    b.tourn("Use your opponent's thinking time to look at the whole board, not to stare at the clock. Ask what your opponent wants, and plan your next two moves.")
    b.section("Put it all together")
    b.p("The last workbook days mix every theme from the course, the way a real game does. You will not be told which tactic to look for. Use the full routine: checks, captures, threats, then the blunder check.")
    ex(b, e[2], "No hints: use your routine.")
    ex(b, e[3], "A mixed position, as in a real game.")
    ex(b, e[4], "Check your opponent's threats first, then find the best move.")
    b.section("What next?")
    b.p("You have finished the course. Take Test 4, fill in your tracker and look at your scores. Then:")
    b.items(["Play in a tournament as soon as you can, and use Book 3 to prepare.",
             "Review every tournament game with the Game Review sheet.",
             "Repeat the workbook weeks where you scored lowest. Solving the same positions again is good training.",
             "Keep playing slow games. Fast games are fun, but slow games are where you learn."])
    yourturn(b, 12, yt)
    b.keypoints(["Never give up a bad position without a fight.", "Before an automatic recapture, look for an in-between move.",
                 "Spend your time at the critical moments.", "In time trouble, play safe and simple moves.",
                 "Use the full routine in every game: checks, captures, threats, blunder check."])
    plan(b, 12)

INTRO = r"""\thispagestyle{plain}
{\fontsize{26}{30}\selectfont\color{ink}Welcome}\par\vspace{8pt}{\color{brass}\rule{1.4cm}{1.5pt}}\par\vspace{10pt}
This course is for young players who are ready for tournament chess, or who already play and want better results. It is built on what we teach in our own classes: the skills that win games between players rated about 800 to 1500.

\textbf{How the bundle works}
\begin{itemize}
\item \textbf{Book 1: Course Book} (this book). Twelve weekly chapters. Read one chapter each week.
\item \textbf{Book 2: Puzzle Workbook.} 360 positions, six a day for five days each week, matched to the chapter.
\item \textbf{Book 3: Tournament Handbook.} Rules, clocks, routines, nerves and game review, plus score sheets.
\item \textbf{Book 4: Test Papers.} Four tests, after weeks 3, 6, 9 and 12, with answers and score guides.
\item \textbf{Book 5: Parent Guide and Tracker.} How parents can help, a progress tracker and a certificate.
\end{itemize}

\textbf{How to use this book}
\begin{itemize}
\item Use a real chess board. Set up each diagram and play through the moves. You learn more with your hands on the pieces.
\item Each chapter ends with \emph{Your turn} (six positions), \emph{Key points} and \emph{Your week}, a day-by-day plan.
\item Answers to \emph{Your turn} are at the back of this book.
\item About 30 to 60 minutes a day, five or six days a week, is enough. Regular practice beats long sessions.
\end{itemize}

\textbf{A note on notation.} Moves are written in standard algebraic notation: \textbf{Nf3} means a knight moves to f3, \textbf{x} means a capture, \textbf{+} means check and \textbf{\#} means mate. \textbf{1.e4} is White's first move; \textbf{1...e5} is Black's reply. An exclamation mark (\textbf{!}) marks a strong move and a question mark (\textbf{?}) a mistake. Book 3 explains notation in full.

\begin{coach}[From the ChessDepth coaches]
Every position in this course has been checked move by move, and the puzzles come from real games played by real players. Work through it steadily, play slow games, and be patient with yourself. Improvement in chess comes in jumps: weeks of work, and then suddenly you see things you never saw before.
\end{coach}
\newpage
"""

def appendix(b):
    b.add(r"\clearpage\markboth{Answers}{Answers}\phantomsection\addcontentsline{toc}{section}{Answers to Your Turn}")
    b.add(r"{\fontsize{26}{30}\selectfont\color{ink}Answers to Your Turn}\par\vspace{6pt}{\color{brass}\rule{1.4cm}{1.5pt}}\par\vspace{8pt}")
    b.add(r"\begin{multicols}{2}\small")
    for w, yt in YT:
        b.add(r"\textbf{\sffamily\color{brass}Week %d}\par\vspace{-2pt}\begin{enumerate}[leftmargin=1.4em,itemsep=1pt]" % w + "".join(r"\item " + answer(x) for x in yt) + r"\end{enumerate}\vspace{4pt}")
    b.add(r"\end{multicols}")

def build(paper="a4"):
    YT.clear()
    b = Book(1, "Course Book", "Twelve weeks of lessons, examples and plans", "Course Book", paper)
    b.front(toc=True, intro=INTRO)
    for f in (week1, week2, week3, week4, week5, week6, week7, week8, week9, week10, week11, week12):
        f(b)
    appendix(b)
    return b.build("JTC-1-Course-Book")

if __name__ == "__main__":
    print(build(sys.argv[1] if len(sys.argv) > 1 else "a4"))
