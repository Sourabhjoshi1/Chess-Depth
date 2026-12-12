from gen import *
from a1spec import struct_session, concept, checkpoint, TAC
C = "Intermediate 1"
S = []
def tac(n, title, short, learn, kw, idea, points, ex, summary, qs, days, nxt, extra_secs=(), intro=None):
    secs = [("The Idea", ("p", idea), ("items", points, True))] + [(h, ("pz",) + e) for h, e in ex] + list(extra_secs)
    d = concept(n, title, short, learn, kw, secs, summary, qs, days, nxt)
    if intro: d["intro"] = intro
    return d

S.append(tac(1, "Level Check and the CCA Scanner", "The CCA Scanner",
  [r"what Intermediate 1 is about, and a short \textbf{level check} on Beginner II;", r"the \textbf{CCA scanner}: Checks, Captures, Attacks;", r"why you scan for \textbf{both sides} before every move;", r"how the scan finds tactics and stops blunders."],
  [("CCA", "Checks, Captures, Attacks: the three kinds of forcing moves."), ("Scan", "A quick look at all forcing moves before you decide."), ("Forcing move", "A move the opponent must answer."), ("Blunder", "A bad mistake that loses material or the game.")],
  r"Every strong player uses a simple habit before each move: look at all \textbf{checks}, \textbf{captures} and \textbf{attacks} (threats), first for yourself, then for your opponent. We call this the \textbf{CCA scanner}. It finds your tactics and shows you your opponent's threats.",
  [r"\textbf{Checks}: list every check you can give, even ones that look silly.", r"\textbf{Captures}: list every capture, and count what you win or lose.", r"\textbf{Attacks}: moves that threaten mate or a piece.", r"Then do the same for your opponent: what would they play if it were their move?"],
  [("A Check Comes First", ("mateIn2", r"Scan the checks first. Find the mate.", {})), ("A Capture That Wins", ("hangingPiece", r"Scan the captures. Which piece can you win?", {}))],
  [r"Before every move, scan Checks, Captures and Attacks.", r"Scan for both sides.", r"The scan finds your tactics and your opponent's threats.", r"It takes ten seconds and saves many games."],
  [("What does CCA stand for?", "Checks, Captures, Attacks"), ("For which sides should you scan?", "Both sides"), ("What does the scan find?", "Your tactics and your opponent's threats"), ("When should you use it?", "Before every move")],
  [("Level Check", "A test on Beginner II. Work alone.", [("mateIn2", 2, "item", "{s} to move. Mate in two."), ("fork", 2, "item"), ("pin", 2, "item")]), ("Checks", TAC, [("mateIn2", 6, "item", "{s} to move. Find the forcing line.", {"need": first_check})]), ("Captures", TAC, [("hangingPiece", 6, "item")]), ("Attacks", TAC, [("fork", 6, "item")]), ("Your Opponent's Threats", "Find the threat first, then the best move.", [("defensiveMove", 6, "thr")])],
  "Candidate Moves and the Blunder Check",
  intro=("Welcome to Intermediate 1.", r"You know the rules, the basic mates and the main tactics from Beginner I and II. In Intermediate 1 you build a \textbf{thinking system}, learn tactics in depth, play a complete opening repertoire, and learn the foundations of the middlegame and endgame.")))

S.append(tac(2, "Candidate Moves and the Blunder Check", "Candidate Moves",
  [r"what \textbf{candidate moves} are;", r"how to choose \textbf{two or three} candidates and compare them;", r"the \textbf{blunder check} before you play;", r"why the first move you see is not always the best."],
  [("Candidate move", "One of the two or three moves you seriously consider."), ("Compare", "Look at what each candidate leads to."), ("Blunder check", "A last look at the opponent's checks, captures and attacks."), ("Hasty move", "A move played without checking.")],
  r"Strong players do not play the first move they see. They find two or three \textbf{candidate moves}, think about each one, and choose the best. Then, before they touch a piece, they do a \textbf{blunder check}: what can my opponent do after this move?",
  [r"Use the CCA scan to find candidates.", r"Add one quiet, useful move as a candidate too.", r"Compare: which candidate wins the most or leaves you safest?", r"Blunder check: after your move, scan your opponent's checks, captures and attacks."],
  [("Two Candidates", ("fork", r"Two moves look good. Which one is best?", {})), ("Check Before You Move", ("defensiveMove", r"Your opponent has a threat. Find the move that deals with it.", {}))],
  [r"Find two or three candidate moves before you choose.", r"Compare what each one leads to.", r"Always blunder-check before you play.", r"The first move you see is not always the best."],
  [("How many candidate moves should you find?", "Two or three"), ("What is a blunder check?", "A last look at the opponent's checks, captures and attacks"), ("Where do candidates come from?", "The CCA scan and one quiet useful move"), ("Should you play the first move you see?", "Not without comparing it with others")],
  [("Compare Two Moves", "Calculate both moves. Evaluations are computer scores (+1.0 is about a pawn).", [("fork", 3, "cmp2"), ("pin", 3, "cmp2")]), ("Best Move", TAC, [("middlegame", 6, "item")]), ("Blunder Check", "Find the threat first.", [("defensiveMove", 6, "thr")]), ("Forks", TAC, [("fork", 6, "item")]), ("Mixed Review", TAC, [("discoveredAttack", 3, "item"), ("skewer", 3, "item")])],
  "Calculating Forcing Lines"))

S.append(tac(3, "Calculating Forcing Lines", "Forcing Lines",
  [r"how to calculate \textbf{checks and captures} two moves deep;", r"how to \textbf{count material} at the end of a line;", r"why forcing lines are \textbf{easier to calculate};", r"how to check your opponent's best reply."],
  [("Forcing line", "A sequence of checks, captures and threats."), ("Two moves deep", "Your move, the reply, your second move and the reply."), ("Count", "Add up material won and lost at the end of a line."), ("Best reply", "The strongest answer your opponent has.")],
  r"Forcing moves limit your opponent's choices. That makes them much easier to calculate than quiet moves. Calculate each forcing line to the end, then \textbf{count the material}: who has won what?",
  [r"Start with the most forcing move: usually a check.", r"After each move, find the opponent's best reply, not the one you hope for.", r"Stop when there are no more checks or captures, then count.", r"If the count is good for you, play the first move."],
  [("A Two-Move Combination", ("fork", r"Calculate the forcing line and count the material.", {"need": minlen(3)})), ("Mate with Forcing Moves", ("mateIn2", r"Every move is forcing. Find the mate.", {}))],
  [r"Forcing moves are easier to calculate.", r"Calculate to the end of the line.", r"Count the material at the end.", r"Always look for the opponent's best reply."],
  [("Why are forcing lines easier to calculate?", "They limit the opponent's choices"), ("When do you stop calculating?", "When there are no more checks or captures"), ("What do you do at the end of the line?", "Count the material"), ("Which reply should you consider?", "The opponent's best reply")],
  [("Two-Move Tactics", TAC, [("fork", 6, "count", None, {"need": minlen(3)})]), ("Mate in Two", TAC, [("mateIn2", 6, "item", "{s} to move. Mate in two.")]), ("Count the Material", TAC, [("pin", 3, "count"), ("discoveredAttack", 3, "count")]), ("Longer Lines", TAC, [(None, 6, "item", "{s} to move. Calculate the whole line.", {"need": minlen(5)})]), ("Mixed Review", TAC, [("mateIn3", 3, "item", "{s} to move. Mate in three."), ("skewer", 3, "item")])],
  "Visualisation"))

S.append(tac(4, "Visualisation", "Visualisation",
  [r"how to \textbf{see the board in your head};", r"how to follow where pieces go after \textbf{three moves};", r"\textbf{blindfold drills} that train visualisation;", r"why visualisation makes your calculation stronger."],
  [("Visualisation", "Seeing positions in your head without moving pieces."), ("Blindfold", "Playing or solving without looking at the board."), ("Square colour", "Knowing at once whether a square is light or dark."), ("Knight route", "The shortest path for a knight between two squares.")],
  r"To calculate, you must see the position after several moves without moving the pieces. This skill is called \textbf{visualisation}, and it can be trained like a muscle.",
  [r"Say each move to yourself: ``bishop from c4 to f7, check''.", r"After a capture, remove the captured piece from your mental board.", r"Train with the free blindfold workbooks: square colours, knight routes, short puzzles.", r"Solve puzzles from the book without a board, then check on a board."],
  [("See It in Your Head", (None, r"Solve this without moving the pieces. Where does each piece end up?", {"need": minlen(3)})), ("Three Moves Deep", (None, r"Follow the whole line in your head.", {"need": minlen(5)}))],
  [r"Visualisation means seeing the board in your head.", r"Say each move and remove captured pieces.", r"Train with blindfold drills every day.", r"Better visualisation means deeper calculation."],
  [("What is visualisation?", "Seeing positions in your head without moving pieces"), ("What should you do after a capture?", "Remove the piece from your mental board"), ("Name one blindfold drill.", "Square colours or knight routes"), ("Why train visualisation?", "To calculate deeper")],
  [("Two-Move Lines", "Solve without moving the pieces.", [(None, 6, "item", "{s} to move. Calculate the whole line.", {"need": minlen(3)})]), ("Three-Move Lines", "Solve without moving the pieces.", [(None, 6, "item", "{s} to move. Calculate the whole line.", {"need": minlen(5)})]), ("Mates in Your Head", "Solve without moving the pieces.", [("mateIn2", 6, "item", "{s} to move. Mate in two.")]), ("Endgame Lines", "Solve without moving the pieces.", [("endgame", 6, "item", None, {"need": minlen(3)})]), ("Mixed Review", "Solve without moving the pieces.", [("fork", 3, "item"), ("mateIn3", 3, "item", "{s} to move. Mate in three.")])],
  "Removing the Guard and Overloading"))

S.append(tac(5, "Removing the Guard and Overloading", "Removing the Guard",
  [r"\textbf{removing the guard}: capturing or chasing a defender;", r"\textbf{overloading}: a piece with two jobs;", r"how to spot defenders and their jobs;", r"combinations that win material this way."],
  [("Guard", "A piece that defends another piece or a square."), ("Removing the guard", "Capturing or chasing away a defender."), ("Overloaded piece", "A piece with two defensive jobs it cannot do at once."), ("Target", "The piece or square you want to win.")],
  r"If a piece is defended only once, take away its defender and it falls. If one enemy piece defends two things, it is \textbf{overloaded}: attack one, and the other is lost.",
  [r"Find the target, then ask: \emph{who defends it?}", r"Can you capture, chase or block the defender?", r"Does any enemy piece have \textbf{two jobs}? Make it choose.", r"Count again after removing the guard."],
  [("Remove the Defender", ("capturingDefender", r"Capture or chase the defender to win material.", {})), ("An Overloaded Piece", ("deflection", r"One piece has two jobs. Use it.", {}))],
  [r"Find the target and its defenders.", r"Capture, chase or block the defender.", r"An overloaded piece cannot do two jobs at once.", r"Count again after removing the guard."],
  [("What is removing the guard?", "Capturing or chasing away a defender"), ("What is an overloaded piece?", "A piece with two jobs it cannot do at once"), ("What question finds defenders?", "Who defends the target?"), ("What do you do after removing the guard?", "Count again")],
  [("Remove the Guard", TAC, [("capturingDefender", 6, "item")]), ("Overloading", TAC, [("deflection", 6, "item")]), ("Win Material", TAC, [("middlegame", 6, "count", None, {"need": not_mate})]), ("Back-Rank Defenders", TAC, [("backRankMate", 6, "item")]), ("Mixed Review", TAC, [("fork", 3, "item"), ("pin", 3, "item")])],
  "Deflection and Decoy in Depth"))

S.append(tac(6, "Deflection and Decoy in Depth", "Deflection and Decoy",
  [r"\textbf{deflection}: forcing a piece away from its job;", r"\textbf{decoy}: luring a piece onto a bad square;", r"two- and three-move combinations with these ideas;", r"how sacrifices make deflections and decoys work."],
  [("Deflection", "Forcing a piece away from the square or line it defends."), ("Decoy", "Luring a piece (often the king) onto a square where it can be attacked."), ("Sacrifice", "Giving material to gain something bigger."), ("Combination", "A forcing sequence that wins material or mates.")],
  r"A \textbf{deflection} pulls a defender away; a \textbf{decoy} pulls a piece onto a bad square. Both often start with a sacrifice: you give material so the opponent's piece has to move where you want.",
  [r"Deflection: attack the defender with something it must take or answer.", r"Decoy: sacrifice on a square to drag the king or queen there.", r"Then use the new position: a fork, a mate or a free piece.", r"Calculate to the end and count."],
  [("A Deflection", ("deflection", r"Pull a defender away from its job.", {})), ("A Decoy", ("attraction", r"Lure an enemy piece onto a bad square.", {}))],
  [r"Deflection pulls a defender away from its job.", r"A decoy lures a piece onto a bad square.", r"Both often start with a sacrifice.", r"Finish with a fork, mate or a free piece."],
  [("What is a deflection?", "Forcing a defender away from its job"), ("What is a decoy?", "Luring a piece onto a bad square"), ("How do these combinations often start?", "With a sacrifice"), ("What usually follows?", "A fork, mate or a free piece")],
  [("Deflection", TAC, [("deflection", 6, "item")]), ("Decoy", TAC, [("attraction", 6, "item")]), ("Sacrifices", TAC, [("sacrifice", 6, "item")]), ("Mating Combinations", TAC, [("mateIn3", 6, "item", "{s} to move. Mate in three.")]), ("Mixed Review", TAC, [("deflection", 3, "item"), ("attraction", 3, "item")])],
  "Skewers and X-Rays"))

S.append(tac(7, "Skewers and X-Rays", "Skewers and X-Rays",
  [r"\textbf{skewers}: attacking a valuable piece with a less valuable one behind it;", r"\textbf{skewers with check};", r"\textbf{x-ray} attacks and defence through a piece;", r"how to spot pieces on the same line."],
  [("Skewer", "An attack on a valuable piece; when it moves, the piece behind it is taken."), ("X-ray", "A piece attacking or defending through another piece on the same line."), ("Line", "A rank, file or diagonal."), ("Battery", "Two pieces on the same line.")],
  r"A \textbf{skewer} is like a pin in reverse: the more valuable piece is in front. When it moves, the piece behind it is lost. An \textbf{x-ray} works through another piece: a rook behind your queen still 'sees' along the file.",
  [r"Look for two enemy pieces on the same line, the more valuable one in front.", r"Skewers with check are the strongest: the king must move.", r"Use x-rays: a piece behind yours can support a capture on the line.", r"Long-range pieces (bishops, rooks, queens) give skewers."],
  [("A Skewer", ("skewer", r"Two enemy pieces are on the same line. Find the skewer.", {})), ("Through a Piece", ("xRayAttack", r"Use the x-ray along the line.", {}))],
  [r"A skewer attacks a valuable piece with another behind it.", r"Skewers with check are the strongest.", r"X-rays work through another piece.", r"Look for enemy pieces lined up on ranks, files and diagonals."],
  [("What is a skewer?", "An attack on a valuable piece with another piece behind it"), ("Which skewer is strongest?", "A skewer with check"), ("What is an x-ray?", "Attacking or defending through another piece"), ("Which pieces give skewers?", "Bishops, rooks and queens")],
  [("Skewers", TAC, [("skewer", 6, "item")]), ("X-Rays", TAC, [("xRayAttack", 6, "item")]), ("Pins", TAC, [("pin", 6, "item")]), ("Long-Range Pieces", TAC, [(None, 6, "item", "{s} to move. Find the strongest move.", {"need": first_piece(chess.BISHOP, chess.ROOK, chess.QUEEN)})]), ("Mixed Review", TAC, [("skewer", 3, "item"), ("discoveredAttack", 3, "item")])],
  "Combining Two Ideas"))

S.append(tac(8, "Combining Two Ideas", "Combining Two Ideas",
  [r"how two tactical ideas \textbf{work together};", r"common pairs: \textbf{deflection + fork}, \textbf{decoy + mate}, \textbf{pin + attack};", r"how to look for the \textbf{second idea} after the first;", r"longer combinations."],
  [("Combination", "A forcing sequence that wins material or mates."), ("Motif", "A basic tactical idea, such as a fork or pin."), ("Sequence", "Moves played in a fixed order."), ("Follow-up", "The move that cashes in after the first idea.")],
  r"Most real combinations use \textbf{two ideas}. The first idea (a deflection, decoy or sacrifice) changes the position; the second idea (a fork, pin or mate) wins. When the first idea does not work on its own, look for the second one.",
  [r"Deflection followed by a fork or a back-rank mate.", r"Decoy of the king followed by a fork or a mating net.", r"A pin followed by an attack on the pinned piece.", r"A discovered attack followed by a double threat."],
  [("Two Ideas Together", ("sacrifice", r"The combination uses two ideas. Find it.", {"need": minlen(3)})), ("A Longer Combination", (None, r"Find the full combination.", {"need": minlen(5)}))],
  [r"Most combinations use two ideas.", r"The first idea changes the position; the second wins.", r"Learn the common pairs.", r"If the first idea fails alone, look for a second one."],
  [("How many ideas do most combinations use?", "Two"), ("Give one common pair.", "Deflection and fork"), ("What does the first idea do?", "It changes the position"), ("What does the second idea do?", "It wins material or mates")],
  [("Two-Idea Combinations", TAC, [("sacrifice", 6, "item", None, {"need": minlen(3)})]), ("Deflection and Fork", TAC, [("deflection", 3, "item"), ("fork", 3, "item", None, {"need": minlen(3)})]), ("Decoy and Mate", TAC, [("attraction", 6, "item")]), ("Long Combinations", TAC, [(None, 6, "item", "{s} to move. Find the full combination.", {"need": minlen(5)})]), ("Mixed Review", TAC, [("mateIn3", 3, "item", "{s} to move. Mate in three."), ("discoveredAttack", 3, "item")])],
  "White: Italian Game Repertoire"))

S.append(struct_session(9, "White: Italian Game Repertoire", "Italian Game",
  [r"the \textbf{Giuoco Pianissimo} with c3 and d3;", r"White's slow plan with \textbf{Nbd2-f1-g3} and a later \textbf{d4};", r"Black's typical set-ups;", r"tactics in the Italian Game."],
  [("Italian Game", "1.e4 e5 2.Nf3 Nc6 3.Bc4."), ("Giuoco Pianissimo", "A quiet Italian with c3 and d3."), ("Manoeuvre", "A slow route for a piece to a better square."), ("Central break", "A pawn move like d4 that opens the centre.")],
  "e4 e5 Nf3 Nc6 Bc4 Bc5 c3 Nf6 d3 d6 O-O O-O Re1 a6 Bb3 Ba7 Nbd2",
  r"A modern Italian. White has played \textbf{c3 and d3}, castled, and the knight on d2 is heading for \textbf{f1 and g3}. The bishop on b3 aims at f7.\par White plans a later \textbf{d4} to take space in the centre, or play on the kingside with Ng3, h3 and Nh4.",
  [r"\textbf{Nbd2-f1-g3}: bring the queen's knight to the kingside.", r"\textbf{h3}: stop ...Bg4 and ...Ng4.", r"\textbf{d3-d4}: the central break when your pieces are ready.", r"Keep the bishop on b3 or c2 aimed at f7 and the black king."],
  ("Remember.", r"In the Italian, slow and solid development comes first. Do not rush with early attacks."),
  "opening", r"An opening position. Find the strongest move.", None,
  [r"The Giuoco Pianissimo uses c3 and d3.", r"Nbd2-f1-g3 brings the knight to the kingside.", r"d4 is the central break when ready.", r"The light-squared bishop aims at f7."],
  [("Which pawns does White play early?", "c3 and d3"), ("Where does the d2 knight go?", "To f1 and g3"), ("What is White's central break?", "d3-d4"), ("What does h3 stop?", "...Bg4 and ...Ng4")],
  [("Opening Tactics", TAC, [("opening", 6, "item")]), ("Attacks on f7", TAC, [("kingsideAttack", 6, "item", None, {"need": few(26)})]), ("Forks", TAC, [("fork", 6, "item")]), ("Defend", "Find the threat first.", [("opening", 6, "thr")]), ("Mixed Review", TAC, [("pin", 3, "item"), ("discoveredAttack", 3, "item")])],
  "Black against 1.e4: ...e5 in Practice"))

S.append(struct_session(10, "Black against 1.e4: ...e5 in Practice", "...e5 against 1.e4",
  [r"meeting the \textbf{Scotch}, \textbf{Four Knights}, \textbf{Vienna} and \textbf{King's Gambit};", r"simple, principled answers for Black;", r"the fight for the \textbf{centre} in open games;", r"typical tactics for both sides."],
  [("Open game", "An opening starting 1.e4 e5."), ("Scotch", "1.e4 e5 2.Nf3 Nc6 3.d4."), ("Gambit", "An opening where one side gives a pawn for development."), ("Principled move", "A move that follows the opening principles.")],
  "e4 e5 Nf3 Nc6 d4 exd4 Nxd4 Nf6 Nxc6 bxc6 e5 Qe7 Qe2 Nd5",
  r"A Scotch Game. White opened the centre with \textbf{3.d4}, and after the exchanges Black's knight has jumped to \textbf{d5}. Black has doubled pawns but good piece play; the queen on e7 pins the e5 pawn.\par In all open games, Black's aim is the same: develop quickly, castle, and challenge the centre.",
  [r"Against the \textbf{Scotch}: ...Nf6 or ...Bc5 with quick development.", r"Against the \textbf{Four Knights}: develop symmetrically and be ready for ...d5.", r"Against the \textbf{Vienna} and \textbf{King's Gambit}: strike back in the centre with ...d5.", r"In every line: develop, castle, and fight for the centre."],
  ("Remember.", r"Against gambits, you do not have to keep the extra pawn. Quick development and ...d5 are usually the best answer."),
  "opening", r"An open game position. Find the strongest move.", None,
  [r"Answer 1.e4 with ...e5 and develop quickly.", r"Against gambits, strike back with ...d5.", r"Castle early and fight for the centre.", r"Know the typical tactics on f7 and e5."],
  [("What is the Scotch Game?", "1.e4 e5 2.Nf3 Nc6 3.d4"), ("What is the usual answer to gambits?", "Quick development and ...d5"), ("Must you keep the gambit pawn?", "No"), ("What are Black's three aims?", "Develop, castle and fight for the centre")],
  [("Opening Tactics", TAC, [("opening", 6, "item")]), ("Punish Mistakes", TAC, [("opening", 6, "item", "{s} to move. Punish the mistake.")]), ("Central Tactics", TAC, [("fork", 6, "item")]), ("Defend", "Find the threat first.", [("opening", 6, "thr")]), ("Mixed Review", TAC, [("pin", 3, "item"), ("hangingPiece", 3, "item")])],
  "Black against 1.d4: the Queen's Gambit Declined"))

S.append(struct_session(11, "Black against 1.d4: the Queen's Gambit Declined", "Queen's Gambit Declined",
  [r"the \textbf{Queen's Gambit Declined} set-up with ...d5 and ...e6;", r"Black's freeing breaks \textbf{...c5} and \textbf{...e5};", r"a simple plan against the \textbf{London System};", r"typical tactics in QGD positions."],
  [("Queen's Gambit Declined", "1.d4 d5 2.c4 e6: Black keeps the centre with pawns."), ("Freeing break", "A pawn move that gives Black more space."), ("London System", "1.d4 and an early Bf4 for White."), ("Solid", "A position with few weaknesses.")],
  "d4 d5 c4 e6 Nc3 Nf6 Bg5 Be7 e3 O-O Nf3 h6 Bh4 b6",
  r"A Queen's Gambit Declined. Black holds the centre with \textbf{d5 and e6}, has castled, and plays \textbf{...b6} to develop the light-squared bishop on b7.\par Black's main problem in the QGD is the bishop on c8; ...b6 and ...Bb7, or the breaks ...c5 and ...e5, solve it.",
  [r"Keep the d5 pawn strong and develop calmly.", r"Free the game with \textbf{...c5} or \textbf{...e5}.", r"Develop the c8 bishop with ...b6 and ...Bb7.", r"Against the London: ...c5, ...Nc6 and ...Qb6 to attack b2."],
  ("Remember.", r"The QGD is solid but needs a freeing break. Plan ...c5 or ...e5 from the start."),
  "middlegame", r"Find the strongest move.", None,
  [r"The QGD holds the centre with ...d5 and ...e6.", r"Free the game with ...c5 or ...e5.", r"Develop the c8 bishop with ...b6 and ...Bb7.", r"Against the London, attack b2 with ...Qb6."],
  [("Which pawns form the QGD centre?", "d5 and e6"), ("Which breaks free Black's game?", "...c5 and ...e5"), ("Which piece is Black's main problem?", "The c8 bishop"), ("How do you meet the London?", "...c5, ...Nc6 and ...Qb6")],
  [("Opening Tactics", TAC, [("opening", 6, "item")]), ("Pins", TAC, [("pin", 6, "item")]), ("Central Breaks", TAC, [("advancedPawn", 6, "item", None, {"need": first_pawn})]), ("Defend", "Find the threat first.", [("defensiveMove", 6, "thr")]), ("Mixed Review", TAC, [("fork", 3, "item"), ("skewer", 3, "item")])],
  "Mid-Course Arena and Checkpoint"))

S.append(checkpoint(12, "Mid-Course Arena and Checkpoint", C, "1 to 11",
  [["Thinking system (S1--S4)", "The CCA scanner, candidate moves, forcing lines, visualisation."],
   ["Tactics (S5--S8)", "Removing the guard, deflection and decoy, skewers and x-rays, combining two ideas."],
   ["Repertoire (S9--S11)", "The Italian Game, ...e5 against 1.e4, the Queen's Gambit Declined."]], "Piece Activity"))

S.append(tac(13, "Piece Activity", "Piece Activity",
  [r"what makes a piece \textbf{active} or \textbf{passive};", r"good and bad squares for each piece;", r"\textbf{improving your worst piece};", r"first \textbf{outposts} for knights."],
  [("Active piece", "A piece that controls many useful squares."), ("Passive piece", "A piece doing little, often blocked or on the edge."), ("Outpost", "A square where a piece cannot be chased by enemy pawns."), ("Centralisation", "Bringing pieces to the centre.")],
  r"An active piece controls many squares and helps attack or defend. A passive piece does little. When you do not know what to do, find your \textbf{worst piece} and bring it to a better square.",
  [r"Knights love the centre and outposts; a knight on the rim is dim.", r"Bishops want open diagonals.", r"Rooks want open files and the seventh rank.", r"The queen likes central squares where it cannot be chased easily."],
  [("Active Pieces Win", ("middlegame", r"The side to move has active pieces. Find the strongest move.", {})), ("A Knight on an Outpost", (None, r"The key move is made by a knight.", {"need": first_piece(chess.KNIGHT)}))],
  [r"Active pieces control many useful squares.", r"Improve your worst piece when you have no plan.", r"Knights want outposts, bishops diagonals, rooks open files.", r"Active pieces create tactics."],
  [("What is an active piece?", "A piece that controls many useful squares"), ("What should you do when you have no plan?", "Improve your worst piece"), ("Where do knights want to be?", "In the centre or on outposts"), ("What do rooks want?", "Open files and the seventh rank")],
  [("Knight Moves", TAC, [(None, 6, "item", "{s} to move. Find the strongest knight move.", {"need": first_piece(chess.KNIGHT)})]), ("Bishop Moves", TAC, [(None, 6, "item", "{s} to move. Find the strongest bishop move.", {"need": first_piece(chess.BISHOP)})]), ("Rook Moves", TAC, [(None, 6, "item", "{s} to move. Find the strongest rook move.", {"need": first_piece(chess.ROOK)})]), ("Queen Moves", TAC, [(None, 6, "item", "{s} to move. Find the strongest queen move.", {"need": first_piece(chess.QUEEN)})]), ("Mixed Review", TAC, [("middlegame", 6, "item")])],
  "Pawn Weaknesses"))

S.append(tac(14, "Pawn Weaknesses", "Pawn Weaknesses",
  [r"\textbf{doubled}, \textbf{isolated} and \textbf{backward} pawns;", r"why weak pawns become \textbf{targets};", r"how to attack a weak pawn;", r"when a weak pawn is not really weak."],
  [("Doubled pawns", "Two pawns of the same colour on one file."), ("Isolated pawn", "A pawn with no friendly pawns on the neighbouring files."), ("Backward pawn", "A pawn left behind its neighbours that cannot safely advance."), ("Target", "A weakness you can attack.")],
  r"Pawns cannot move backwards, so a weak pawn stays weak. Pawns that cannot be defended by other pawns need pieces to protect them, and those pieces become passive. Attack weak pawns with several pieces.",
  [r"\textbf{Isolated pawns}: no pawn can defend them; the square in front is a good outpost.", r"\textbf{Doubled pawns}: often slow and hard to defend.", r"\textbf{Backward pawns}: the square in front is a hole.", r"Pile up on the weak pawn: more attackers than defenders."],
  [("Win a Weak Pawn", ("endgame", r"Find the move that wins material or a weak pawn.", {})), ("Pawns in the Endgame", ("pawnEndgame", r"A pawn endgame. Find the strongest move.", {}))],
  [r"Doubled, isolated and backward pawns are common weaknesses.", r"Weak pawns need pieces to defend them.", r"Attack weak pawns with several pieces.", r"The square in front of a weak pawn is often an outpost."],
  [("What is an isolated pawn?", "A pawn with no friendly pawns on neighbouring files"), ("What is a backward pawn?", "A pawn left behind that cannot safely advance"), ("Why are weak pawns a problem?", "They need pieces to defend them"), ("How do you win a weak pawn?", "Attack it with more pieces than defend it")],
  [("Endgame Targets", TAC, [("endgame", 6, "item")]), ("Pawn Endgames", TAC, [("pawnEndgame", 6, "item")]), ("Rook Endgames", TAC, [("rookEndgame", 6, "item")]), ("Promotion", TAC, [("promotion", 6, "item")]), ("Mixed Review", TAC, [("endgame", 3, "item"), ("advancedPawn", 3, "item")])],
  "Open Files and Rooks"))

S.append(tac(15, "Open Files and Rooks", "Open Files and Rooks",
  [r"how to \textbf{take an open file} with your rooks;", r"\textbf{doubling rooks} on a file;", r"the power of a rook on the \textbf{seventh rank};", r"rook tactics on files and ranks."],
  [("Open file", "A file with no pawns."), ("Half-open file", "A file with only enemy pawns."), ("Doubled rooks", "Two rooks on the same file."), ("Seventh rank", "The second rank from the opponent's side, where their pawns start.")],
  r"Rooks are strongest on open files. Take the open file first, double your rooks, and then invade the \textbf{seventh rank}, where the enemy pawns are and the king is often trapped.",
  [r"Put a rook on the open file before your opponent does.", r"Double rooks to control the file.", r"Use the file to reach the seventh rank.", r"A rook on the seventh attacks pawns and cuts off the king."],
  [("Rook Power", (None, r"The rook decides the game. Find the strongest move.", {"need": first_piece(chess.ROOK)})), ("Back-Rank Danger", ("backRankMate", r"The back rank is weak. Find the strongest move.", {}))],
  [r"Rooks belong on open files.", r"Double rooks to control a file.", r"Invade the seventh rank.", r"Watch the back rank for both sides."],
  [("Where are rooks strongest?", "On open files"), ("What does doubling rooks do?", "It gives control of the file"), ("Why is the seventh rank strong?", "The rook attacks pawns and cuts off the king"), ("What should both sides watch?", "The back rank")],
  [("Rook Moves", TAC, [(None, 6, "item", "{s} to move. Find the strongest rook move.", {"need": first_piece(chess.ROOK)})]), ("Back-Rank Mates", TAC, [("backRankMate", 6, "item")]), ("Rook Endgames", TAC, [("rookEndgame", 6, "item")]), ("Skewers on Files", TAC, [("skewer", 6, "item")]), ("Mixed Review", TAC, [("rookEndgame", 3, "item"), ("pin", 3, "item")])],
  "Good and Bad Trades"))

S.append(tac(16, "Good and Bad Trades", "Good and Bad Trades",
  [r"which pieces to \textbf{trade} and which to \textbf{keep};", r"\textbf{trading when ahead}, avoiding trades when behind;", r"trading the opponent's \textbf{best piece};", r"how trades change the position."],
  [("Trade", "Exchanging one piece for another of equal value."), ("Simplify", "Trade pieces to make the position simpler."), ("Key piece", "A piece that holds the position together."), ("Ahead in material", "Having more material than the opponent.")],
  r"Trades are never neutral. When you are \textbf{ahead in material}, trade pieces: the endgame is easier to win. When you are \textbf{behind}, avoid trades. Trade your bad pieces for your opponent's good ones.",
  [r"Ahead? Trade pieces, not pawns.", r"Behind? Keep pieces on and look for chances.", r"Trade your opponent's best attacker or defender.", r"Keep your best piece."],
  [("Trade into a Win", (None, r"A trade wins the game. Find it.", {"need": all_of(first_capture, not_mate)})), ("A Winning Endgame", ("endgame", r"After the trades, find the winning move.", {}))],
  [r"When ahead, trade pieces.", r"When behind, avoid trades.", r"Trade the opponent's best piece; keep yours.", r"Every trade changes the position."],
  [("What should you trade when ahead?", "Pieces, not pawns"), ("What should you do when behind?", "Avoid trades"), ("Which enemy piece should you trade?", "Their best piece"), ("Are trades neutral?", "No, every trade changes the position")],
  [("Winning Trades", TAC, [(None, 6, "count", None, {"need": all_of(first_capture, not_mate)})]), ("Endgames", TAC, [("endgame", 6, "item")]), ("Remove the Defender", TAC, [("capturingDefender", 6, "item")]), ("Defend", "Find the threat first.", [("defensiveMove", 6, "thr")]), ("Mixed Review", TAC, [("fork", 3, "item"), ("endgame", 3, "item")])],
  "Attacking the King in the Centre"))

S.append(tac(17, "Attacking the King in the Centre", "King in the Centre",
  [r"why an \textbf{uncastled king} is a target;", r"opening lines with pawn breaks and \textbf{sacrifices};", r"typical sacrifices on \textbf{e6 and f7};", r"how to stop your own king getting caught."],
  [("Uncastled king", "A king that has not castled and is still in the centre."), ("Open lines", "Files and diagonals without pawns."), ("Lead in development", "Having more pieces in play than the opponent."), ("Sacrifice", "Giving material for an attack.")],
  r"If the enemy king is still on e8 and you have more pieces developed, open the centre. Pawn breaks and sacrifices on \textbf{e6} or \textbf{f7} open files for your rooks and diagonals for your bishops and queen.",
  [r"Count developed pieces: you need a clear lead.", r"Open files with pawn breaks like d4-d5 or e4-e5.", r"Sacrifice on e6 or f7 to rip the king's cover.", r"Bring rooks to the open d- and e-files."],
  [("Catch the King", ("exposedKing", r"The king is stuck in the centre. Find the attack.", {})), ("A Sacrifice", ("sacrifice", r"Find the sacrifice that opens the king.", {}))],
  [r"An uncastled king is a target.", r"You need a lead in development.", r"Open lines with breaks and sacrifices.", r"Castle early to keep your own king safe."],
  [("Why is an uncastled king a target?", "The centre opens and pieces can attack it"), ("What do you need to attack it?", "A lead in development"), ("Where are typical sacrifices?", "On e6 and f7"), ("How do you keep your own king safe?", "Castle early")],
  [("Exposed Kings", TAC, [("exposedKing", 6, "item")]), ("Sacrifices", TAC, [("sacrifice", 6, "item")]), ("Opening Attacks", TAC, [("opening", 6, "item")]), ("Mate in Two", TAC, [("mateIn2", 6, "item", "{s} to move. Mate in two.")]), ("Mixed Review", TAC, [("discoveredAttack", 3, "item"), ("doubleCheck", 3, "item")])],
  "Attacking the Castled King"))

S.append(tac(18, "Attacking the Castled King", "The Castled King",
  [r"how to \textbf{bring pieces} to the kingside;", r"the \textbf{Greek gift} idea Bxh7+;", r"attacking with \textbf{pawns} against the castled king;", r"typical mating patterns."],
  [("Castled king", "A king that has castled, usually on g1/g8 or c1/c8."), ("Greek gift", "The bishop sacrifice Bxh7+ (or ...Bxh2+)."), ("Pawn storm", "Advancing pawns towards the enemy king."), ("Mating pattern", "A typical arrangement of pieces that gives mate.")],
  r"To attack a castled king you need \textbf{more attackers than defenders} near the king. Bring the queen, a knight and a bishop close, then look for sacrifices that open the king's pawn cover.",
  [r"Count attackers and defenders near the king.", r"Bring the queen and knights first.", r"The Greek gift Bxh7+ works when a knight can follow on g5 and the queen on h5.", r"Push pawns only if your own king is safe."],
  [("Attack!", ("kingsideAttack", r"Find the strongest attacking move.", {})), ("The Greek Gift", ("sacrifice", r"A bishop sacrifice on h7 or h2. Calculate the follow-up.", {"need": greek_gift}))],
  [r"Bring more attackers than defenders near the king.", r"The queen and knights lead the attack.", r"The Greek gift needs a knight to g5 and the queen to h5.", r"Push pawns only if your king is safe."],
  [("What do you need to attack a castled king?", "More attackers than defenders"), ("What is the Greek gift?", "The bishop sacrifice Bxh7+"), ("Which pieces follow it?", "A knight to g5 and the queen to h5"), ("When can you push pawns?", "When your own king is safe")],
  [("Kingside Attacks", TAC, [("kingsideAttack", 6, "item")]), ("Mate in Two", TAC, [("mateIn2", 6, "item", "{s} to move. Mate in two.")]), ("Mate in Three", TAC, [("mateIn3", 6, "item", "{s} to move. Mate in three.")]), ("Sacrifices", TAC, [("sacrifice", 6, "item")]), ("Mixed Review", TAC, [("backRankMate", 3, "item"), ("attraction", 3, "item")])],
  "Prophylaxis: What Does My Opponent Want?"))

S.append(tac(19, "Prophylaxis: What Does My Opponent Want?", "Prophylaxis",
  [r"what \textbf{prophylaxis} means;", r"asking \textbf{``what does my opponent want?''} every move;", r"stopping threats and plans \textbf{before} they happen;", r"quiet defensive moves that save games."],
  [("Prophylaxis", "Stopping the opponent's idea before it happens."), ("Threat", "Something the opponent wants to do next move."), ("Plan", "A longer idea the opponent is working towards."), ("Quiet move", "A move that is not a check or capture.")],
  r"Before every move, ask: \emph{what does my opponent want to do?} If they have a threat, deal with it. If they have a plan, try to stop it early. This habit is called \textbf{prophylaxis}.",
  [r"Look at your opponent's last move: what does it attack or prepare?", r"Imagine it is their turn again: what would they play?", r"If that move hurts you, stop it now.", r"Often a quiet move is enough."],
  [("Find the Threat", ("defensiveMove", r"Your opponent has a threat. Find it, then stop it.", {})), ("A Quiet Defence", ("defensiveMove", r"A calm move stops the opponent's idea.", {"need": first_quiet}))],
  [r"Ask 'what does my opponent want?' every move.", r"Imagine it is their turn again.", r"Stop threats and plans early.", r"A quiet move is often enough."],
  [("What is prophylaxis?", "Stopping the opponent's idea before it happens"), ("What question should you ask?", "What does my opponent want?"), ("How can you find their idea?", "Imagine it is their turn again"), ("Is a quiet move enough?", "Often, yes")],
  [("Find the Threat", "Find the threat first, then the best move.", [("defensiveMove", 6, "thr")]), ("Quiet Defence", "The best defence is quiet.", [("defensiveMove", 6, "thr", None, {"need": first_quiet})]), ("Endgame Defence", "Find the threat first.", [("endgame", 6, "thr", None, {"need": under_attack})]), ("Back-Rank Safety", TAC, [("backRankMate", 6, "item")]), ("Mixed Review", TAC, [("defensiveMove", 3, "thr"), ("fork", 3, "item")])],
  "Defence and Counterattack"))

S.append(tac(20, "Defence and Counterattack", "Defence and Counterattack",
  [r"how to \textbf{defend calmly} when attacked;", r"\textbf{trading attackers};", r"\textbf{counterattacking} when your threats are faster;", r"finding the move that turns the game around."],
  [("Defence", "Moves that stop the opponent's attack."), ("Counterattack", "Making your own threats while defending."), ("Attacker", "A piece taking part in the attack."), ("Turning point", "A move that changes who is better.")],
  r"When you are attacked, stay calm. Find the threat, then choose: \textbf{defend}, \textbf{trade the strongest attacker}, or \textbf{counterattack}. A counterattack works only if your threats are faster or bigger.",
  [r"Find the threat first.", r"Trade off the strongest attacking piece.", r"Bring a defender near your king.", r"Counterattack only if your threats come first."],
  [("Defend", ("defensiveMove", r"Find the best defence.", {})), ("Strike Back", ("exposedKing", r"Find the counterattack against the enemy king.", {}))],
  [r"Stay calm and find the threat first.", r"Trade the strongest attacker.", r"Bring defenders near your king.", r"Counterattack only if your threats come first."],
  [("What is the first step in defence?", "Find the threat"), ("Which enemy piece should you trade?", "The strongest attacker"), ("When does a counterattack work?", "When your threats are faster or bigger"), ("Name one defensive method.", "Bring a defender near the king")],
  [("Find the Defence", "Find the threat first.", [("defensiveMove", 6, "thr")]), ("Counterattack", TAC, [("exposedKing", 6, "item")]), ("Mates for Both Sides", TAC, [("mateIn2", 6, "item", "{s} to move. Mate in two.")]), ("Only Moves", "Only one move holds.", [("defensiveMove", 6, "thr", "{s} to move. Find the only move that holds.")]), ("Mixed Review", TAC, [("discoveredAttack", 3, "item"), ("defensiveMove", 3, "thr")])],
  "Pawn Endgames: Opposition and Key Squares"))

S.append(concept(21, "Pawn Endgames: Opposition and Key Squares", "Opposition and Key Squares",
  [r"the \textbf{opposition}: kings facing each other;", r"the \textbf{key squares} of a pawn;", r"\textbf{outflanking} the enemy king;", r"why one tempo decides pawn endgames."],
  [("Opposition", "Kings facing each other with one square between them; the side not to move has the opposition."), ("Key squares", "Squares that, if your king reaches them, guarantee promotion."), ("Outflanking", "Going around the enemy king."), ("Tempo", "One move; in pawn endgames, one tempo often decides.")],
  [("The Opposition",
    ("fen", "8/3k4/8/3K4/3P4/8/8/8 w - - 0 1", r"Kings on d5 and d7, pawn on d4. \textbf{With White to move} it is a draw: Black keeps the opposition (for example 1.Kc5 Kc7). \textbf{With Black to move} White wins: after 1...Ke7 2.Kc6 or 1...Kc7 2.Ke6, White's king reaches the key squares in front of the pawn.", {"red": ["d7"], "green": ["c6", "d6", "e6"]})),
   ("Key Squares",
    ("p", r"For a pawn on the fourth rank, the key squares are the three squares two ranks in front of it (for a pawn on d4: c6, d6 and e6). If your king reaches a key square, the pawn queens whatever the defender does. Use the opposition and outflanking to get there."),
    ("pz", "pawnEndgame", r"A pawn endgame. Find the winning or saving move.", {})),
   ("King Moves Decide",
    ("pz", "pawnEndgame", r"The right king move decides. Find it.", {"need": first_king}))],
  [r"The opposition decides many pawn endgames.", r"Reach the key squares and the pawn queens.", r"Use outflanking to go around the enemy king.", r"One tempo can change the result."],
  [("What is the opposition?", "Kings facing each other with one square between them"), ("What are the key squares of a d4 pawn?", "c6, d6 and e6"), ("What is outflanking?", "Going around the enemy king"), ("How much can one tempo matter?", "It can change the result")],
  [("Pawn Endgames", TAC, [("pawnEndgame", 6, "item")]), ("King Moves", TAC, [("pawnEndgame", 6, "item", None, {"need": first_king})]), ("Pawn Races", TAC, [("promotion", 6, "item", None, {"need": few(10)})]), ("Endgames", TAC, [("endgame", 6, "item", None, {"need": few(10)})]), ("Mixed Review", TAC, [("pawnEndgame", 6, "item")])],
  "First Rook Endgames"))

S.append(tac(22, "First Rook Endgames", "First Rook Endgames",
  [r"why the \textbf{active rook} is so important;", r"\textbf{cutting off} the enemy king;", r"the rook \textbf{behind a passed pawn};", r"basic rook endgame tactics."],
  [("Active rook", "A rook that attacks pawns or cuts off the king."), ("Cut off", "Keeping the enemy king away with your rook on a file or rank."), ("Passed pawn", "A pawn with no enemy pawns in front on its file or the neighbouring files."), ("Behind the pawn", "A rook placed behind a passed pawn, on the same file.")],
  r"Rook endgames are the most common endgames. Three simple rules win many of them: keep your rook \textbf{active}, use it to \textbf{cut off} the enemy king, and put it \textbf{behind passed pawns} (yours or your opponent's).",
  [r"An active rook is worth more than a pawn.", r"Cut off the enemy king on a file or rank.", r"Rooks belong behind passed pawns.", r"Bring your king forward: it is a strong piece in the endgame."],
  [("A Rook Endgame", ("rookEndgame", r"Find the strongest move.", {"need": is_rook_end})), ("Another Rook Endgame", ("rookEndgame", r"Use the rook actively. Find the best move.", {}))],
  [r"Keep your rook active.", r"Cut off the enemy king.", r"Put rooks behind passed pawns.", r"Use your king actively."],
  [("Which is more important: an active rook or a pawn?", "Often the active rook"), ("What does cutting off the king mean?", "Keeping it away with your rook on a file or rank"), ("Where do rooks belong with passed pawns?", "Behind them"), ("What should the king do in the endgame?", "Come forward and take part")],
  [("Rook Endgames", TAC, [("rookEndgame", 6, "item")]), ("Active Rooks", TAC, [("rookEndgame", 6, "item", None, {"need": first_piece(chess.ROOK)})]), ("Promotion", TAC, [("promotion", 6, "item")]), ("Defend", "Find the threat first.", [("rookEndgame", 6, "thr", None, {"need": under_attack})]), ("Mixed Review", TAC, [("rookEndgame", 6, "item")])],
  "Converting a Winning Position"))

S.append(tac(23, "Converting a Winning Position", "Converting",
  [r"how to \textbf{win} when you are ahead;", r"\textbf{trading pieces}, pushing \textbf{passed pawns} and staying safe;", r"avoiding \textbf{counterplay} and blunders;", r"technique in the endgame."],
  [("Convert", "Turn an advantage into a win."), ("Technique", "The skill of winning won positions."), ("Counterplay", "The opponent's chances to strike back."), ("Simplify", "Trade pieces to make the win easier.")],
  r"Many games are lost from winning positions because the stronger side relaxed. Converting needs a clear method: \textbf{stay safe}, \textbf{trade pieces}, \textbf{push your passed pawn} and take away counterplay.",
  [r"First check your king's safety and your loose pieces.", r"Trade pieces (not pawns) to reach a simple endgame.", r"Create and push a passed pawn.", r"Do not rush: take away your opponent's tricks first."],
  [("Win the Game", ("endgame", r"The side to move is better. Find the clean winning move.", {})), ("Promote", ("promotion", r"Find the way to promote the pawn.", {}))],
  [r"Stay safe first.", r"Trade pieces, not pawns.", r"Create and push a passed pawn.", r"Take away counterplay; do not rush."],
  [("What is converting?", "Turning an advantage into a win"), ("What should you trade when ahead?", "Pieces, not pawns"), ("What wins most endgames?", "A passed pawn"), ("What should you take away first?", "The opponent's counterplay")],
  [("Clean Wins", TAC, [("endgame", 6, "item")]), ("Promotion", TAC, [("promotion", 6, "item")]), ("Winning Trades", TAC, [(None, 6, "count", None, {"need": all_of(first_capture, not_mate, few(16))})]), ("Defend", "Find the threat first.", [("endgame", 6, "thr", None, {"need": under_attack})]), ("Mixed Review", TAC, [("rookEndgame", 3, "item"), ("pawnEndgame", 3, "item")])],
  "Graduation: Final Test and Arena"))

S.append(checkpoint(24, "Graduation: Final Test and Arena", C, "1 to 23",
  [["Thinking system (S1--S4)", "CCA scanner, candidate moves, forcing lines, visualisation."],
   ["Tactics (S5--S8)", "Removing the guard, deflection and decoy, skewers and x-rays, combining two ideas."],
   ["Repertoire (S9--S11)", "Italian Game, ...e5 against 1.e4, Queen's Gambit Declined."],
   ["Middlegame (S13--S16)", "Piece activity, pawn weaknesses, open files, good and bad trades."],
   ["Attack and defence (S17--S20)", "King in the centre, castled king, prophylaxis, counterattack."],
   ["Endgames (S21--S23)", "Opposition and key squares, first rook endgames, converting."]], None, final=True))
