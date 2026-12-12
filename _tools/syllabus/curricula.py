"""ChessDepth Academy course plans: Beginner I, Beginner II, Intermediate 1-3, Advanced 1-3."""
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

# ---------------- Advanced 1 (1400-1600) ----------------
ADV1_PARTS = [
    ("A: Calculation training", "A calculation routine, quiet moves inside combinations, visualisation to five moves, judging the final position", "1-4"),
    ("B: Attack and defence", "Double bishop sacrifices, attacking the fianchettoed king, mating nets with minor pieces, defensive technique", "5-8"),
    ("C: A tournament repertoire", "Building a repertoire file, Ruy Lopez structures with White, Nimzo- and Queen's Indian ideas with Black, plus a checkpoint", "9-12"),
    ("D: Pawn structures II", "Hanging pawns, the Stonewall, French pawn chains and King's Indian structures", "13-16"),
    ("E: Positional play", "Improving the worst piece, the principle of two weaknesses, space and the Hedgehog, positional pawn sacrifices", "17-20"),
    ("F: Endgames", "The bishop and knight mate, the trébuchet and breakthroughs, the Vančura defence, final test", "21-24"),
]
ADV1 = P(ADV1_PARTS, [
    ("A", "Level check and a calculation routine", "A short test on Intermediate 3; forcing moves first, candidate moves for both sides, and a final check of the end position before you play", "Builds on Intermediate 3 S1"),
    ("A", "Quiet moves inside combinations", "Finding the quiet move in the middle of a combination; threats that are stronger than checks", "Builds on Intermediate 3 S2"),
    ("A", "Visualisation to five moves", "Holding the board in your head for five moves, blindfold exercises, seeing where every piece will stand", "Uses the free blindfold workbooks"),
    ("A", "Judging the final position", "Stopping a line at the right moment and evaluating it: material, king safety, activity and pawn structure", "New skill"),
    ("B", "The double bishop sacrifice", "Lasker's double bishop sacrifice on h7 and g7, and when the attack has enough pieces to follow up", "Builds on Intermediate 2 S5"),
    ("B", "Attacking the fianchettoed king", "Pushing the h-pawn, trading the fianchetto bishop with Qd2 and Bh6, opening the h-file", "New theme"),
    ("B", "Mating nets with minor pieces", "Anastasia's, Boden's, the Arabian and Greco mates inside real attacking games", "Builds on Beginner II mating patterns"),
    ("B", "Defensive technique", "Trading the strongest attacker, giving back material at the right moment, finding the quiet defensive move", "Builds on Intermediate 3 S8"),
    ("C", "Building your repertoire file", "Choosing openings that fit your style, organising your lines in a study file, learning plans and model games, not only moves", "New skill"),
    ("C", "White: Ruy Lopez structures", "The Closed Ruy Lopez: the strong centre with c3 and d4, the Nbd2-f1-g3 manoeuvre, play on both wings", "Builds on Intermediate 2 S9"),
    ("C", "Black against 1.d4: Nimzo-Indian and Queen's Indian ideas", "Fighting for e4, the bishop pair against doubled c-pawns, ...b6 and ...Bb7 set-ups", "New repertoire"),
    ("C", "Mid-course arena and checkpoint", "Coached classical games with the new repertoire, plus a 30-problem test on sessions 1 to 11", "Checkpoint test"),
    ("D", "Hanging pawns", "Pawns on c and d with no neighbours: when they are strong, when they are weak, the d5 and c5 advances", "Builds on Intermediate 3 S9"),
    ("D", "The Stonewall structure", "Outposts on e4 and e5, the bad light-squared bishop, kingside attacks with f4-f5 or ...g5", "New structure"),
    ("D", "French structures: attacking the pawn chain", "Attacking the base of the chain, the ...c5 and ...f6 breaks, good and bad bishops in the French", "New structure"),
    ("D", "King's Indian structures", "The closed centre, pawn storms on opposite wings, the ...f5 and c5 breaks and when to play them", "New structure"),
    ("E", "Improving your worst piece", "Finding the worst piece and moving it to a better square, slow manoeuvres when nothing is happening", "Builds on Intermediate 1 S13"),
    ("E", "The principle of two weaknesses", "Creating a second weakness, switching from one wing to the other, stretching the defence", "New theme"),
    ("E", "Space and the Hedgehog", "Playing with more space, and the Hedgehog for Black: waiting moves and the ...b5 and ...d5 breaks", "Builds on Intermediate 2 S20"),
    ("E", "Positional pawn sacrifices", "Giving a pawn for open files, a passive opponent and long-term pressure", "Builds on Intermediate 3 S6"),
    ("F", "The bishop and knight checkmate", "Driving the king to the right corner with the W-manoeuvre of the knight", "New technique"),
    ("F", "Pawn endgames: trébuchet and breakthroughs", "Mutual zugzwang, the trébuchet, pawn breakthroughs and races with queening checks", "Builds on Intermediate 2 S21"),
    ("F", "Rook endgames: the Vančura defence and rook against pawns", "Defending against a rook's pawn with the Vančura position; rook against two connected pawns", "Builds on Intermediate 3 S21"),
    ("F", "Graduation: final test and arena", "A 30-problem final test, coached classical games, personal review and a roadmap to Advanced 2", "Final test"),
])

# ---------------- Advanced 2 (1600-1800) ----------------
ADV2_PARTS = [
    ("A: Advanced calculation", "Kotov's tree of analysis, defensive resources, the opponent's best reply, practical decisions", "1-4"),
    ("B: Dynamics and imbalances", "Material imbalances, positional exchange sacrifices, piece sacrifices in the centre, the initiative", "5-8"),
    ("C: Repertoire expansion", "The Catalan as a second weapon, Benoni and Benko structures, Najdorf and Scheveningen structures, plus a checkpoint", "9-12"),
    ("D: Strategy II", "Pawn levers, restriction and domination, exchanges in depth, colour complexes", "13-16"),
    ("E: Thinking like a master", "Annotating your own games, Botvinnik and Smyslov, Fischer and Kasparov, practical play in worse positions", "17-20"),
    ("F: Endgames II", "Rook endgames with pawns on one side, bishop against knight, queen against rook, final test", "21-24"),
]
ADV2 = P(ADV2_PARTS, [
    ("A", "Level check and Kotov's tree of analysis", "A short test on Advanced 1; calculating a tree of candidate moves once, without going back and forth", "Builds on Advanced 1 S1"),
    ("A", "Defensive resources in calculation", "Stalemate tricks, perpetual check and fortress ideas that save lost positions, for both sides", "Builds on Intermediate 3 S3"),
    ("A", "The opponent's best reply", "Blind spots in calculation: backward moves, long moves, quiet replies and in-between moves", "New skill"),
    ("A", "Practical decisions and the clock", "When to calculate and when to trust your intuition, time budgets for classical games", "New skill"),
    ("B", "Material imbalances", "Rook against two minor pieces, queen against two rooks, three pieces against a queen", "New theme"),
    ("B", "Positional exchange sacrifices", "Giving the exchange for squares, a strong knight or a ruined pawn structure, in the style of Petrosian", "Builds on Intermediate 3 S5"),
    ("B", "Piece sacrifices in the centre", "Typical sacrifices on d5, e6 and f5 that open lines against a king in the centre", "Builds on Intermediate 1 S17"),
    ("B", "The initiative", "Keeping the initiative with threats and tempo moves, and how to take it away from your opponent", "Builds on Intermediate 3 S6"),
    ("C", "White: the Catalan as a second weapon", "The fianchettoed bishop against b7, pressure on the queenside, typical pawn sacrifices on c4", "New repertoire"),
    ("C", "Benoni and Benko structures", "Plans for both sides: the e5 break, the queenside majority, pressure on the a- and b-files", "New structure"),
    ("C", "Najdorf and Scheveningen structures", "The small centre with ...d6 and ...e6, the ...d5 and ...b5 breaks, attacks with g4 and f4", "Builds on Intermediate 3 S11"),
    ("C", "Mid-course arena and checkpoint", "Coached classical games with the expanded repertoire, plus a 30-problem test on sessions 1 to 11", "Checkpoint test"),
    ("D", "Pawn levers", "When and how to open the position with a pawn break, and preparing the lever first", "New theme"),
    ("D", "Restriction and domination", "Taking squares from enemy pieces, dominating a knight, the good knight against the bad bishop", "Builds on Intermediate 2 S14"),
    ("D", "Exchanges in depth", "Trading defenders, keeping the right minor piece, exchanging into a favourable structure", "Builds on Intermediate 1 S16"),
    ("D", "Colour complexes", "Weak light or dark squares around the king and in the centre, and the bishop that controls them", "Builds on Intermediate 2 S15"),
    ("E", "Annotating your own games", "A method for analysing your games: your thoughts first, then the engine, then a list of lessons", "New skill"),
    ("E", "Botvinnik and Smyslov: plans and harmony", "Long-term planning, preparation and smooth piece play from two World Champions", "Master games"),
    ("E", "Fischer and Kasparov: energy and preparation", "Clear opening plans, dynamic piece play and relentless pressure", "Master games"),
    ("E", "Practical play in worse positions", "Creating problems for a stronger opponent, swindles, and holding on when the evaluation is bad", "New theme"),
    ("F", "Rook endgames with pawns on one side", "Four against three and three against two on one side, the checking distance, defending actively", "Builds on Advanced 1 S23"),
    ("F", "Bishop against knight", "Pawns on both wings, the good bishop against the knight, the knight against a bad bishop", "Builds on Intermediate 2 S23"),
    ("F", "Queen against rook", "Winning with the queen against a rook, the Philidor position for the stronger side", "New technique"),
    ("F", "Graduation: final test and arena", "A 30-problem final test, coached classical games, personal review and a roadmap to Advanced 3", "Final test"),
])

# ---------------- Advanced 3 (1800-2000) ----------------
ADV3_PARTS = [
    ("A: Calculation for experts", "Deep calculation, famous endgame studies, zugzwang in the middlegame, calculating in time trouble", "1-4"),
    ("B: Modern dynamics", "Hypermodern play, pawn storms in modern openings, long-term sacrifices, defending the worst positions", "5-8"),
    ("C: Professional preparation", "Preparing for an opponent, using engines well, closing repertoire gaps, plus a checkpoint", "9-12"),
    ("D: Expert strategy", "Static and dynamic advantages, the Maroczy bind, activity against structure, choosing the right endgame", "13-16"),
    ("E: Lessons from World Champions", "Carlsen, Kramnik and Anand, Gukesh and Sindarov, and training like a professional", "17-20"),
    ("F: Endgame mastery", "Rook endgames in depth, complex pawn endgames, rook against minor pieces, final test", "21-24"),
]
ADV3 = P(ADV3_PARTS, [
    ("A", "Level check and deep calculation", "A short test on Advanced 2; calculating six to eight half-moves accurately and checking the final position", "Builds on Advanced 2 S1"),
    ("A", "Endgame studies for calculation", "The Saavedra, Réti and other famous studies: underpromotion, hidden resources and precise move orders", "New theme"),
    ("A", "Zugzwang and quiet moves in the middlegame", "Positions where the best move is a waiting move, and how to recognise them", "Builds on Advanced 1 S22"),
    ("A", "Calculation in time trouble", "Practical shortcuts, safe moves and simple decisions when the clock is low", "Builds on Advanced 2 S4"),
    ("B", "Hypermodern play", "Controlling the centre from a distance with pieces, then attacking the opponent's centre", "New theme"),
    ("B", "Pawn storms in modern openings", "Early h4-h5 and g4 ideas in closed positions, and how to meet them", "Builds on Advanced 1 S6"),
    ("B", "Long-term sacrifices and compensation", "Sacrifices for development, the initiative and king safety, and how to judge the compensation", "Builds on Advanced 2 S6 to S8"),
    ("B", "Defending the worst positions", "Building fortresses in the middlegame, finding counterplay and making the opponent prove it", "Builds on Advanced 2 S20"),
    ("C", "Preparing for an opponent", "Using databases to scout an opponent, choosing the type of position, preparing a surprise", "New skill"),
    ("C", "Using engines well", "Analysing with an engine without copying it, checking your preparation, understanding the moves you prepare", "New skill"),
    ("C", "Closing repertoire gaps", "Sidelines, move-order tricks and a surprise weapon for each colour", "Builds on Advanced 1 S9"),
    ("C", "Mid-course arena and checkpoint", "Coached classical games with full preparation, plus a 30-problem test on sessions 1 to 11", "Checkpoint test"),
    ("D", "Static and dynamic advantages", "Long-term pluses (structure, the better minor piece) against short-term ones (development, initiative), and choosing the right plan", "Builds on Intermediate 2 S17"),
    ("D", "The Maroczy bind", "Playing with the c4 and e4 bind, and Black's plans against it with ...b5, ...d5 and piece play", "Builds on Advanced 1 S19"),
    ("D", "Activity against structure", "When to accept weak pawns for active pieces, and when structure matters more", "New theme"),
    ("D", "Choosing the right endgame", "Which pieces to keep and which to trade before the endgame, with examples from top games", "Builds on Intermediate 3 S15"),
    ("E", "Carlsen: squeezing small advantages", "Playing on in equal positions, small improvements and pressure until the opponent cracks", "Master games"),
    ("E", "Kramnik and Anand: preparation and precision", "Deep opening preparation, solid structures and accurate calculation in critical games", "Master games"),
    ("E", "Gukesh and Sindarov: lessons from World Championship 2026", "Attack, defence and nerves in the 2026 match, using ChessDepth's game reports", "Uses chessdepth.in blog reports"),
    ("E", "Training like a professional", "A weekly training plan, tournament routine, physical and mental preparation", "New skill"),
    ("F", "Rook endgames in depth", "Lucena and Philidor with the f- and h-pawns, the short side defence, rook and two pawns against rook", "Builds on Advanced 2 S21"),
    ("F", "Complex pawn endgames", "Distant opposition, corresponding squares and breakthroughs with many pawns", "Builds on Advanced 1 S22"),
    ("F", "Rook against minor pieces", "Rook against bishop and rook against knight, the right and wrong corner, drawing methods", "New technique"),
    ("F", "Graduation: final test and arena", "A 30-problem final test, coached classical games, personal review and a roadmap to Elite", "Final test"),
])

COURSES = [
    dict(key="beg1", name="Beginner I", short="Beginner", band="0 to 600", n=20,
         folder="Beginner I", file="ChessDepth_Beginner_I_Syllabus",
         goal="Learn every rule of chess, the basic checkmates, the first tactics and a simple opening, and play a full game with a plan.",
         prereq="None. For complete beginners and children who know a few moves."),
    dict(key="beg2", name="Beginner II", short="Beginner II", band="600 to 800", n=20,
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
    dict(key="adv1", name="Advanced 1", short="Advanced 1", band="1400 to 1600", n=24,
         folder="Advanced 1", file="ChessDepth_Advanced_1_Syllabus",
         goal="Turn tactical strength into tournament results: calculate long lines accurately, attack and defend with a plan, build a tournament repertoire, understand the main pawn structures and win the key technical endgames.",
         prereq="Intermediate 3, or a rating of about 1400."),
    dict(key="adv2", name="Advanced 2", short="Advanced 2", band="1600 to 1800", n=24,
         folder="Advanced 2", file="ChessDepth_Advanced_2_Syllabus",
         goal="Play like a strong tournament player: handle material imbalances and the initiative, use pawn levers and restriction, add a second opening weapon, analyse your own games like a master, and master more complex endgames.",
         prereq="Advanced 1, or a rating of about 1600."),
    dict(key="adv3", name="Advanced 3", short="Advanced 3", band="1800 to 2000", n=24,
         folder="Advanced 3", file="ChessDepth_Advanced_3_Syllabus",
         goal="Prepare for strong tournaments: calculate deeply and decide well under the clock, prepare for opponents with databases and engines, apply expert strategy, learn from World Champions and master technical endgames.",
         prereq="Advanced 2, or a rating of about 1800."),
]

def load():
    b1 = from_xlsx("/mnt/user-data/uploads/Syllabus/Beginner I/ChessDepth_Beginner_Curriculum.xlsx")
    b2 = from_xlsx("/home/claude/b2/ChessDepth_Beginner_II_Curriculum.xlsx")
    data = {"beg1": b1, "beg2": b2, "int1": (INT1_PARTS, INT1), "int2": (INT2_PARTS, INT2), "int3": (INT3_PARTS, INT3), "adv1": (ADV1_PARTS, ADV1), "adv2": (ADV2_PARTS, ADV2), "adv3": (ADV3_PARTS, ADV3)}
    for k, (parts, s) in data.items():
        n = {"beg1": 20, "beg2": 20}.get(k, 24); assert len(s) == n, (k, len(s))
    return data
