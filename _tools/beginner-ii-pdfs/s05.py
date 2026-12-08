from b2lib import *

N, T = 5, "The Back Rank"
U = set()

t = Book(N, T, "theory")
t.learn([r"how the \textbf{back-rank mate} works;",
         r"how to make \textbf{luft} (an escape square) for your own king;",
         r"how to \textbf{deflect} or \textbf{overload} the pieces that guard the back rank;",
         r"how rooks and queens work together on the back rank."])
t.keywords([("Back rank", "Your first rank (White) or eighth rank (Black), where the castled king lives."),
            ("Back-rank mate", "A rook or queen mates the king on its back rank, because its own pawns block the escape."),
            ("Luft", "A German word for air: a pawn move that gives your king an escape square."),
            ("Overloaded piece", "A defender with two jobs. It cannot do both.")])
t.box("Remember.", r"Three pawns in front of a castled king keep it safe, but they also \textbf{lock it in}. If no piece guards the back rank, one check can be mate.")
t.newpage()
t.section("1. The Basic Back-Rank Mate")
A = "6k1/5ppp/8/8/8/8/5PPP/4R1K1 w - - 0 1"
assert sans(B(A), mates_in_one(A)) == ["Re8#"]
t.diag(A, r"\textbf{Re8\#}. The black king cannot move to f7, g7 or h7 because its own pawns are there, and the rook covers f8 and h8.\par"
       r"Notice that White's king has the same problem! A black rook on e1 would mate White too.", arrows=[("e1", "e8")])
t.section("2. Luft: Give Your King Air")
L = "6k1/5pp1/7p/8/8/8/5PPP/4R1K1 w - - 0 1"
assert mates_in_one(L) == []
t.diag(L, r"Here Black has played \textbf{...h6} earlier. Now \textbf{Re8+} is only a check: the king walks to \textbf{h7}.\par"
       r"A quiet move like h3 (or ...h6) in the middlegame, when you have a free moment, can save your whole game.", green=["h7"], arrows=[("e1", "e8")])
t.newpage()
t.section("3. Deflect the Defender")
DF = pick("backRankMate", 1, rmin=700, rmax=1300, maxlen=3, used=U,
          need=lambda st, so, p: white(st, so) and ("deflection" in p[4].split() or "sacrifice" in p[4].split()) and len(so) == 3)[0]
fen, sol = DF["fen"], DF["sol"]
t.diag(fen, rf"White to move. One black piece guards the back rank. \textbf{{1.{X(sol[0])}}} forces it away (or captures it): after \textbf{{1...{X(sol[1])}}}, \textbf{{2.{X(sol[2])}}} is mate.\par"
       r"When only \textbf{one} piece guards the back rank, look for a way to pull it away: a sacrifice, a capture or a check." + r" \textit{(From a real game.)}")
t.section("4. How to Defend")
t.items([r"Make \textbf{luft} in time: h3 or g3 for White, ...h6 or ...g6 for Black.",
         r"Keep a \textbf{rook} or the queen on the back rank until the king is safe.",
         r"Before you move a back-rank defender, ask: \emph{is there a check on my back rank now?}",
         r"Count the attackers and defenders of the back rank, just like in an exchange."], enum=True)
t.newpage()
t.summary([r"A king behind three unmoved pawns can be mated on its back rank.",
           r"The rook or queen mates along the rank; the pawns block the escape.",
           r"Luft (h3, g3, ...h6, ...g6) gives the king an escape square.",
           r"If only one piece guards the back rank, try to deflect it.",
           r"Check your own back rank before every move."],
          [r"What is luft?", r"Why can't the king escape in a back-rank mate?", r"What is an overloaded piece?"],
          ["A pawn move that gives the king an escape square", "Its own pawns block the squares in front", "A defender with two jobs at once"])
t.build("S05_The_Back_Rank_Theory")

p = Book(N, T, "practice")
p.practice_cover(["Back-Rank Mate in One", "Black to Move", "Mate in Two", "Remove the Guard", "Mixed Review"])
br1 = lambda st, so, p: is_back_rank(st, so)
C = [mate_item(x) for x in pick("backRankMate", 6, rmin=600, rmax=1100, maxlen=1, used=U, need=lambda st, so, p: white(st, so) and br1(st, so, p))]
p.day(1, "Back-Rank Mate in One", r"White to move. Mate on the back rank." + SRC, C)
C = [mate_item(x) for x in pick("backRankMate", 6, rmin=600, rmax=1200, maxlen=1, used=U, need=lambda st, so, p: black(st, so) and br1(st, so, p))]
p.day(2, "Black to Move", r"Black to move. Mate on White's back rank." + SRC, C)
C = [mate_item(x, 2) for x in pick("backRankMate", 6, rmin=700, rmax=1300, maxlen=3, used=U, need=lambda st, so, p: len(so) == 3 and br1(st, so, p))]
p.day(3, "Mate in Two", r"Force the mate in two moves. Look for checks and captures on the back rank." + SRC, C)
C = [mate_item(x) for x in pick("backRankMate", 6, rmin=800, rmax=1500, maxlen=3, used=U,
                                need=lambda st, so, p: ("deflection" in p[4].split() or "attraction" in p[4].split() or "sacrifice" in p[4].split()) and br1(st, so, p))]
p.day(4, "Remove the Guard", r"A piece guards the back rank. Deflect it, capture it or sacrifice to break through." + SRC, C)
C = [best_item(x) for x in pick("backRankMate", 6, rmin=900, rmax=1500, maxlen=5, used=U, need=lambda st, so, p: br1(st, so, p))]
p.day(5, "Mixed Review", r"Find the back-rank combination. Some take three moves." + SRC, C)
p.answer_key("Next session: knight and rook mates.")
p.build("S05_The_Back_Rank_Practice")
print("ok")
