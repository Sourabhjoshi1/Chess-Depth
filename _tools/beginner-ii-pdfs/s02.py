from b2lib import *

N, T = 2, "Counting Exchanges"
U = set()

t = Book(N, T, "theory")
t.learn([r"how to count \textbf{attackers} and \textbf{defenders} on a square;",
         r"why you should usually \textbf{capture with your cheapest piece first};",
         r"when a capture \textbf{wins} material and when it \textbf{loses} material;",
         r"how to add up a whole exchange, move by move."])
t.keywords([("Attacker", "A piece that can capture on the square."),
            ("Defender", "A piece that can recapture on the square."),
            ("Exchange", "A series of captures and recaptures on one square."),
            ("Win material", "End the exchange with more points than you gave."),
            ("Even trade", "Both sides give the same number of points.")])
t.box("Remember.", r"Piece values: pawn \textbf{1}, knight \textbf{3}, bishop \textbf{3}, rook \textbf{5}, queen \textbf{9}. In an exchange, add up what you take and subtract what you lose.")
t.newpage()

t.section("1. More Attackers Than Defenders")
A = "4k3/8/2n5/4p3/8/5N2/8/4RK2 w - - 0 1"
assert attdef(A, "e5") == (2, 1) and see(A, "e5") == 1
t.diag(A, r"The pawn on e5 is attacked \textbf{twice} (knight f3 and rook e1) and defended \textbf{once} (knight c6).\par"
       r"\textbf{1.Nxe5 Nxe5 2.Rxe5+}: White took a pawn and a knight (4 points) and lost a knight (3 points). White wins \textbf{1 point}.\par"
       r"Rule: if you have \textbf{more attackers} than the enemy has defenders, you can usually win the piece.", arrows=[("f3", "e5"), ("e1", "e5")], red=["e5"], green=["c6"])
t.section("2. Equal Numbers: Do Not Capture")
E2 = "4k3/8/2np4/4p3/8/5N2/8/4RK2 w - - 0 1"
assert attdef(E2, "e5") == (2, 2) and see(E2, "e5") <= 0
t.diag(E2, r"Now e5 has \textbf{two} attackers and \textbf{two} defenders (pawn d6 and knight c6).\par"
       r"\textbf{1.Nxe5? dxe5 2.Rxe5+ Nxe5}: White gave a knight and a rook (8 points) for two pawns (2 points). A disaster!\par"
       r"With equal numbers, the side that captures \textbf{first} usually loses the last piece.", red=["e5"], green=["d6", "c6"])
t.newpage()
t.section("3. Capture With the Cheapest Piece First")
C3 = "4k3/8/3p4/4n3/8/5N2/8/4RK2 w - - 0 1"
b = B(C3); assert attdef(C3, "e5") == (2, 1)
t.diag(C3, r"The black knight on e5 is attacked twice and defended once by the pawn on d6.\par"
       r"\textbf{1.Nxe5! dxe5 2.Rxe5+}: White wins a knight and a pawn for a knight, \textbf{+1}. Fine.\par"
       r"But \textbf{1.Rxe5? dxe5 2.Nxe5} gives a rook (5) for a knight and a pawn (4), \textbf{$-1$}.\par"
       r"Start with your \textbf{cheapest} attacker. Keep your rook and queen for last.", arrows=[("f3", "e5")], red=["e5"])
t.section("4. How to Count an Exchange")
t.items([r"Find every piece that can capture on the square, for \textbf{both} sides. Do not forget pieces behind each other, such as two rooks on one file.",
         r"Put each side's pieces in order, from the \textbf{cheapest} to the most valuable.",
         r"Play the captures in your head, one by one, and keep a running score.",
         r"Remember: either side can \textbf{stop} capturing at any time if the next capture would lose."], enum=True)
t.table("|c|l|c|", ["Move", "What happens", "Score for White"],
        [["1.Nxe5", "White takes a pawn", "+1"], ["1...Nxe5", "Black takes the knight", "+1 $-$ 3 = $-2$"], ["2.Rxe5+", "White takes the knight", "$-2$ + 3 = +1"]])
t.para(r"\small This is the exchange from Section 1. White ends \textbf{one point up}.")
t.newpage()
t.summary([r"Count attackers and defenders on the square before you capture.",
           r"More attackers than defenders: you can usually win the piece.",
           r"Equal numbers: capturing first usually loses material.",
           r"Capture with your cheapest piece first.",
           r"Add up the whole exchange, move by move, before you start it.",
           r"A piece defended by a pawn is hard to win: the pawn recaptures cheaply."],
          [r"A pawn is attacked twice and defended once. Can you win it?", r"Which piece should capture first?",
           r"You take a defended knight with your rook. How much do you lose?", r"Why is a defending pawn so strong?"],
          ["Usually yes", "The cheapest one", "5 for 3: you lose 2 points", "It recaptures and costs only 1 point"])
t.build("S02_Counting_Exchanges_Theory")

# ---------------- practice ----------------
p = Book(N, T, "practice")
p.practice_cover(["Count the Pieces", "Can You Win It?", "Cheapest Piece First", "Win Material", "Mixed Review"])
eng = flag_engine()
def ev(b): return eng.analyse(b, chess.engine.Limit(depth=14))["score"].pov(b.turn).score(mate_score=10000)
def positions(lo=600, hi=1400):
    G = set(open(USEDFILE).read().split())
    for pz in sorted(puzzles(), key=lambda q: q[3]):
        if pz[0] in U or pz[0] in G or not (lo <= pz[3] <= hi): continue
        st, sol = pz_prepare(pz)
        if st.split()[0] in SEENF or st.split()[0] in G: continue
        yield pz, st

# Day 1: count attackers/defenders on a marked square
C = []
for pz, st in positions():
    b = chess.Board(st)
    for sq, pc in b.piece_map().items():
        if pc.color == b.turn or pc.piece_type == chess.KING: continue
        a, d = len(b.attackers(b.turn, sq)), len(b.attackers(not b.turn, sq))
        if a >= 2 and d >= 1 and a + d <= 5:
            n = chess.square_name(sq); U.add(pz[0]); SEENF.add(st.split()[0]); mark(pz[0], st.split()[0])
            C.append(dict(fen=st, yellow=[n], q=rf"{S(st)} to move. Look at the {PN[pc.piece_type]} on \textbf{{{n}}}. How many {S(st)} pieces attack it? How many enemy pieces defend it?",
                          a=rf"{a} attacker{'s' if a > 1 else ''}, {d} defender{'s' if d > 1 else ''}.", lines=2))
            break
    if len(C) >= 6: break
p.day(1, "Count the Pieces", r"Count every piece that can capture on the yellow square, for both sides." + SRC, C)

# Day 2 and 3: can you win it? / cheapest first
def capture_items(n, mode):
    out = []
    for pz, st in positions(700, 1500):
        if len(out) >= n: break
        b = chess.Board(st); base = ev(b)
        for m in b.legal_moves:
            if not b.is_capture(m) or m.promotion or b.is_en_passant(m) or b.gives_check(m): continue
            sq = m.to_square; tgt = b.piece_type_at(sq); att = list(b.attackers(b.turn, sq)); dfn = list(b.attackers(not b.turn, sq))
            if not dfn or len(att) < 2: continue
            c = b.copy(); c.push(m); after = -ev(c); san = b.san(m); mv = b.piece_type_at(m.from_square)
            cheapest = min(VAL[b.piece_type_at(x)] or 100 for x in att)
            if mode == "win" and VAL[mv] == cheapest and after >= base - 50 and after >= 150 and see(st, chess.square_name(sq)) > 0:
                a = rf"\textbf{{Yes, {san}}}. {len(att)} attackers against {len(dfn)} defender{'s' if len(dfn) > 1 else ''}, so the exchange wins material."
            elif mode == "lose" and after <= base - 200 and after <= -150 and VAL[mv] > VAL[tgt]:
                a = rf"\textbf{{No.}} After {san} the {PN[tgt]} is defended, and you lose more than you win."
            elif mode == "order" and VAL[mv] > cheapest and after <= base - 150:
                better = [x for x in att if VAL[b.piece_type_at(x)] == cheapest][0]; bm = b.san(chess.Move(better, sq)) if chess.Move(better, sq) in b.legal_moves else None
                if not bm: continue
                c2 = b.copy(); c2.push_san(bm); a2 = -ev(c2)
                if a2 < base - 60: continue
                a = rf"\textbf{{{bm}}}, with the {PN[b.piece_type_at(better)]}. {san}? would lose material because the {PN[mv]} is worth more."
                san = None
            else: continue
            U.add(pz[0]); SEENF.add(st.split()[0]); mark(pz[0], st.split()[0])
            q = rf"{S(st)} to move. Can you win the {PN[tgt]} on {chess.square_name(sq)}? Yes or No, and why." if mode != "order" else rf"{S(st)} to move. You want to capture on \textbf{{{chess.square_name(sq)}}}. Which piece should take first?"
            out.append(dict(fen=st, yellow=[chess.square_name(sq)], q=q, a=a, lines=2)); break
    return out
C = capture_items(3, "win") + capture_items(3, "lose"); random.seed(2); random.shuffle(C)
p.day(2, "Can You Win It?", r"Count attackers and defenders on the yellow square. Only capture if the exchange wins." + SRC, C)
C = capture_items(6, "order")
p.day(3, "Cheapest Piece First", r"More than one piece can capture. Choose the one that wins the exchange." + SRC, C)
eng.quit()
C = [best_item(x, rf"{S(x['fen'])} to move. Win material.") for x in pick("hangingPiece", 6, rmin=800, rmax=1400, maxlen=3, need=no_mate, used=U)]
p.day(4, "Win Material", r"Find the capture or exchange that wins material. Count before you take!" + SRC, C)
C = [best_item(x, rf"{S(x['fen'])} to move. Win material.") for x in pick("capturingDefender", 6, rmin=700, rmax=1500, maxlen=3, need=no_mate, used=U)]
p.day(5, "Mixed Review", r"Sometimes you win a piece by first taking its defender." + SRC, C)
p.answer_key("Next session: mate in one, and finding every check.")
p.build("S02_Counting_Exchanges_Practice")
print("ok")
