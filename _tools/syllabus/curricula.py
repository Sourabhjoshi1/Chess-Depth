"""ChessDepth Academy course plans: Beginner I, Beginner II, Intermediate 1-3."""
from openpyxl import load_workbook

def from_xlsx(path):
    wb = load_workbook(path, data_only=True); ws = wb["Curriculum"]; ps = wb["Parts"]
    sessions = []
    for r in range(6, 6 + 40):
        n = ws.cell(r, 1).value
        if not isinstance(n, int): break
        sessions.append((ws.cell(r, 2).value, ws.cell(r, 3).value, ws.cell(r, 4).value, ws.cell(r, 11).value or ""))
    parts = []
    for r in range(2, 20):
        a = ps.cell(r, 1).value
        if not a or a == "Total": break
        parts.append((a, ps.cell(r, 2).value, ps.cell(r, 3).value))
    return parts, sessions

def P(parts, rows):
    """rows: (part letter, title, learn, note) -> (part name, ...)"""
    name = {p[0][0]: p[0] for p in parts}
    return [(name[l], t, w, n) for l, t, w, n in rows]

# ---------------- Intermediate 1 (800-1000) ----------------
INT1_PARTS = [
    ("A: A thinking system", "Checks, captures and attacks for both sides, candidate moves, calculating and visualising", "1-4"),
    ("B: Tactics in depth", "Removing the guard, overloading, deflection, decoy, skewers, x-rays and combining two ideas", "5-8"),
    ("C: An opening repertoire", "A complete repertoire: the Italian with White, ...e5 and the Queen's Gambit Declined with Black, plus a checkpoint", "9-12"),
    ("D: Middlegame foundations", "Active pieces, pawn weaknesses, open files and good and bad trades", "13-16"),
    ("E: Attack and defence", "Attacking the king in the centre and after castling, prophylaxis and counterattack", "17-20"),
    ("F: Endgames and the finish", "Opposition and key squares, first rook endgames, converting an advantage, final test", "21-24"),
]
INT1 = P(INT1_PARTS, [
    ("A", "Level check and the CCA scanner", "A short test on Beginner II; the Checks, Captures, Attacks scan for both sides before every move", "Builds on Beginner II S1 and S19"),
    ("A", "Candidate moves and the blunder check", "Choosing two or three candidate moves, comparing them, and a final blunder check before playing", "New thinking skill"),
    ("A", "Calculating forcing lines", "Calculating checks and captures two moves deep, counting the material at the end of a line", "Builds on Beginner II S4"),
    ("A", "Visualisation", "Holding the position in your head, blindfold drills, seeing where pieces stand after three moves", "Uses the free blindfold workbooks"),
    ("B", "Removing the guard and overloading", "Capturing or chasing a defender, spotting overloaded pieces with two jobs", "Builds on Beginner II S12"),
    ("B", "Deflection and decoy in depth", "Two-move and three-move combinations that pull a piece away or onto a bad square", "Builds on Beginner II S12"),
    ("B", "Skewers and x-rays", "Skewers with check, x-ray attacks and defence through a piece", "Builds on Beginner I S15"),
    ("B", "Combining two ideas", "Combinations that join two motifs, such as a deflection followed by a fork", "Tactics review"),
    ("C", "White: Italian Game repertoire", "The Giuoco Pianissimo with d3, c3 and a slow d4; typical plans for both sides", "Builds on Beginner II S14"),
    ("C", "Black against 1.e4: ...e5 in practice", "Meeting the Scotch, Four Knights, Vienna and King's Gambit with simple, principled moves", "New repertoire"),
    ("C", "Black against 1.d4: the Queen's Gambit Declined", "The QGD with ...c5 and ...e5 breaks; a plan against the London System", "Builds on Beginner II S15"),
    ("C", "Mid-course arena and checkpoint", "Coached 15+10 games with the CCA scan, plus a 30-problem test on sessions 1 to 11", "Checkpoint test"),
    ("D", "Piece activity", "Good and bad squares for each piece, improving your worst piece, first outposts", "New theme"),
    ("D", "Pawn weaknesses", "Doubled, isolated and backward pawns; how they become targets", "New theme"),
    ("D", "Open files and rooks", "Taking open files, doubling rooks, the 7th rank", "Builds on Beginner I S19"),
    ("D", "Good and bad trades", "Which pieces to trade, trading when ahead, avoiding trades when behind", "Builds on Beginner II S19"),
    ("E", "Attacking the king in the centre", "Opening lines against an uncastled king, sacrifices on e6 and f7", "New theme"),
    ("E", "Attacking the castled king", "Bringing pieces to the kingside, the Greek gift (Bxh7+) idea, attacking with pawns", "Covered in depth in Intermediate 2"),
    ("E", "Prophylaxis: what does my opponent want?", "Finding the opponent's threat and plan, and stopping it before it happens", "Builds on Beginner II S19"),
    ("E", "Defence and counterattack", "Defending calmly, trading attackers, counterattacking when attacked", "New theme"),
    ("F", "Pawn endgames: opposition and key squares", "Direct opposition, the key squares of a pawn, outflanking", "Builds on Beginner I S18"),
    ("F", "First rook endgames", "Active rook, cutting off the king, the rook behind a passed pawn", "Lucena and Philidor come in Intermediate 2"),
    ("F", "Converting a winning position", "Winning with an extra piece or pawn: trade pieces, push passed pawns, stay safe", "New theme"),
    ("F", "Graduation: final test and arena", "A 30-problem final test, coached tournament games, game review and a roadmap to Intermediate 2", "Final test"),
])

# ---------------- Intermediate 2 (1000-1200) ----------------
INT2_PARTS = [
    ("A: Deeper calculation", "Candidate trees, in-between moves, desperados, clearance and interference", "1-4"),
    ("B: Mating attacks", "The Greek gift, pawn storms with opposite castling, rook lifts and typical sacrifices", "5-8"),
    ("C: Repertoire expansion", "Italian main lines and the Evans Gambit, a 1.d4 system, the Caro-Kann or deeper ...e5, plus a checkpoint", "9-12"),
    ("D: Strategy", "Good and bad bishops, knight outposts, weak squares and pawn majorities", "13-16"),
    ("E: Planning", "Evaluating a position, making a plan, prophylaxis and space", "17-20"),
    ("F: Endgames", "Key squares and triangulation, Lucena and Philidor, minor piece endgames, final test", "21-24"),
]
INT2 = P(INT2_PARTS, [
    ("A", "Level check and candidate move trees", "A short test on Intermediate 1; building a small tree of candidate moves and replies", "Builds on Intermediate 1 S2 and S3"),
    ("A", "The in-between move (zwischenzug)", "Inserting a check or threat before recapturing; spotting your opponent's in-between moves", "New theme"),
    ("A", "Desperados and counting combinations", "Pieces that are lost anyway and sell themselves dearly; counting material to the end of a combination", "Builds on Beginner II S18"),
    ("A", "Clearance and interference", "Clearing a square or line for another piece; cutting the line between two enemy pieces", "New theme"),
    ("B", "The Greek gift sacrifice", "Bxh7+ followed by Ng5+ and Qh5: when it works and when it does not", "Builds on Intermediate 1 S18"),
    ("B", "Opposite-side castling and pawn storms", "Racing pawn storms, opening files towards the king, balancing attack and defence", "Links to World Championship 2026 Game 12"),
    ("B", "Heavy pieces in the attack", "Rook lifts, queen and rook batteries, attacking along open files", "New theme"),
    ("B", "Typical sacrifices against the king", "Sacrifices on f7, g7 and h6; clearing the way to the king", "New theme"),
    ("C", "White: Italian main lines and the Evans Gambit", "Deeper Italian plans, the Evans Gambit for active play, the Two Knights in depth", "Builds on Intermediate 1 S9"),
    ("C", "White: a 1.d4 system", "The core ideas of the Queen's Gambit and the London System as a second weapon", "New repertoire"),
    ("C", "Black against 1.e4: the Caro-Kann or deeper ...e5", "One solid defence studied in depth: plans, pawn breaks and typical endgames", "Builds on Intermediate 1 S10"),
    ("C", "Mid-course arena and opening diagnostics", "Coached games that test the new repertoire under time pressure, plus a 30-problem checkpoint", "Checkpoint test"),
    ("D", "Good and bad bishops", "Bishops and pawn chains, improving a bad bishop, trading the right bishop", "Builds on Intermediate 1 S13"),
    ("D", "Knights and outposts", "Creating and occupying outposts, the knight against a bad bishop", "Builds on Intermediate 1 S13"),
    ("D", "Weak squares and holes", "Squares that pawns can no longer protect, and how to use or fix them", "Builds on Intermediate 1 S14"),
    ("D", "Pawn majorities and passed pawns", "Using a queenside majority, creating a passed pawn in the middlegame", "Builds on Beginner II S17"),
    ("E", "Evaluating a position", "Imbalances: material, king safety, piece activity, pawn structure, space", "New theme"),
    ("E", "Making a plan", "Choosing a target, finding the best squares for each piece, a multi-move plan", "Builds on Intermediate 1 S13 to S16"),
    ("E", "Prophylaxis II", "Stopping the opponent's best plan, restricting pieces, improving your position quietly", "Builds on Intermediate 1 S19"),
    ("E", "Space and restriction", "Using a space advantage, cramping the opponent, the right moment to open the position", "New theme"),
    ("F", "Pawn endgames: key squares and triangulation", "Key squares, triangulation and zugzwang, outside and protected passed pawns", "Builds on Intermediate 1 S21"),
    ("F", "Rook endgames: Lucena and Philidor", "Building a bridge to win (Lucena) and the third-rank defence to draw (Philidor)", "Builds on Intermediate 1 S22"),
    ("F", "Minor piece endgames", "Bishop against knight, same-coloured and opposite-coloured bishops, guiding a passed pawn", "New theme"),
    ("F", "Graduation: final test and arena", "A 30-problem final test, coached games, review of recurring mistakes and a roadmap to Intermediate 3", "Final test"),
])

# ---------------- Intermediate 3 (1200-1400) ----------------
INT3_PARTS = [
    ("A: Calculation under pressure", "A thinking process for real games, longer forcing lines, only-move defence, endgame counting", "1-4"),
    ("B: Dynamic play", "Exchange sacrifices, pawn sacrifices for the initiative, opposite-coloured bishops, defending attacks", "5-8"),
    ("C: Opening structures", "Isolated queen's pawn, Carlsbad and minority attack, Sicilian-type structures, plus a checkpoint", "9-12"),
    ("D: Advanced strategy", "Blockade and overprotection, the two bishops, transitions to the endgame, heavy pieces", "13-16"),
    ("E: Learning from the masters", "Capablanca, Morphy and Tal, Petrosian and Karpov, and modern World Championship games", "17-20"),
    ("F: Technical endgames", "Practical rook endgames, queen endgames, fortresses and drawing technique, final test", "21-24"),
]
INT3 = P(INT3_PARTS, [
    ("A", "Level check and a thinking process", "A short test on Intermediate 2; a step-by-step thinking process and time management for 15+10 and classical games", "Builds on Intermediate 2 S1"),
    ("A", "Longer forcing lines", "Calculating three and four moves deep, quiet moves inside combinations, checking the final position", "Builds on Intermediate 2 S1 to S4"),
    ("A", "Only moves in defence", "Finding the one move that holds, calculating the opponent's threats first", "New theme"),
    ("A", "Endgame calculation", "Counting pawn races, king routes and tempo moves precisely", "Builds on Intermediate 2 S21"),
    ("B", "The exchange sacrifice", "Giving a rook for a minor piece to win squares, pawns or attacking chances", "New theme"),
    ("B", "Pawn sacrifices and the initiative", "Gambits in the middlegame, opening lines, keeping the initiative", "New theme"),
    ("B", "Attacking with opposite-coloured bishops", "Why opposite-coloured bishops favour the attacker, attacking on your bishop's colour", "Builds on Intermediate 2 S23"),
    ("B", "Defending difficult positions", "Simplifying, giving back material, building a defensive line, counter-sacrifices", "Builds on Intermediate 1 S20"),
    ("C", "The isolated queen's pawn", "Playing with and against the IQP: activity, the d5 break, blockading on d4 or d5", "New structure"),
    ("C", "The Carlsbad structure and minority attack", "Typical plans from the Queen's Gambit Exchange: b4-b5 for White, kingside play for Black", "Builds on Intermediate 2 S10"),
    ("C", "Sicilian-type structures", "Open Sicilian ideas for both sides: the d5 square, ...d5 and ...b5 breaks, attacking on opposite wings", "New structure"),
    ("C", "Mid-course arena and checkpoint", "Coached classical games, plus a 30-problem test on sessions 1 to 11", "Checkpoint test"),
    ("D", "Blockade and overprotection", "Nimzowitsch's ideas: blockading passed pawns, overprotecting key squares", "Builds on Intermediate 2 S19"),
    ("D", "The two bishops", "Using the bishop pair, opening the position, when to give one up", "Builds on Intermediate 2 S13"),
    ("D", "Transitions to the endgame", "Choosing the right moment and the right pieces to trade into a winning or drawing endgame", "Builds on Intermediate 1 S16"),
    ("D", "Heavy pieces in the middlegame", "Doubling on files, the 7th rank, queen and rook coordination", "Builds on Intermediate 1 S15"),
    ("E", "Capablanca: simplicity and the endgame", "Clear plans, small advantages and smooth endgame technique", "Master games"),
    ("E", "Morphy and Tal: development and attack", "Rapid development, open lines, sacrifices for the initiative", "Master games"),
    ("E", "Petrosian and Karpov: prophylaxis", "Restricting the opponent, positional squeezes, prophylactic exchanges", "Master games"),
    ("E", "Modern masters and the 2026 World Championship", "Ideas from Carlsen, Gukesh and Sindarov, with ChessDepth's game reports", "Uses chessdepth.in blog reports"),
    ("F", "Practical rook endgames", "Rook against pawns, three against two on one side, the active rook", "Builds on Intermediate 2 S22"),
    ("F", "Queen endgames", "Queen against pawn on the 7th rank, perpetual check, centralising the queen", "New theme"),
    ("F", "Fortresses and drawing technique", "Wrong-coloured bishop and rook's pawn, fortresses, saving a worse endgame", "Builds on Beginner II S18"),
    ("F", "Graduation: final test and arena", "A 30-problem final test, coached classical games, personal review and a roadmap to Advanced 1", "Final test"),
])

COURSES = [
    dict(key="beg1", name="Beginner I", short="Beginner", band="0 to 600", n=20,
         folder="Beginner I", file="ChessDepth_Beginner_I_Syllabus",
         goal="Learn every rule of chess, the basic checkmates, the first tactics and a simple opening, and play a full game with a plan.",
         prereq="None. For complete beginners and children who know a few moves."),
    dict(key="beg2", name="Beginner II (Advanced Beginner)", short="Beginner II", band="600 to 800", n=20,
         folder="Advanced Beginner, Beginner II", file="ChessDepth_Beginner_II_Syllabus",
         goal="Play safer and sharper chess: stop giving away pieces, find mates in one and two, learn the main mating patterns and tactics, and play the opening with a plan.",
         prereq="Beginner I, or a rating of about 600."),
    dict(key="int1", name="Intermediate 1", short="Intermediate 1", band="800 to 1000", n=24,
         folder="Intermediate 1", file="ChessDepth_Intermediate_1_Syllabus",
         goal="Build a reliable thinking system, deepen tactics, play a complete opening repertoire, and learn the foundations of middlegame play, attack, defence and endgames.",
         prereq="Beginner II, or a rating of about 800."),
    dict(key="int2", name="Intermediate 2", short="Intermediate 2", band="1000 to 1200", n=24,
         folder="Intermediate 2", file="ChessDepth_Intermediate_2_Syllabus",
         goal="Calculate deeper, attack the king with confidence, expand the repertoire, and make plans based on bishops, knights, weak squares and pawn structure; master the key theoretical endgames.",
         prereq="Intermediate 1, or a rating of about 1000."),
    dict(key="int3", name="Intermediate 3", short="Intermediate 3", band="1200 to 1400", n=24,
         folder="Intermediate 3", file="ChessDepth_Intermediate_3_Syllabus",
         goal="Calculate under pressure, play dynamic chess with sacrifices for the initiative, understand the main opening structures, learn from the great masters, and handle technical endgames.",
         prereq="Intermediate 2, or a rating of about 1200."),
]

def load():
    b1 = from_xlsx("/mnt/user-data/uploads/Syllabus/Beginner I/ChessDepth_Beginner_Curriculum.xlsx")
    b2 = from_xlsx("/home/claude/b2/ChessDepth_Beginner_II_Curriculum.xlsx")
    data = {"beg1": b1, "beg2": b2, "int1": (INT1_PARTS, INT1), "int2": (INT2_PARTS, INT2), "int3": (INT3_PARTS, INT3)}
    for k, (parts, s) in data.items():
        n = {"beg1": 20, "beg2": 20}.get(k, 24); assert len(s) == n, (k, len(s))
    return data
