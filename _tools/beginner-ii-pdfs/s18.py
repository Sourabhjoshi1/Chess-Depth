from b2lib import *
import gen18

N, T = 18, "Saving Lost Games"

SM = "7k/8/6K1/8/8/8/5Q2/8 w - - 0 1"
b = B(SM); c = b.copy(); c.push_san("Qf7"); assert c.is_stalemate()
assert "Qf8#" in sans(b, mates_in_one(SM))
TR, TRM, TRL = gen18.stalemate_trick(1, 5000)[0]
PP, PPM, PPL = gen18.perpetual(1, 1000)[0]

t = Book(N, T, "theory")
t.learn([r"how to avoid \textbf{stalemate} when you are winning;",
         r"how to look for a \textbf{stalemate trick} when you are losing;",
         r"what a \textbf{perpetual check} is and how to find one;",
         r"why you should \textbf{never give up} too early."])
t.keywords([("Stalemate", "The side to move has no legal move and is not in check. The game is a draw."),
            ("Perpetual check", "Checks that can go on for ever. The game is drawn by repetition."),
            ("Desperado", "A piece that is lost anyway and sells itself as dearly as possible."),
            ("Swindle", "Saving or winning a lost position with a trick.")])
t.box("Remember.", r"A draw is half a point. When you are losing, a stalemate or a perpetual check saves half a point. When you are winning, giving stalemate throws half a point away.")
t.newpage()
t.section("1. Do Not Stalemate When You Are Winning")
t.diag(SM, r"White has a queen against a bare king. \textbf{Qf7??} takes away g8, g7 and h7 without giving check: Black has no legal move, so it is \textbf{stalemate}, a draw.\par"
       r"\textbf{Qf8\#!} gives check and wins.\par"
       r"When the enemy king has only one or two squares left, always ask: \emph{after my move, does he have a legal move?}", arrows=[("f2", "f8")], red=["f7"])
t.section("2. The Stalemate Trick")
t.diag(TR, rf"Black is losing badly, but the black king has \textbf{{no legal moves}}. If Black can get rid of the rook, it is stalemate!\par"
       rf"\textbf{{{X(TRL)}}}. " + "If White takes the rook, Black has no legal move: stalemate. If White does not take it, the rook keeps attacking." + r"\par"
       r"A rook that checks again and again like this is called a \textbf{desperado}.", flip=True)
t.newpage()
t.section("3. Perpetual Check")
t.diag(PP, rf"Black is a rook down, but the white king has no shelter. \textbf{{{X(PPL)}}} and so on.\par"
       r"White cannot escape the checks, so the game is drawn by \textbf{repetition}.\par"
       r"When you are losing, look at the enemy king: can my queen check it for ever?", flip=True)
t.section("4. Do Not Resign Too Early")
t.items([r"When you are losing, look for checks, stalemate tricks and perpetual checks.",
         r"Make it hard for your opponent: keep pieces on the board and create threats.",
         r"When you are winning, stay careful: look at every check your opponent has, and every stalemate."], enum=True)
t.newpage()
t.summary([r"Stalemate is a draw: the side to move has no legal move and is not in check.",
           r"When winning, check that your move leaves the enemy king a move.",
           r"When losing with a king that cannot move, try to give away your last pieces.",
           r"Perpetual check saves lost games when the enemy king has no shelter.",
           r"Never resign while there are tricks left."],
          [r"What is stalemate?", r"Why is Qf7 in Section 1 a mistake?", r"What is a perpetual check?"],
          ["No legal move and not in check: a draw", "It is stalemate", "Checks that can go on for ever: a draw"])
t.build("S18_Saving_Lost_Games_Theory")

p = Book(N, T, "practice")
p.practice_cover(["Mate or Stalemate?", "Do Not Stalemate", "Stalemate Tricks", "Perpetual Check", "Mixed Review"])
C = []
for fen, kd in gen18.classify(6, 22000):
    C.append(dict(fen=fen, kings=True, q=r"Black to move. Is it checkmate, stalemate or neither?", a=kd.capitalize() + "."))
p.day(1, "Mate or Stalemate?", r"Look at the black king. Is it in check? Does Black have a legal move? (Composed positions.)", C)
C = []
for fen, stal, mts in gen18.kqk_stalemate_q(6, 30000):
    a = "Stalemate: " + ", ".join(stal) + "." + (r" Mate in one: \textbf{" + ", ".join(X(m) for m in mts) + "}." if mts else "")
    C.append(dict(fen=fen, q=r"White to move. Which queen move would be \textbf{stalemate}? Do not play it!", a=a, lines=2))
p.day(2, "Do Not Stalemate", r"White is winning. Find the move that would throw the win away. (Composed positions.)", C)
C = [dict(fen=f, flip=True, q=r"Black to move. Black is lost. Save the game!", a=rf"\textbf{{{X(m)}}}! Taking the rook is stalemate. {X(l)}.", lines=1) for f, m, l in gen18.stalemate_trick(6, 40000)]
p.day(3, "Stalemate Tricks", r"Black's king cannot move. Get rid of your last piece. (Composed positions, checked with Stockfish.)", C)
C = [dict(fen=f, flip=True, q=r"Black to move. Black is a rook down. Find the draw.", a=rf"\textbf{{{X(m)}}}. {X(l)}, a perpetual check.") for f, m, l in gen18.perpetual(6, 50000)]
p.day(4, "Perpetual Check", r"Black's queen can check the white king for ever. (Composed positions, checked with Stockfish.)", C)
PER = gen18.perpetual(3, 60000)
C = [dict(fen=f, flip=True, q=r"Black to move. Find the draw.", a=rf"\textbf{{{X(m)}}}. {X(l)}." + ("" if (f, m, l) in PER else " Taking the rook is stalemate.")) for f, m, l in PER + gen18.stalemate_trick(3, 70000)]
p.day(5, "Mixed Review", r"Stalemate tricks and perpetual checks. (Composed positions, checked with Stockfish.)", C)
gen18.eng.quit()
p.answer_key("Next session: playing with a plan and the clock.")
p.build("S18_Saving_Lost_Games_Practice")
print("ok")
