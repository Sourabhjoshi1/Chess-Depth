"""Book 2: Puzzle Workbook (360 positions) and Book 4: Test Papers."""
import sys, json
from common import *

WEEKS = {
 1: ("Safety First", "Checks, captures, threats: take what is free and look for mate.", "Use the full routine on every position, even the easy ones."),
 2: ("Forks", "One move that attacks two things at once.", "Look at knight jumps first. Forks with check are the strongest."),
 3: ("Pins and Skewers", "Two enemy pieces on one line.", "Look along every line from your bishops, rooks and queen."),
 4: ("Discovered Attacks", "Move one piece to uncover an attack by another.", "Find your pieces that are lined up, then move the front one with a threat."),
 5: ("Remove the Defender", "Capture, chase or distract the piece that guards the target.", "Ask why each enemy piece is safe. Then take away the reason."),
 6: ("Checkmate Patterns", "Back-rank mates, smothered mates and mates in two.", "Count the king's escape squares before you look for the mate."),
 7: ("Opening Traps", "Punish opponents who break the opening rules.", "These positions come from the first moves of real games. Look for loose pieces and an exposed king."),
 8: ("Attacking the King", "Bring more attackers than defenders. Sacrifice to open lines.", "Calculate every sacrifice to the end. Be sure you get more back."),
 9: ("Passed Pawns and Promotion", "Turn a passed pawn into a queen.", "Look for deflections and clearing moves near the queening square."),
 10: ("Endgame Technique", "Kings, pawns and few pieces: every tempo counts.", "Count moves carefully, and bring your king into the game."),
 11: ("Rook Endgames", "Active rooks, checks from behind and endgame mates.", "Look for checks along ranks and files, and keep your rook active."),
 12: ("Tournament Mix", "Defence, in-between moves and mixed positions, as in a real game.", "No hints this week. Use the full routine: checks, captures, threats, blunder check."),
}

def wb_intro():
    rows = []
    for w in range(1, 13):
        rows.append([str(w), WEEKS[w][0]] + [r"\phantom{00}/6"] * 5 + [r"\phantom{00}/30"])
    return rows

def workbook(paper="a4"):
    b = Book(2, "Puzzle Workbook", "360 positions from real games, six a day for twelve weeks", "Puzzle Workbook", paper)
    b.front(toc=True)
    b.add(r"\markboth{How to use this workbook}{How to use this workbook}\phantomsection\addcontentsline{toc}{section}{How to use this workbook}")
    b.add(r"{\fontsize{26}{30}\selectfont\color{ink}How to use this workbook}\par\vspace{6pt}{\color{brass}\rule{1.4cm}{1.5pt}}\par\vspace{8pt}")
    b.p("Each week of the course has five days of puzzles, six puzzles a day. Every position comes from a real game, and each one has been checked move by move so that it has one clear best solution.")
    b.items([r"Do one day at a time, after you have read that week's chapter in the Course Book.",
             r"\textbf{Solve without moving the pieces.} Look at the board, find the answer in your head, then write the first move and the main line on the answer line.",
             r"Write the move in notation, for example \textbf{Nf6+} or \textbf{Qxh7\#}. If you can, add your opponent's best reply and your next move.",
             r"Give yourself a time limit: about 3 minutes a puzzle on days 1 to 3, and 4 minutes on days 4 and 5.",
             r"Check your answers in the key at the back. Score one point for the correct first move with the right idea.",
             r"Get one wrong? Set it up on a board and play through the answer. Understanding why matters more than the score."])
    b.coach(r"Days get harder through the week, so a lower score on Day 5 is normal. A score of 4 out of 6 or more on most days means you are ready for the next week.")
    b.sub("Your scores")
    b.table("c l c c c c c c", ["Week", "Theme", "Day 1", "Day 2", "Day 3", "Day 4", "Day 5", "Total"], wb_intro())
    allans = []
    for w in range(1, 13):
        _, _, days = split(w)
        title, idea, tip = WEEKS[w]
        b.add(r"\clearpage\markboth{Week %d: %s}{Week %d: %s}\phantomsection\addcontentsline{toc}{section}{Week %d: %s}" % (w, title, w, title, w, title))
        for d, probs in enumerate(days, 1):
            if d > 1: b.newpage()
            if d == 1:
                b.add(r"""\begin{tcolorbox}[enhanced,colback=ink,colframe=ink,arc=3pt,left=14pt,right=14pt,top=10pt,bottom=10pt]
{\sffamily\bfseries\small\color{brass}WEEK %d}\par\vspace{2pt}{\fontsize{22}{26}\selectfont\color{white}%s}\par\vspace{4pt}{\color{white!80}\itshape %s}\par\vspace{6pt}{\sffamily\footnotesize\color{brass}TIP\enspace}{\small\color{white}%s}
\end{tcolorbox}""" % (w, title, idea, tip))
            b.add(r"""\noindent{\sffamily\bfseries\large\color{ink}Day %d}\hfill{\sffamily\small Date \rule{2.4cm}{0.4pt}\quad Time \rule{1.4cm}{0.4pt}\quad Score \rule{1cm}{0.4pt}\,/\,6}\par\vspace{-2pt}{\color{brass}\rule{\linewidth}{0.8pt}}\par\vspace{6pt}""" % d)
            b.grid([dict(fen=x["fen"], q=q_for(x)) for x in probs], cols=3, lines=2)
            allans.append((w, d, probs))
    b.add(r"\clearpage\markboth{Answers}{Answers}\phantomsection\addcontentsline{toc}{section}{Answers}")
    b.add(r"{\fontsize{26}{30}\selectfont\color{ink}Answers}\par\vspace{6pt}{\color{brass}\rule{1.4cm}{1.5pt}}\par\vspace{6pt}")
    b.add(r"{\small Each answer shows the key move in bold, then the main line and what it wins.}\par\vspace{4pt}")
    b.add(r"\begin{multicols}{2}\footnotesize\raggedright")
    for w, d, probs in allans:
        head = (r"\textbf{\sffamily\small\color{ink}Week %d: %s}\par" % (w, WEEKS[w][0])) if d == 1 else ""
        b.add(head + r"{\sffamily\bfseries\color{brass}Day %d}\par\vspace{-3pt}\begin{enumerate}[leftmargin=1.3em,itemsep=0pt,topsep=1pt]" % d + "".join(r"\item " + answer(x) for x in probs) + r"\end{enumerate}\vspace{3pt}")
    b.add(r"\end{multicols}")
    return b.build("JTC-2-Puzzle-Workbook")

# ------------------------------------------------------------------ tests
REVIEW = {"hangingPiece": 1, "mateIn1": 1, "fork": 2, "pin": 3, "skewer": 3, "discoveredAttack": 4, "capturingDefender": 5, "deflection": 5,
          "backRankMate": 6, "mateIn2": 6, "opening": 7, "kingsideAttack": 8, "sacrifice": 8, "advancedPawn": 9, "promotion": 9,
          "endgame": 10, "rookEndgame": 11, "intermezzo": 12, "defensiveMove": 12}
THEME = {"hangingPiece": "free piece", "mateIn1": "mate in one", "fork": "fork", "pin": "pin", "skewer": "skewer", "discoveredAttack": "discovered attack",
         "capturingDefender": "remove the defender", "deflection": "deflection", "backRankMate": "back-rank mate", "mateIn2": "mate in two",
         "opening": "opening trap", "kingsideAttack": "attack on the king", "sacrifice": "sacrifice", "advancedPawn": "passed pawn", "promotion": "promotion",
         "endgame": "endgame technique", "rookEndgame": "rook endgame", "intermezzo": "in-between move", "defensiveMove": "defence"}
TESTS = {1: ("Weeks 1 to 3", "Safety, forks, pins and skewers"), 2: ("Weeks 4 to 6", "Discovered attacks, removing the defender and mates"),
         3: ("Weeks 7 to 9", "Openings, attacks and passed pawns"), 4: ("Weeks 10 to 12, plus review", "Endgames, defence and a final mix")}

def tests(paper="a4"):
    b = Book(4, "Test Papers", "Four tests with answers, score guides and review advice", "Test Papers", paper)
    b.front(toc=True)
    b.add(r"\markboth{How to take the tests}{How to take the tests}\phantomsection\addcontentsline{toc}{section}{How to take the tests}")
    b.add(r"{\fontsize{26}{30}\selectfont\color{ink}How to take the tests}\par\vspace{6pt}{\color{brass}\rule{1.4cm}{1.5pt}}\par\vspace{8pt}")
    b.p("There are four tests, one after every three weeks of the course. Each test has 20 positions from real games that you have not seen before. Treat it like a tournament: quiet room, no help, and a clock.")
    b.items([r"\textbf{Time:} 45 minutes for 20 positions. Use a timer or a chess clock.",
             r"\textbf{No moving pieces.} Solve in your head, as in a game.",
             r"\textbf{Write the first move and the main line} for each position.",
             r"\textbf{Marking:} 1 point for the correct first move with the right idea. Total out of 20.",
             r"Mark the test with the answers at the end of it, then read the score guide."])
    b.sub("Score guide")
    b.table("l X", ["Score", "What it means"], [
        ["17 to 20", r"\textbf{Excellent.} You have mastered these weeks. Go straight on to the next part of the course."],
        ["13 to 16", r"\textbf{Good.} Look at the questions you missed. Each answer tells you which week to review; read that chapter's key points again."],
        ["9 to 12", r"\textbf{Getting there.} Repeat the workbook days for the weeks you missed most, then continue."],
        ["0 to 8", r"\textbf{Slow down.} Repeat the last three weeks before moving on. Solving the same positions again is good training."]])
    b.coach("Tests are a check, not a judgement. Professional players get puzzles wrong every day. What matters is that you learn from each one.")
    b.sub("Your results")
    b.table("l l c c", ["Test", "Covers", "Date", "Score"], [["Test %d" % t, TESTS[t][0], r"\rule{2.4cm}{0.4pt}", r"\phantom{00}/20"] for t in range(1, 5)])
    for t in range(1, 5):
        P = json.load(open(f"{ROOT}/pools/test{t}.json"))
        # interleave themes so the paper mixes tactics, easier positions first
        tops = []
        for x in P:
            if x["topic"] not in tops: tops.append(x["topic"])
        by = {k: sorted([x for x in P if x["topic"] == k], key=lambda x: x["rating"]) for k in tops}
        P = sorted(P, key=lambda x: (by[x["topic"]].index(x), x["rating"]))
        cov, what = TESTS[t]
        b.add(r"\clearpage\markboth{Test %d}{Test %d}\phantomsection\addcontentsline{toc}{section}{Test %d: %s}" % (t, t, t, cov))
        b.add(r"""\begin{tcolorbox}[enhanced,colback=ink,colframe=ink,arc=3pt,left=14pt,right=14pt,top=10pt,bottom=10pt]
{\sffamily\bfseries\small\color{brass}TEST %d \textbar\ %s}\par\vspace{2pt}{\fontsize{22}{26}\selectfont\color{white}%s}\par\vspace{6pt}
{\sffamily\small\color{white}Name \rule{3.6cm}{0.4pt}\quad Date \rule{2cm}{0.4pt}\quad Start \rule{1.2cm}{0.4pt}\quad Score \rule{0.9cm}{0.4pt}\,/\,20}
\end{tcolorbox}\vspace{4pt}""" % (t, cov.upper(), what))
        b.add(r"{\small 45 minutes. Solve without moving the pieces. Write the first move and the main line. 1 point each.}\par\vspace{6pt}")
        n = 1
        for i in range(0, 20, 6):
            if i: b.newpage()
            n = b.grid([dict(fen=x["fen"], q=q_for(x)) for x in P[i:i + 6]], cols=3, lines=2, start=n)
        b.newpage()
        b.add(r"\section*{Test %d: answers}" % t)
        b.add(r"{\small The week in brackets tells you which chapter to review if you missed it.}\par")
        b.add(r"\begin{enumerate}[leftmargin=1.6em,itemsep=2pt]\small" + "".join(
            r"\item %s\enspace{\color{black!55}\sffamily\scriptsize [%s, Week %d]}" % (answer(x), THEME[x["topic"]], REVIEW[x["topic"]]) for x in P) + r"\end{enumerate}")
        b.add(r"\vspace{6pt}\noindent\textbf{My score:} \rule{1cm}{0.4pt}\,/\,20 \qquad \textbf{Weeks to review:} \rule{6cm}{0.4pt}")
    return b.build("JTC-4-Test-Papers")

if __name__ == "__main__":
    what = sys.argv[1]; paper = sys.argv[2] if len(sys.argv) > 2 else "a4"
    print(workbook(paper) if what == "wb" else tests(paper))
