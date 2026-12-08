from b2lib import *

N, T = 8, "Double Attacks Everywhere"
U = set()

t = Book(N, T, "theory", short="Double Attacks")
t.learn([r"that \textbf{every} piece can make a double attack, not only the knight;",
         r"how a \textbf{check} can also attack a loose piece;",
         r"the \textbf{fork trick} in the opening;",
         r"how to spot double attacks for both sides."])
t.keywords([("Double attack", "One move that creates two threats at once."),
            ("Fork trick", "Giving up a piece in the opening and winning it back at once with a pawn fork."),
            ("Loose piece", "A piece that no other piece defends."),
            ("Check plus attack", "A check that also attacks another piece. The opponent must answer the check first.")])
t.box("Remember.", r"In Beginner I you learnt forks with the knight, pawn and queen. Now look for double attacks with \textbf{every} piece, and especially \textbf{checks} that attack something else at the same time.")
t.newpage()
t.section("1. Check Plus Attack")
QC = "4k3/8/8/6r1/8/Q7/3K4/8 w - - 0 1"
assert sorted(targets(QC, "Qe3+")) == sorted([(chess.ROOK, "g5"), (chess.KING, "e8")]) and not B(pos("Qe3+", QC)).is_attacked_by(chess.BLACK, chess.E3)
t.diag(QC, r"\textbf{Qe3+!} checks the king along the e-file and attacks the rook on g5 along the diagonal.\par"
       r"Black must answer the check, and then \textbf{Qxg5} wins the rook.\par"
       r"When the enemy king is exposed, look for a check that \textbf{also} hits a loose piece.", arrows=[("a3", "e3")], red=["e8", "g5"])
t.section("2. The Fork Trick")
FT = pos("e4 e5 Nf3 Nc6 Bc4 Nf6 Nc3 Nxe4 Nxe4")
assert sorted(targets(FT, "d5")) == sorted([(chess.BISHOP, "c4"), (chess.KNIGHT, "e4")])
t.diag(FT, r"After \textbf{1.e4 e5 2.Nf3 Nc6 3.Bc4 Nf6 4.Nc3 Nxe4!} \textbf{5.Nxe4}, Black seems to have lost a knight. But \textbf{5...d5!} forks the bishop on c4 and the knight on e4.\par"
       r"After \textbf{6.Bd3 dxe4 7.Bxe4} the material is equal again, and Black has a nice centre.\par"
       r"A pawn fork can win back a piece you gave up a move earlier.", arrows=[("d7", "d5")], red=["c4", "e4"], flip=True)
t.newpage()
t.section("3. Every Piece Can Fork")
t.table("|l|X|", ["Piece", "How it double-attacks"],
        [[r"\textbf{Knight}", "Jumps into the middle of two pieces. Hard to see, and the attacked pieces cannot hit back."],
         [r"\textbf{Pawn}", "Attacks two pieces diagonally. Costs only 1 point if it is taken."],
         [r"\textbf{Bishop}", "Attacks along two diagonals, often a check plus a loose piece."],
         [r"\textbf{Rook}", "Attacks along a rank and a file, often two loose pieces on the same rank."],
         [r"\textbf{Queen}", "Eight directions: the queen finds double attacks most often of all."],
         [r"\textbf{King}", "In the endgame the king can attack two loose pieces or pawns."]])
t.section("4. How to Find Double Attacks")
t.items([r"Find the enemy pieces that are \textbf{loose}, and the enemy \textbf{king}.",
         r"For each of your pieces, ask: is there a square that attacks \textbf{two} of these targets?",
         r"Check that the square is safe, or that the gain is worth it.",
         r"Do the same for your opponent. If he has a double attack, defend before it happens."], enum=True)
t.newpage()
t.summary([r"A double attack makes two threats with one move.",
           r"Every piece can double-attack, the queen most often.",
           r"A check that also attacks a piece usually wins that piece.",
           r"The fork trick uses a pawn fork to win back a piece.",
           r"Loose pieces and an exposed king are the best targets."],
          [r"In Section 1, why can't Black save the rook?", r"What is the fork trick?", r"Which piece makes double attacks most often?"],
          ["Black must answer the check first", "Give a piece, then win it back with a pawn fork", "The queen"])
t.build("S08_Double_Attacks_Everywhere_Theory")

p = Book(N, T, "practice", short="Double Attacks")
p.practice_cover(["Queen Double Attacks", "Check Plus Attack", "Pawn Forks", "Bishop and Rook Forks", "Black to Move"])
def fi(x):
    fen, sol = x["fen"], x["sol"]; ts = targets(fen, sol[0])
    return dict(fen=fen, q=rf"{S(fen)} to move. Find the double attack.",
                a=rf"\textbf{{{X(sol[0])}}} attacks {tlist(ts)}." + (rf" {line_text(fen, sol)}." if len(sol) > 1 else ""))
dbl = lambda pc: (lambda st, so, p: mover(st, so[0]) == pc and len(targets(st, so[0])) >= 2 and no_mate(st, so) and "=" not in so[0])
C = [fi(x) for x in pick("fork", 6, rmin=600, rmax=1300, maxlen=3, used=U, need=dbl(chess.QUEEN))]
p.day(1, "Queen Double Attacks", r"Find a queen move that attacks two things at once." + SRC, C)
C = [fi(x) for x in pick("fork", 6, rmin=600, rmax=1400, maxlen=3, used=U,
     need=lambda st, so, p: "+" in so[0] and mover(st, so[0]) not in (chess.KNIGHT,) and len(targets(st, so[0])) >= 2 and no_mate(st, so))]
p.day(2, "Check Plus Attack", r"Give check and attack a loose piece at the same time." + SRC, C)
C = [fi(x) for x in pick("fork", 6, rmin=600, rmax=1600, maxlen=3, used=U, need=dbl(chess.PAWN))]
p.day(3, "Pawn Forks", r"A pawn attacks two pieces at once." + SRC, C)
C = [fi(x) for x in pick("fork", 6, rmin=700, rmax=1600, maxlen=3, used=U,
     need=lambda st, so, p: mover(st, so[0]) in (chess.BISHOP, chess.ROOK, chess.KING) and len(targets(st, so[0])) >= 2 and no_mate(st, so))]
p.day(4, "Bishop and Rook Forks", r"Bishops, rooks and even kings can fork." + SRC, C)
C = [fi(x) for x in pick("fork", 6, rmin=800, rmax=1500, maxlen=3, used=U,
     need=lambda st, so, p: black(st, so) and mover(st, so[0]) != chess.KNIGHT and len(targets(st, so[0])) >= 2 and no_mate(st, so))]
p.day(5, "Black to Move", r"Black to move. Find the double attack." + SRC, C)
p.answer_key("Next session: winning pinned pieces.")
p.build("S08_Double_Attacks_Everywhere_Practice")
print("ok")
