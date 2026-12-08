from b2lib import *

N, T = 19, "Playing With a Plan and the Clock"
U = set()

t = Book(N, T, "theory", short="Plan and Clock")
t.learn([r"to ask \textbf{``What does my opponent want?''} before every move;",
         r"to \textbf{trade pieces} when you are ahead in material;",
         r"to choose a simple \textbf{plan} in the middlegame;",
         r"to use your \textbf{clock} sensibly in a 15+10 game."])
t.keywords([("Threat", "A move your opponent wants to play next, which would hurt you."),
            ("Prophylaxis", "Stopping your opponent's plan before it happens."),
            ("Simplify", "Trade pieces to reach an easy, winning endgame."),
            ("Increment", "Extra seconds added to your clock after every move, such as +10.")])
t.box("Remember.", r"Your opponent also has ideas. Before you play \emph{your} plan, spend a few seconds on \emph{his}.")
t.newpage()
t.section("1. What Does My Opponent Want?")
DM = pick("defensiveMove", 1, rmin=600, rmax=1200, maxlen=3, used=U, need=lambda st, so, p: white(st, so))[0]
fen, sol = DM["fen"], DM["sol"]
t.diag(fen, rf"White to move. Black has a dangerous threat. Before looking for an attack, White must stop it: \textbf{{1.{X(sol[0])}!}} is the only good move." + (rf" The game went {line_text(fen, sol)}." if len(sol) > 1 else "") + r"\par"
       r"After every move of your opponent, ask: \emph{What does this move attack? What does he want to play next?}" + r" \textit{(From a real game.)}")
t.section("2. When You Are Ahead, Trade Pieces")
t.items([r"If you are a piece up, offer \textbf{trades}, especially of queens. Fewer pieces mean fewer tricks for your opponent.",
         r"Trade \textbf{pieces}, not pawns: your pawns can later become new queens.",
         r"If you are behind, do the opposite: avoid trades and keep the game complicated."])
t.newpage()
t.section("3. A Simple Middlegame Plan")
t.items([r"\textbf{Improve your worst piece.} Which piece does nothing? Find it a better square.",
         r"\textbf{Rooks to open files.} Put a rook where there are no pawns.",
         r"\textbf{Attack a weakness.} A loose pawn, a weak square or a weak king.",
         r"\textbf{Keep your king safe.} Do not push the pawns in front of your castled king without a reason."], enum=True)
t.section("4. Using the Clock in a 15+10 Game")
t.table("|l|X|", ["Phase", "How to use your time"],
        [["Opening", "Play the moves you know quickly. Save time for later."],
         ["Middlegame", "Take more time at critical moments: when there are checks, captures or a big decision."],
         ["Endgame", "Use the increment. Make sure every move is safe, even when you are short of time."],
         ["Always", "If you have found a good move, look for a better one, but do not think for more than a few minutes on one move."]])
t.newpage()
t.summary([r"After every move, ask what your opponent wants.",
           r"Stop dangerous threats before you start your own plan.",
           r"When ahead, trade pieces, especially queens.",
           r"Improve your worst piece and put rooks on open files.",
           r"Play known moves fast and save time for critical moments."],
          [r"What question should you ask after every move of your opponent?", r"You are a knight up. Should you trade queens?", r"When should you take more time?"],
          ["What does my opponent want?", "Yes: fewer pieces, fewer tricks", "At critical moments: checks, captures, big decisions"])
t.build("S19_Plan_and_Clock_Theory")

p = Book(N, T, "practice", short="Plan and Clock")
p.practice_cover(["Stop the Threat: White", "Stop the Threat: Black", "Trade When Ahead", "Quiet Moves", "Quick-Fire Review"])
di = lambda x: best_item(x, rf"{S(x['fen'])} to move. Your opponent has a threat. Find the only good move.")
C = [di(x) for x in pick("defensiveMove", 6, rmin=600, rmax=1400, maxlen=3, used=U, need=white)]
p.day(1, "Stop the Threat: White", r"First find your opponent's threat. Then stop it." + SRC, C)
C = [di(x) for x in pick("defensiveMove", 6, rmin=600, rmax=1500, maxlen=3, used=U, need=black)]
p.day(2, "Stop the Threat: Black", r"Black to move. Find the threat and the defence." + SRC, C)
# trade when ahead: composed from real positions, checked with Stockfish
eng = flag_engine()
def ev(b, d=14): return eng.analyse(b, chess.engine.Limit(depth=d))["score"].pov(b.turn)
C = []
G = set(open(USEDFILE).read().split())
for pz in sorted(puzzles(), key=lambda q: q[3]):
    if len(C) >= 6: break
    if pz[0] in G or not (700 <= pz[3] <= 2000): continue
    st, sol = pz_prepare(pz)
    b = chess.Board(st); solver = b.turn
    for s_ in sol: b.push_san(s_)
    if b.is_game_over(): continue
    if b.turn != solver:
        r = eng.analyse(b, chess.engine.Limit(depth=10))
        if "pv" not in r or not r["pv"]: continue
        b.push(r["pv"][0])
    if b.is_game_over() or b.is_check() or b.turn != solver: continue
    if len(b.pieces(chess.QUEEN, True)) != 1 or len(b.pieces(chess.QUEEN, False)) != 1: continue
    w, k = material(b.fen()); me = w - k if b.turn else k - w
    if me < 3: continue
    oq = list(b.pieces(chess.QUEEN, not b.turn))[0]
    trades = []
    for m in b.legal_moves:
        if b.piece_type_at(m.from_square) != chess.QUEEN: continue
        c = b.copy(); c.push(m)
        if m.to_square == oq and c.is_attacked_by(not b.turn, m.to_square):
            trades.append(m)
        elif oq in c.attackers(not b.turn, m.to_square) and c.is_attacked_by(b.turn, m.to_square):
            trades.append(m)
    if not trades: continue
    base = ev(b); good = []
    for m in trades:
        c = b.copy(); c.push(m); v = -ev(c).score(mate_score=10000)
        if v >= 300 and v >= base.score(mate_score=10000) - 120: good.append(b.san(m))
    if len(good) == 1:
        f = b.fen(); mark(pz[0], f.split()[0])
        C.append(dict(fen=f, q=rf"{S(f)} to move. You are {me} points ahead. Find the move that trades (or offers a trade of) queens.", a=rf"\textbf{{{X(good[0])}}}. With the queens off, the extra material wins easily."))
eng.quit()
assert len(C) == 6, len(C)
p.day(3, "Trade When Ahead", r"You are ahead in material. Make the game simple. (Positions after real puzzles, checked with Stockfish.)", C)
C = [best_item(x, rf"{S(x['fen'])} to move. Find the quiet move.") for x in pick("quietMove", 6, rmin=700, rmax=1700, maxlen=3, used=U)]
p.day(4, "Quiet Moves", r"The best move is not a check or a capture." + SRC, C)
C = [mate_item(x) for x in pick("mateIn1", 2, rmin=1000, rmax=1500, maxlen=1, used=U)]
C += [best_item(x, rf"{S(x['fen'])} to move. Win material.") for x in pick("hangingPiece", 2, rmin=1000, rmax=1600, maxlen=3, used=U, need=no_mate)]
C += [best_item(x, rf"{S(x['fen'])} to move. Find the double attack.") for x in pick("fork", 2, rmin=1000, rmax=1500, maxlen=3, used=U, need=no_mate)]
p.day(5, "Quick-Fire Review", r"Give yourself 30 seconds for each problem, like in a real game." + SRC, C)
p.answer_key("Next session: graduation, final test and arena.")
p.build("S19_Plan_and_Clock_Practice")
print("ok")
