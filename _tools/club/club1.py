"""ChessDepth Club Pack 1 (January 2027): Removing the Defender. 100 puzzles in four levels + a themed lesson."""
import sys
sys.path.insert(0, "/home/claude/adv"); sys.path.insert(0, "/home/claude/jtc")
import gen, chess
import jtc
from jtc import Book
from cdb2 import line_text
OUT = "/home/claude/wcc/out"; jtc.OUT = OUT; jtc.SERIES = "ChessDepth Club"
LEVELS = [("Level 1", "Rated about 800 to 1200", 800, 1200, 5), ("Level 2", "Rated about 1200 to 1600", 1200, 1600, 7),
          ("Level 3", "Rated about 1600 to 2000", 1600, 2000, 9), ("Level 4", "Rated about 2000 and above", 2000, 2400, 11)]
THEMES = [("capturingDefender", 13), ("deflection", 12)]
def X(s): return s.replace("O-O-O", "0-0-0").replace("O-O", "0-0")
def tomove(fen): return "White to move" if " w " in fen else "Black to move"

class CBook(Book):
    def front(self):
        self.add(r"""\thispagestyle{empty}
\begin{tikzpicture}[remember picture,overlay]
\fill[ink] (current page.south west) rectangle (current page.north east);
\node[anchor=south east,opacity=0.9] at ($(current page.south east)+(-1.4,4.0)$) {\includegraphics[width=9cm]{KNIGHT}};
\fill[brass] ($(current page.north west)+(2.2,-3.0)$) rectangle ++(1.6,0.08);
\node[anchor=north west,text width=15cm,align=left,text=brass] at ($(current page.north west)+(2.2,-3.4)$) {\sffamily\bfseries\small CHESSDEPTH CLUB \quad\textbar\quad PACK 1 \quad\textbar\quad JANUARY 2027};
\node[anchor=north west,text width=16.5cm,align=left,text=white] at ($(current page.north west)+(2.15,-4.3)$) {\fontsize{40}{44}\selectfont Removing\\[-2pt] the Defender};
\node[anchor=north west,text width=14.5cm,align=left,text=white!85!brass] at ($(current page.north west)+(2.2,-7.9)$) {\fontsize{17}{21}\selectfont\itshape A themed lesson and 100 puzzles in four levels};
\node[anchor=south west,text width=12cm,align=left,text=white!70] at ($(current page.south west)+(2.2,2.2)$) {\sffamily\small Lesson \quad\textbullet\quad 100 puzzles \quad\textbullet\quad Full answers};
\node[anchor=south west,text=white] at ($(current page.south west)+(2.2,1.2)$) {\sffamily\scriptsize www.chessdepth.in};
\end{tikzpicture}
\null\newpage""".replace("KNIGHT", jtc._knight()))
        self.add(r"""\thispagestyle{empty}\null\vfill{\small\textbf{ChessDepth Club} \\ Pack 1, January 2027: Removing the Defender \\[14pt]
\copyright\ 2027 ChessDepth Academy. All rights reserved. For members' personal use; coaches may print copies for students in their own class. Please do not share the file online. \\[6pt]
Every position comes from a real game and every line has been checked move by move. \\[10pt]
\textbf{ChessDepth Academy} \\ www.chessdepth.in \quad info@chessdepth.in}\newpage
{\renewcommand{\contentsname}{\sffamily\bfseries\color{ink}Contents}\tableofcontents}\thispagestyle{plain}\newpage""")

B = CBook(0, "Removing the Defender", "", "Pack 1: Removing the Defender")
B.front()
B.chapter("Lesson", "Removing the Defender", "When a piece is defended only once, the defender is the target.", mark="Lesson")
B.p(r"Many tactics start with one question: \emph{what is protecting that piece or square?} If the answer is a single piece, you can often win by getting rid of it. This idea is called \textbf{removing the defender}, and it comes in three forms.")
B.items([r"\textbf{Capture the defender.} Take the piece that guards the target, even if the trade looks equal or costs material. Then take the target.",
         r"\textbf{Deflect the defender.} Attack it, or offer it something, so it has to leave its post. A check or a capture that the defender must answer is the strongest way.",
         r"\textbf{Overload the defender.} If one piece guards two things, attack one of them; when it defends that, the other falls."], enum=True)
B.coach(r"Before every move, look at the opponent's important pieces and squares (the king's escape squares, a back rank, a loose piece) and ask which of your opponent's pieces is doing the defending. If one piece does two jobs, it is overloaded.", title="The defender question")
LES = gen.pick2("CLUB1-lesson", "capturingDefender", 2, 1000, 1500, 5)
for i, x in enumerate(LES):
    B.example(x["fen"], r"{\sffamily\bfseries\small\color{brass}EXAMPLE %d}\par Find the defender first. The solution: \textbf{%s}. %s" % (i + 1, X(line_text(x["fen"], x["sol"])), gen.outcome_text(x)), caption=tomove(x["fen"]), flip=(" b " in x["fen"]))
LES2 = gen.pick2("CLUB1-lesson-defl", "deflection", 1, 1100, 1600, 5)
x = LES2[0]
B.example(x["fen"], r"{\sffamily\bfseries\small\color{brass}EXAMPLE 3: DEFLECTION}\par Force the defender away with a move it must answer. The solution: \textbf{%s}. %s" % (X(line_text(x["fen"], x["sol"])), gen.outcome_text(x)), caption=tomove(x["fen"]), flip=(" b " in x["fen"]))
B.keypoints([r"Ask what is defending the target.", r"Capture, deflect or overload that defender.", r"Forcing moves (checks and captures) are the best way to deflect.", r"Check your own pieces: which of them are defending two things?"])
ANS = []; start = 1
for name, band, lo, hi, ml in LEVELS:
    B.chapter(name, "Puzzles " + band.lower().replace("rated about ", "").replace(" and above", "+"), band + ". Twenty-five puzzles on removing the defender and deflection. Write the full line before you check the answer.", mark=name)
    P = []
    for th, k in THEMES:
        P += gen.pick2(f"CLUB1-{name}-{th}", th, k, lo, hi, ml)
    probs = [dict(fen=x["fen"], q=tomove(x["fen"]) + ". Find the best move.", flip=(" b " in x["fen"])) for x in P]
    B.grid(probs, cols=3, lines=1, start=start)
    for x in P:
        ANS.append(r"\textbf{%s}. %s" % (X(line_text(x["fen"], x["sol"])), gen.outcome_text(x)))
    start += len(P)
B.chapter("Answers", "Answers", "Full solutions to all 100 puzzles.", mark="Answers")
B.add(r"\begin{multicols}{2}\small\begin{enumerate}[label={\sffamily\bfseries\color{brass}\arabic*},leftmargin=1.8em,itemsep=2pt]" + "".join(r"\item " + a for a in ANS) + r"\end{enumerate}\end{multicols}")
print(B.build("ChessDepth-Club-Pack-01-Removing-the-Defender"), len(ANS))
gen.done()
