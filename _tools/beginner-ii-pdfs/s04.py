from b2lib import *

N, T = 4, "Mate in Two"
U = set()

def replies(fen, san):
    b = B(fen); b.push_san(san); return [b.san(m) for m in b.legal_moves]

t = Book(N, T, "theory")
t.learn([r"how to look \textbf{two moves} ahead;",
         r"why you should try \textbf{forcing moves} first: checks, captures and threats;",
         r"how a \textbf{sacrifice} can open the way to mate;",
         r"how a \textbf{quiet move} can create two threats at once."])
t.keywords([("Forcing move", "A move that leaves the opponent few choices: a check, a capture or a big threat."),
            ("Sacrifice", "Giving away material on purpose to get something bigger, such as mate."),
            ("Quiet move", "A move that is not a check or a capture, but creates a threat that cannot be stopped."),
            ("Only move", "The single legal (or sensible) reply your opponent has.")])
t.box("Remember.", r"In a mate in two, after your first move, \textbf{every} reply of your opponent must lose to mate. Check them all!")
t.newpage()

t.section("1. Check, Then Mate")
CK = None
for x in pick("mateIn2", 1, rmin=600, rmax=1000, maxlen=3, used=U,
              need=lambda st, so, p: white(st, so) and "+" in so[0] and len(replies(st, so[0])) == 1 and mover(st, so[0]) == chess.QUEEN and "x" in so[0]):
    CK = x
assert CK
fen, sol = CK["fen"], CK["sol"]
t.diag(fen, rf"White to move. The queen \textbf{{sacrifices}} herself with check: \textbf{{1.{X(sol[0])}}}. Black has only one reply, \textbf{{1...{X(sol[1])}}}, and then \textbf{{2.{X(sol[2])}}} is mate.\par"
       r"A queen sacrifice looks crazy, but if every reply leads to mate, material does not matter." + r" \textit{(From a real game.)}")
t.section("2. Start With Checks")
t.para(r"When you look for a mate in two, try your moves in this order:")
t.items([r"\textbf{Checks.} The opponent must answer, so you can count all his replies.",
         r"\textbf{Captures.} Especially captures of defenders near the king.",
         r"\textbf{Threats.} A move that threatens mate on the next move."], enum=True)
t.para(r"For each candidate, write down every reply and make sure you have a mate against each one.")
t.newpage()
t.section("3. The Quiet Move")
Q = "6k1/6pp/8/8/8/8/1Q4PP/4R1K1 w - - 0 1"
assert fastest(Q, 18) == (2, ["Re7"])
t.diag(Q, r"White to move. There is no check that mates. But \textbf{1.Re7!} is a quiet move with \textbf{two} threats: \textbf{Qxg7\#} (the rook protects the queen) and \textbf{Qb8\#} (the rook covers the 7th rank).\par"
       r"Black cannot stop both. For example \textbf{1...h6 2.Qxg7\#}, or \textbf{1...g6 2.Qb8\#}.",
       arrows=[("e1", "e7")], red=["g7", "b8"])
t.section("4. Check Every Reply")
t.para(r"The most common mistake in a mate in two is to look only at the reply you \emph{hope} your opponent plays. After 1.Re7 above, Black has six legal moves: Kh8, Kf8, h6, h5, g6 and g5. White has a mate against \textbf{each} of them. Only then is it a real mate in two.")
t.newpage()
t.summary([r"Look for checks first, then captures, then threats.",
           r"After your first move, write down every reply.",
           r"You need a mate against every reply.",
           r"A sacrifice is fine if every reply leads to mate.",
           r"A quiet move with two threats can be a mate in two."],
          [r"Which moves do you look at first?", r"What is a quiet move?", r"In Section 3, what does White threaten after 1.Re7?"],
          ["Checks, then captures, then threats", "Not a check or capture, but it threatens mate", "Qxg7\# and Qb8\#"])
t.build("S04_Mate_in_Two_Theory")

p = Book(N, T, "practice")
p.practice_cover(["Check, Then Mate", "Queen Sacrifices", "Black to Move", "Rooks and Queens", "Mixed Review"])
m2 = lambda x: mate_item(x, 2)
C = [m2(x) for x in pick("mateIn2", 6, rmin=600, rmax=1000, maxlen=3, used=U, need=lambda st, so, p: white(st, so) and "+" in so[0])]
p.day(1, "Check, Then Mate", r"Start with a check. Then find the mate." + SRC, C)
C = [m2(x) for x in pick("mateIn2", 6, rmin=700, rmax=1300, maxlen=3, used=U, need=lambda st, so, p: "sacrifice" in p[4].split() and mover(st, so[0]) == chess.QUEEN)]
p.day(2, "Queen Sacrifices", r"Give up the queen to force mate." + SRC, C)
C = [m2(x) for x in pick("mateIn2", 6, rmin=700, rmax=1200, maxlen=3, used=U, need=black)]
p.day(3, "Black to Move", r"Black to move and mate in two." + SRC, C)
C = [m2(x) for x in pick("mateIn2", 6, rmin=800, rmax=1300, maxlen=3, used=U,
                         need=lambda st, so, p: mover(st, so[0]) in (chess.ROOK, chess.QUEEN) and final_board(st, so).piece_type_at(final_board(st, so).checkers().pop()) == chess.ROOK)]
p.day(4, "Rooks and Queens", r"The heavy pieces work together." + SRC, C)
C = [m2(x) for x in pick("mateIn2", 6, rmin=900, rmax=1400, maxlen=3, used=U, need=lambda st, so, p: mover(st, so[0]) in (chess.KNIGHT, chess.BISHOP) or "+" not in so[0])]
p.day(5, "Mixed Review", r"The first move is not always a queen check. Look at every piece." + SRC, C)
p.answer_key("Next session: the back rank.")
p.build("S04_Mate_in_Two_Practice")
print("ok")
