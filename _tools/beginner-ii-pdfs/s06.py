from b2lib import *

N, T = 6, "Knight and Rook Mates"
U = set()

t = Book(N, T, "theory")
t.learn([r"the \textbf{smothered mate}, where the king is trapped by its own pieces;",
         r"\textbf{Philidor's legacy}: a queen sacrifice that forces a smothered mate;",
         r"\textbf{Anastasia's mate} and the \textbf{Arabian mate} with knight and rook;",
         r"how the knight covers squares that rooks and queens cannot."])
t.keywords([("Smothered mate", "A knight mates a king that is surrounded by its own pieces."),
            ("Philidor's legacy", "A queen check on g8 (or g1) that must be taken, followed by a knight smothered mate."),
            ("Anastasia's mate", "A knight covers the escape squares and a rook or queen mates on the edge file."),
            ("Arabian mate", "A rook mates in the corner, protected by a knight.")])
t.box("Remember.", r"The knight is the only piece that can give check \textbf{over} other pieces. A king hiding behind its own pieces is safe from rooks and bishops, but not from a knight.")
t.newpage()
t.section("1. The Smothered Mate")
SM = "6rk/6pp/8/6N1/8/8/8/6K1 w - - 0 1"; assert fastest(SM, 16) == (1, ["Nf7#"])
t.diag(SM, r"\textbf{Nf7\#}. The black king on h8 is surrounded by its own rook and pawns. It cannot move, nothing can take the knight, and you cannot block a knight check.\par"
       r"This mate happens most often in the corner, against a castled king.", arrows=[("g5", "f7")], red=["h8"])
t.section("2. Philidor's Legacy")
PL = "r6k/6pp/7N/8/8/1Q6/8/6K1 w - - 0 1"; assert fastest(PL, 18) == (2, ["Qg8+"])
t.diag(PL, r"\textbf{1.Qg8+!!} The king cannot take, because the knight on h6 guards g8. So Black must play \textbf{1...Rxg8}, and now the rook blocks the king's last square: \textbf{2.Nf7\#}, a smothered mate.\par"
       r"This idea is about 250 years old and still works in games today.", arrows=[("b3", "g8")])
t.newpage()
t.section("3. Anastasia's Mate")
AN = "8/4N1pk/8/R7/8/8/8/4K3 w - - 0 1"; assert fastest(AN, 16) == (1, ["Rh5#"])
t.diag(AN, r"\textbf{Rh5\#}. The knight on e7 covers \textbf{g8} and \textbf{g6}, the pawn on g7 blocks its own king, and the rook controls the whole h-file.\par"
       r"Look for it when the enemy king is on the edge and your knight can reach e7 (or e2).", arrows=[("a5", "h5")], green=["g8", "g6"])
t.section("4. The Arabian Mate")
AR = "7k/1R6/5N2/8/8/8/8/6K1 w - - 0 1"; assert fastest(AR, 16) == (1, ["Rh7#"])
t.diag(AR, r"\textbf{Rh7\#}. The rook checks from h7 and is protected by the knight on f6, which also covers \textbf{g8}. The rook covers g7.\par"
       r"Knight and rook make a perfect team in the corner.", arrows=[("b7", "h7")], green=["g8"])
t.newpage()
t.summary([r"A knight can check a king that is boxed in by its own pieces: the smothered mate.",
           r"Philidor's legacy: a queen check that must be captured, then a smothered mate.",
           r"Anastasia's mate: knight covers the escape squares, rook or queen mates on the edge file.",
           r"Arabian mate: rook in the corner, protected by a knight.",
           r"Knight checks cannot be blocked."],
          [r"Why can't a knight check be blocked?", r"In Philidor's legacy, why can't the king take the queen on g8?", r"Which squares does the knight cover in Anastasia's mate?"],
          ["The knight jumps over pieces", "The knight guards g8", "g8 and g6"])
t.build("S06_Knight_and_Rook_Mates_Theory")

p = Book(N, T, "practice")
p.practice_cover(["Smothered Mate", "Smothered in Two", "Knight and Rook", "Black to Move", "Mixed Review"])
C = [mate_item(x) for x in pick("smotheredMate", 6, rmin=500, rmax=1500, maxlen=1, used=U, need=lambda st, so, p: is_smothered(st, so))]
p.day(1, "Smothered Mate", r"The king is trapped by its own pieces. Find the knight mate." + SRC, C)
C = [best_item(x, rf"{S(x['fen'])} to move. Force a smothered mate.") for x in pick("smotheredMate", 6, rmin=700, rmax=1800, maxlen=5, used=U,
     need=lambda st, so, p: len(so) >= 3 and is_smothered(st, so))]
p.day(2, "Smothered in Two", r"First force the king into a corner or block its last square. Then mate with the knight." + SRC, C)
rk = lambda st, so, p: is_rook_knight(st, so) and not is_smothered(st, so)
C = [mate_item(x) for x in pick("mateIn1", 3, rmin=600, rmax=1400, maxlen=1, used=U, need=lambda st, so, p: white(st, so) and rk(st, so, p))]
C += [mate_item(x, 2) for x in pick("mateIn2", 3, rmin=700, rmax=1400, maxlen=3, used=U, need=lambda st, so, p: white(st, so) and rk(st, so, p))]
p.day(3, "Knight and Rook", r"White to move. A knight and a rook (or queen) work together." + SRC, C)
C = [mate_item(x) for x in pick("mateIn1", 3, rmin=600, rmax=1500, maxlen=1, used=U, need=lambda st, so, p: black(st, so) and rk(st, so, p))]
C += [mate_item(x, 2) for x in pick("mateIn2", 3, rmin=700, rmax=1500, maxlen=3, used=U, need=lambda st, so, p: black(st, so) and rk(st, so, p))]
p.day(4, "Black to Move", r"Black to move. Mate with knight and rook (or queen)." + SRC, C)
C = [best_item(x, rf"{S(x['fen'])} to move. Find the mate.") for x in pick("mateIn2", 6, rmin=1000, rmax=1600, maxlen=3, used=U,
     need=lambda st, so, p: (rk(st, so, p) or is_smothered(st, so)))]
p.day(5, "Mixed Review", r"Smothered, Anastasia or Arabian: find the knight mate." + SRC, C)
p.answer_key("Next session: queen and bishop mates.")
p.build("S06_Knight_and_Rook_Mates_Practice")
print("ok")
