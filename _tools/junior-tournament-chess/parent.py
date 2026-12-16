"""Book 5: Parent Guide and Tracker (with certificate)."""
import sys
from common import *
from workbook import WEEKS

def build(paper="a4"):
    b = Book(5, "Parent Guide and Tracker", "How to help, what to expect, and a record of every week", "Parent Guide and Tracker", paper)
    b.front(toc=True)

    b.chapter("Part 1", "A Note to Parents", "You do not need to play chess well to help your child improve. You need to help them practise regularly, and to be on their side when results go up and down.")
    b.section("What is in this bundle")
    b.table("l X", ["Book", "What it is for"], [
        [r"\textbf{1. Course Book}", "Twelve weekly chapters: the ideas, with examples and a day-by-day plan."],
        [r"\textbf{2. Puzzle Workbook}", "Six puzzles a day, five days a week, matched to the chapter. 360 in total."],
        [r"\textbf{3. Tournament Handbook}", "Rules, clocks, routines and nerves, plus score sheets and review forms."],
        [r"\textbf{4. Test Papers}", "Four 45-minute tests, after weeks 3, 6, 9 and 12, with a score guide."],
        [r"\textbf{5. Parent Guide and Tracker}", "This book: how to help, a progress tracker and a certificate."]])
    b.section("Is my child ready for this course?")
    b.p("The course is written for players rated roughly 800 to 1500, or for children who know all the rules, can checkmate with a queen, and win most casual games against family members. Most children aged 7 to 16 at this level can follow it, with younger children needing more help reading the chapters.")
    b.p("If your child finds the first week's workbook very hard (below 3 out of 6 on most days), slow down: spend two weeks on each chapter. If they find it very easy, keep going: the later weeks are much harder.")
    b.section("How much time")
    b.p("About 30 to 60 minutes a day, five or six days a week, plus a few slow games each week. Short, regular practice works much better than one long session at the weekend. Each chapter ends with a day-by-day plan called \\emph{Your week}.")

    b.chapter("Part 2", "How to Help", "Small things you do every week make a big difference.")
    b.section("Do")
    b.items([r"\textbf{Make a regular time and place.} The same time each day, a real chess board, no screens nearby.",
             r"\textbf{Ask your child to explain.} ``Show me the best puzzle from today.'' Explaining an idea is one of the best ways to learn it.",
             r"\textbf{Praise effort and habits, not results.} ``You checked every capture before you moved'' is better praise than ``you won''.",
             r"\textbf{Play slow games together}, even if you are not strong. Your child must use the thinking routine against you too.",
             r"\textbf{Fill in the tracker together} at the end of each week. Children love seeing the row fill up.",
             r"\textbf{Mark the workbook together.} The answers are at the back; you do not need to understand the chess to mark it."])
    b.section("Avoid")
    b.items([r"\textbf{Comparing ratings} with other children. Every child improves at a different speed, often in sudden jumps.",
             r"\textbf{Analysing a loss straight after the game.} Wait until your child is ready, often the next day.",
             r"\textbf{Too many fast games online.} Fast games are fun but build quick, careless habits. Aim for mostly slow games.",
             r"\textbf{Helping during tests or tournament games.} The tests only work if your child does them alone."])
    b.coach(r"A useful question after any game, win or lose: \emph{``What was the most interesting moment?''} It keeps the conversation about chess, not about the result.", "From our coaches")

    b.chapter("Part 3", "Tournaments", "Tournaments are where all of this training is tested. A good first experience matters more than a good first result.")
    b.section("Choosing the first tournament")
    b.items(["A junior or beginners' section, or a section for unrated players.", "A rapid or medium time control, so the day is not too long.",
             "Close to home, so it is easy to go again.", "Read the entry information carefully: membership needed, equipment, time control, start times."])
    b.p("Book 3, Part 7, explains ratings and where to find events in the United States, the United Kingdom and Singapore.")
    b.section("On the day")
    b.items(["Arrive early and help your child find the pairings and their board.", "In most events parents cannot stay in the playing hall during games. Bring a book, and know where your child will find you.",
             "Pack water, healthy snacks and a warm layer.", "Between rounds, keep it light. A short walk, a snack and no long analysis.",
             "At the end of the day, ask what they enjoyed. The review can wait until tomorrow."])
    b.section("After a loss")
    b.p("Losses hurt, especially for children. Give your child time. When they are ready, these words help: ``That was a tough one. What was the most interesting moment?'' and ``What will you try next time?'' Avoid blaming the opponent, the clock or bad luck: every loss has a lesson, and the Game Review sheet in Book 3 helps your child find it.")
    b.section("Understanding ratings")
    b.p("A rating rises when your child scores better than expected and falls when they score worse. Juniors' ratings often rise in jumps, then stay flat for a while. A flat period does not mean your child has stopped improving. Look at the trend over six months, not after one tournament.")

    b.chapter("Part 4", "Getting More Help", "This course gives your child a solid structure. Some children also benefit from a coach.")
    b.p("A coach can watch your child's games, spot habits that a book cannot, and adjust the plan week by week. Signs that a coach could help: your child is keen and practising regularly, but their results have been flat for several months, or they are preparing for bigger events.")
    b.p("ChessDepth Academy teaches live online classes, one-to-one or in small groups, for children from about age 5 and for adults, from beginners to tournament players, with students in the United States, the United Kingdom, Singapore, India and beyond. The first 30-minute demo class is free. Details are on our website, \\textbf{www.chessdepth.in}, or write to \\textbf{info@chessdepth.in}.")

    # ---------------------------------------------------------------- tracker
    b.chapter("Part 5", "Progress Tracker", "Fill in one row at the end of each week. Keep it somewhere your child can see it.")
    rows = []
    for w in range(1, 13):
        rows.append([str(w), WEEKS[w][0], r"$\square$", r"\phantom{0}/30", r"\phantom{0}", r"\phantom{0}", "" if w % 3 else r"\phantom{0}/20"])
    b.add(r"{\renewcommand{\arraystretch}{1.55}")
    b.table("c l c c c c c", ["Week", "Theme", "Chapter read", "Workbook", "Slow games", "Games reviewed", "Test"], rows)
    b.add(r"}")
    b.sub("Workbook scores at a glance")
    b.p("Shade one box for each point in the workbook total for that week (out of 30). Watch the bars grow.")
    # bar chart grid
    grid = []
    for w in range(1, 13):
        grid.append(r"\sffamily\scriptsize W%d & " % w + " & ".join([""] * 30) + r"\\ \hline")
    b.add(r"{\setlength{\tabcolsep}{0pt}\renewcommand{\arraystretch}{1.3}\noindent\begin{tabular}{|p{0.9cm}|" + "p{0.47cm}|" * 30 + r"}\hline" + "".join(grid)
          + r"\multicolumn{1}{c}{} & " + " & ".join(r"\multicolumn{1}{c}{\sffamily\tiny %s}" % (str(i) if i % 5 == 0 else "") for i in range(1, 31)) + r"\end{tabular}}")
    b.sub("Goals")
    b.p("Write two or three goals for the next three months. Good goals are ones your child controls, such as ``play two slow games every week'' or ``use the blunder check every move''.")
    b.add(r"\foreach \i in {1,2,3}{\noindent{\sffamily\bfseries\color{brass}\i}\enspace\textcolor{black!35}{\rule{0.95\linewidth}{0.4pt}}\par\vspace{14pt}}")

    b.newpage()
    b.sub("Rating log")
    b.add(r"{\noindent\begin{tabularx}{\linewidth}{|p{2.4cm}|X|p{2.4cm}|p{2.4cm}|}\hline\rowcolor{ink}" + " & ".join(r"\textcolor{white}{\sffamily\bfseries\scriptsize %s}" % h for h in ["Date", "Rating list (national or FIDE)", "Rating", "Change"]) + r"\\ \hline "
          + "".join(r"\rule{0pt}{18pt} & & & \\ \hline " for _ in range(12)) + r"\end{tabularx}}")
    b.sub("Notes from coaches and parents")
    b.add(r"\foreach \i in {1,...,10}{\noindent\textcolor{black!35}{\rule{\linewidth}{0.4pt}}\par\vspace{12pt}}")

    # ---------------------------------------------------------------- certificate (landscape page)
    b.add(r"\clearpage\markboth{Certificate}{Certificate}\phantomsection\addcontentsline{toc}{section}{Certificate of completion}")
    b.add(r"""\newgeometry{margin=0cm}\thispagestyle{empty}
\begin{tikzpicture}[remember picture,overlay]
\fill[white] (current page.south west) rectangle (current page.north east);
\draw[ink,line width=10pt] ($(current page.south west)+(1,1)$) rectangle ($(current page.north east)+(-1,-1)$);
\draw[brass,line width=1.2pt] ($(current page.south west)+(1.55,1.55)$) rectangle ($(current page.north east)+(-1.55,-1.55)$);
\node[anchor=north] at ($(current page.north)+(0,-4.2)$) {\sffamily\bfseries\small\color{brass}CHESSDEPTH ACADEMY};
\node[anchor=north] at ($(current page.north)+(0,-5.0)$) {\fontsize{38}{44}\selectfont\color{ink}Certificate of Completion};
\node[anchor=north] at ($(current page.north)+(0,-7.4)$) {\large\itshape\color{ink2}This certifies that};
\draw[black!45] ($(current page.north)+(-6,-10.4)$) -- ($(current page.north)+(6,-10.4)$);
\node[anchor=north,text width=14cm,align=center] at ($(current page.north)+(0,-11.0)$) {\large\itshape\color{ink2}has completed all twelve weeks of};
\node[anchor=north] at ($(current page.north)+(0,-12.3)$) {\fontsize{26}{30}\selectfont\color{ink}Junior Tournament Chess};
\node[anchor=north] at ($(current page.north)+(0,-13.8)$) {\color{black!70}The 12-Week Course for Young Tournament Players};
\node[anchor=north,text width=14cm,align=center] at ($(current page.north)+(0,-15.4)$) {\small\color{black!70}360 puzzles solved \quad\textbullet\quad four tests completed \quad\textbullet\quad ready for the tournament hall};
\node[anchor=center,opacity=0.95] at ($(current page.center)+(0,-5.0)$) {\includegraphics[width=3.2cm]{KNIGHT}};
\draw[black!45] ($(current page.south west)+(3.5,5.2)$) -- ++(5.5,0);
\node[anchor=north] at ($(current page.south west)+(6.25,5.0)$) {\sffamily\scriptsize\color{black!60}Date};
\draw[black!45] ($(current page.south east)+(-9,5.2)$) -- ++(5.5,0);
\node[anchor=north] at ($(current page.south east)+(-6.25,5.0)$) {\sffamily\scriptsize\color{black!60}Coach or parent};
\node[anchor=south] at ($(current page.south)+(0,2.2)$) {\sffamily\scriptsize\color{black!50}www.chessdepth.in};
\end{tikzpicture}
\null\restoregeometry""".replace("KNIGHT", _knight_light()))
    return b.build("JTC-5-Parent-Guide-and-Tracker")

def _knight_light():
    import os, chess, chess.svg, cairosvg
    p = DIAG + "/cert-knight.pdf"
    if not os.path.exists(p):
        svg = chess.svg.piece(chess.Piece.from_symbol("N"), size=400)
        svg = (svg.replace("fill:#ffffff", "fill:#F4ECDD").replace("stroke:#000000", "stroke:#B08A4E").replace("fill:#000000", "fill:#B08A4E")
                  .replace('stroke="#000"', 'stroke="#B08A4E"'))
        cairosvg.svg2pdf(bytestring=svg.encode(), write_to=p)
    return p

if __name__ == "__main__":
    print(build(sys.argv[1] if len(sys.argv) > 1 else "a4"))
