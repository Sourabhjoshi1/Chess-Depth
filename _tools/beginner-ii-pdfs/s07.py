from b2lib import *

N, T = 7, "Queen and Bishop Mates"
U = set()

t = Book(N, T, "theory")
t.learn([r"how a \textbf{queen and bishop battery} gives mate;",
         r"the classic \textbf{Qxh7\#} mate against a castled king;",
         r"\textbf{Boden's mate} with two bishops;",
         r"why \textbf{f7} and \textbf{f2} are the weakest squares at the start of the game."])
t.keywords([("Battery", "Two pieces lined up on the same line, such as a queen in front of a bishop."),
            ("Long diagonal", "The diagonal a1--h8 or h1--a8, the longest on the board."),
            ("Boden's mate", "Two bishops on crossing diagonals mate a king boxed in by its own pieces."),
            ("Weak square", "A square that is hard for the defender to protect, such as f7 at the start.")])
t.box("Remember.", r"A queen next to the enemy king is mate if it is \textbf{protected} and the king has no escape. The bishop is the queen's favourite helper, because it supports her from far away.")
t.newpage()
t.section("1. The Queen and Bishop Battery")
QB = "6k1/5p1p/6pQ/8/8/8/1B6/6K1 w - - 0 1"; assert fastest(QB, 16) == (1, ["Qg7#"])
t.diag(QB, r"\textbf{Qg7\#}. The bishop on b2 supports the queen along the long diagonal, so the king cannot take her. The queen covers f8 and h8.\par"
       r"Whenever the enemy has played ...g6, the dark squares f6, g7 and h6 near his king can become weak.", arrows=[("h6", "g7"), ("b2", "g7")])
t.section("2. Qxh7\#: the Most Common Mate")
H7 = "5rk1/5ppp/8/7Q/8/3B4/5PPP/6K1 w - - 0 1"; assert fastest(H7, 16) == (1, ["Qxh7#"])
t.diag(H7, r"\textbf{Qxh7\#}. The bishop on d3 points at h7, and the queen arrives with support. The rook on f8 blocks the king's escape square.\par"
       r"Remember the picture: \textbf{bishop on d3, queen on h5 (or h7)} against a castled king with no knight on f6.", arrows=[("h5", "h7"), ("d3", "h7")])
t.newpage()
t.section("3. Boden's Mate")
BD = "2kr4/p2n4/2p5/8/5B2/8/8/4KB2 w - - 0 1"; assert fastest(BD, 16) == (1, ["Ba6#"])
t.diag(BD, r"\textbf{Ba6\#}. The bishop on a6 checks through b7. The bishop on f4 covers \textbf{b8} and \textbf{c7}. The black rook and knight block d8 and d7.\par"
       r"This mate often happens when a king has castled queenside and the b7 pawn has gone.", arrows=[("f1", "a6")], green=["b8", "c7"])
t.section("4. The Weak f7 and f2 Squares")
t.para(r"At the start of the game, \textbf{f7} is defended only by the black king (and \textbf{f2} only by the white king). That is why so many early attacks hit f7: Scholar's mate, the Fried Liver attack and Légal's trap.")
t.items([r"A bishop on \textbf{c4} and a queen or knight joining the attack on f7 is a classic danger signal.",
         r"Defend f7 by developing your pieces, castling and, if needed, playing ...e6 or ...Qe7.",
         r"With Black, the same ideas work against \textbf{f2}: a bishop on c5 and a queen or knight on the way."])
t.newpage()
t.summary([r"Queen and bishop on the same line make a battery.",
           r"Qg7\# with a bishop on the long diagonal punishes a weak g7 square.",
           r"Qxh7\# with a bishop on d3 is the most common mate against a castled king.",
           r"Boden's mate uses two bishops on crossing diagonals.",
           r"f7 and f2 are the weakest squares at the start of the game."],
          [r"What is a battery?", r"In Section 2, which piece supports the queen on h7?", r"Why is f7 weak at the start of the game?"],
          ["Two pieces lined up on the same line", "The bishop on d3", "Only the king defends it"])
t.build("S07_Queen_and_Bishop_Mates_Theory")

p = Book(N, T, "practice")
p.practice_cover(["Queen and Bishop", "Mate in Two", "Bishop Mates", "Attack f7 and f2", "Black to Move"])
qb = lambda st, so, p: is_queen_bishop(st, so)
C = [mate_item(x) for x in pick("mateIn1", 6, rmin=600, rmax=1300, maxlen=1, used=U, need=lambda st, so, p: white(st, so) and qb(st, so, p))]
p.day(1, "Queen and Bishop", r"The queen gives mate, supported by a bishop." + SRC, C)
C = [mate_item(x, 2) for x in pick("mateIn2", 6, rmin=700, rmax=1400, maxlen=3, used=U, need=lambda st, so, p: white(st, so) and qb(st, so, p))]
p.day(2, "Mate in Two", r"Bring the queen next to the king with a bishop behind her." + SRC, C)
bm = lambda st, so, p: (mate_shape(st, so) or {}).get("checkers") == [chess.BISHOP]
C = [mate_item(x) for x in pick("mateIn1", 4, rmin=600, rmax=1500, maxlen=1, used=U, need=bm)]
C += [mate_item(x, 2) for x in pick("mateIn2", 2, rmin=700, rmax=1500, maxlen=3, used=U, need=bm)]
p.day(3, "Bishop Mates", r"A bishop gives the final check." + SRC, C)
def f7(st, so, p):
    b = final_board(st, so); m = chess.Board(st).parse_san(so[0])
    return chess.square_name(m.to_square) in ("f7", "f2") or any(chess.square_name(s) in ("f7", "f2") for s in b.checkers())
C = [best_item(x, rf"{S(x['fen'])} to move. Mate in {'one' if len(x['sol']) == 1 else 'two'}, using the weak square.") for x in pick("mateIn2", 3, rmin=600, rmax=1500, maxlen=3, used=U, need=f7)]
C += [best_item(x, rf"{S(x['fen'])} to move. Mate in {'one' if len(x['sol']) == 1 else 'two'}, using the weak square.") for x in pick("mateIn1", 3, rmin=600, rmax=1300, maxlen=1, used=U, need=f7)]
p.day(4, "Attack f7 and f2", r"The f7 and f2 squares are weak. Find the mate there." + SRC, C)
C = [mate_item(x) for x in pick("mateIn1", 3, rmin=700, rmax=1400, maxlen=1, used=U, need=lambda st, so, p: black(st, so) and qb(st, so, p))]
C += [mate_item(x, 2) for x in pick("mateIn2", 3, rmin=800, rmax=1500, maxlen=3, used=U, need=lambda st, so, p: black(st, so) and qb(st, so, p))]
p.day(5, "Black to Move", r"Black to move. Queen and bishop work together." + SRC, C)
p.answer_key("Next session: double attacks everywhere.")
p.build("S07_Queen_and_Bishop_Mates_Practice")
print("ok")
