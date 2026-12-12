import sys, os, re, subprocess
sys.path.insert(0, "/home/claude/b2/gen")
from cdb2 import PRE
import curricula
OUT = "/home/claude/syl/out"
LEVELS = [("Beginner I", "0--600", "beg1"), ("Beginner II", "600--800", "beg2"), ("Intermediate 1", "800--1000", "int1"), ("Intermediate 2", "1000--1200", "int2"),
          ("Intermediate 3", "1200--1400", "int3"), ("Advanced 1", "1400--1600", "adv1"), ("Advanced 2", "1600--1800", "adv2"), ("Advanced 3", "1800--2000", "adv3"), ("Elite", "2000+", "elite")]
NEXT = {"beg1": "Beginner II (600--800)", "beg2": "Intermediate 1 (800--1000)", "int1": "Intermediate 2 (1000--1200)", "int2": "Intermediate 3 (1200--1400)", "int3": "Advanced 1 (1400--1600)", "adv1": "Advanced 2 (1600--1800)", "adv2": "Advanced 3 (1800--2000)", "adv3": "Elite (2000+)", "elite": "FIDE title goals, with a personal training plan from a titled coach"}
TESTS = {"beg1": "Session 20 includes the final test and a full game.", "beg2": "Session 13 is a mid-course arena with a 30-problem checkpoint test; Session 20 is the final test and graduation arena.",
         "int1": "Session 12 is a mid-course arena with a 30-problem checkpoint test; Session 24 is the final test and graduation arena.",
         "int2": "Session 12 is a mid-course arena with opening diagnostics and a 30-problem checkpoint; Session 24 is the final test and graduation arena.",
         "int3": "Session 12 is a mid-course classical arena with a 30-problem checkpoint; Session 24 is the final test and graduation arena.",
         "adv1": "Session 12 is a mid-course classical arena with a 30-problem checkpoint; Session 24 is the final test and graduation arena.",
         "adv2": "Session 12 is a mid-course classical arena with a 30-problem checkpoint; Session 24 is the final test and graduation arena.",
         "adv3": "Session 12 is a mid-course classical arena with full preparation and a 30-problem checkpoint; Session 24 is the final test and graduation arena.",
         "elite": "Sessions 12 and 24 are term arenas with 30-problem tests; Sessions 34 and 35 are a mock tournament with full preparation; Session 36 is the final test and personal roadmap."}
ROUTINE = {"beg": [r"\textbf{Every day:} one or two pages of the practice file, or a short puzzle set in the Chess Lab.",
                   r"\textbf{Every week:} one or two games against a friend, family member or online (10+5 or longer).",
                   r"\textbf{After each game:} find one good move and one mistake, and tell your coach."],
           "int": [r"\textbf{Every day:} three puzzle streaks (in the Chess Lab or online) and one day of the practice file.",
                   r"\textbf{Every week:} two or three rapid games (15+10), using the repertoire from this course.",
                   r"\textbf{Every week:} one deep review of your own game, without an engine first; write down what you were thinking, then check with the engine."],
           "eli": [r"\textbf{Every day:} 45 to 60 minutes of calculation and one day of the practice file, solved without moving the pieces.",
                   r"\textbf{Every week:} at least one classical game (90+30 if possible), and an update to your repertoire file.",
                   r"\textbf{Every week:} annotate one of your own games to master standard, add your mistakes to your personal database, and play through one game from this course."],
           "adv": [r"\textbf{Every day:} 30 to 45 minutes of calculation (puzzles solved without moving the pieces) and one day of the practice file.",
                   r"\textbf{Every week:} at least one classical game (60+30 or longer) and a few rapid games with your repertoire.",
                   r"\textbf{Every week:} annotate one of your own games in full, update your repertoire file, and study one master game from this course."]}
def esc(s): return s.replace("&", r"\&").replace("%", r"\%").replace("#", r"\#").replace("...", r"\ldots{}").replace("'", "'")
def build(c, parts, sessions):
    n = len(sessions); key = c["key"]; lvl = key[:3]
    t = PRE + r"""\fancyhead[L]{\textbf{ChessDepth Academy} -- \emph{%s Syllabus}}
\fancyhead[R]{\thepage}
\fancyfoot[L]{\small www.chessdepth.in}
\fancyfoot[R]{\small info@chessdepth.in}
\begin{document}
\begin{center}{\LARGE\bfseries\color{cdnavy} %s}\\[4pt]{\large\color{cdslate} Course Syllabus}\\[3pt]{\color{cdslate}\itshape Rating %s $\cdot$ %d sessions $\cdot$ Live online classes}\end{center}
\vspace{6pt}
""" % (c["name"], c["name"], c["band"].replace(" to ", "--"), n)
    t += r"\noindent\begin{tabularx}{\linewidth}{|l|>{\raggedright\arraybackslash}X|}\hline "
    E = key == "elite"
    rows = [("Level", c["name"]), ("Rating band", c["band"].replace(" to ", "--")), ("Sessions", f"{n} live sessions of 90 minutes (6--8 sessions a month), in three terms of 12" if E else f"{n} live sessions of 60--70 minutes (8--10 sessions a month)"),
            ("Format", "One-to-one, or small groups of 2--3 players, online, with titled coaches" if E else "One-to-one or small groups of 2--4 students, online"),
            ("Materials", f"A theory book with annotated model games and a practice file for every session ({n} + {n}); each practice file has five days of four deep problems and an answer key. Each term adds a game collection and training positions" if E else f"A theory book and a practice file for every session ({n} + {n}), with five days of six problems and an answer key"),
            ("Assessment", TESTS[key]), ("Before this course", c["prereq"]), ("After this course", NEXT[key])]
    t += "".join(r"\textbf{%s} & %s\\\hline " % (a, esc(b)) for a, b in rows) + r"\end{tabularx}" + "\n"
    t += r"\cdbox{cdbox}{\textbf{Course goal.}}{%s}" % esc(c["goal"]) + "\n"
    t += r"\section*{Where This Course Fits}" + "\n"
    t += r"ChessDepth Academy has nine levels, each about 200 rating points. Every level has its own syllabus, theory books and practice files.\par\smallskip" + "\n"
    t += r"\noindent\begin{tabularx}{\linewidth}{|X|c|}\hline\textbf{Level} & \textbf{Rating}\\\hline "
    for name, band, k in LEVELS:
        if k == key: t += r"\rowcolor{cdgreen}\textbf{%s (this course)} & \textbf{%s}\\\hline " % (name, band)
        else: t += r"%s & %s\\\hline " % (name, band)
    t += r"\end{tabularx}" + "\n"
    t += r"\newpage\section*{The Course at a Glance}" + "\n"
    t += r"\noindent\begin{tabularx}{\linewidth}{|>{\raggedright\arraybackslash}p{4.2cm}|>{\raggedright\arraybackslash}X|c|}\hline\textbf{Part} & \textbf{Focus} & \textbf{Sessions}\\\hline " + "".join(r"%s & %s & %s\\\hline " % (esc(a), esc(b), s.replace("-", "--")) for a, b, s in parts) + r"\end{tabularx}" + "\n"
    t += r"\section*{Session by Session}" + "\n"
    i = 0
    for a, b, s in parts:
        rows = [(j + 1, x) for j, x in enumerate(sessions) if x[0] == a]
        t += r"\needspace{10\baselineskip}\subsection*{%s}" % esc(a.replace(":", " --", 1) if False else a) + "\n"
        t += r"\noindent\begin{tabularx}{\linewidth}{|c|>{\raggedright\arraybackslash}p{4.6cm}|>{\raggedright\arraybackslash}X|}\hline\textbf{No.} & \textbf{Session} & \textbf{What students learn}\\\hline "
        t += "".join(r"%d & \textbf{%s} & %s\\\hline " % (j, esc(x[1]), esc(x[2])) for j, x in rows) + r"\end{tabularx}" + "\n"
    t += r"\newpage\section*{How Each Session Works}" + "\n"
    t += r"\begin{enumerate}\item \textbf{Live class (60--70 minutes).} The coach teaches the new idea with examples from real games, then students solve positions and play out key moments.\item \textbf{Theory book.} A short illustrated book for the session: what you will learn, key words, diagrams with explanations and a summary with ``Check yourself'' questions.\item \textbf{Practice file.} Five days of six problems, taken from real games, with an answer key at the back.\item \textbf{Chess Lab.} Free access at chessdepth.in/lab: courses, rated puzzles, an endgame trainer, Studies and blindfold training.\item \textbf{Feedback.} The coach checks the practice and gives parents regular progress feedback.\end{enumerate}" + "\n"
    if E:
        t = t.replace("Live class (60--70 minutes).", "Live class (90 minutes).").replace("Five days of six problems", "Five days of four deep problems").replace("A short illustrated book for the session", "An illustrated book for the session, built around annotated model games").replace("gives parents regular progress feedback", "gives regular written feedback on each player's progress")
    t += r"\section*{Assessment}" + "\n" + esc(TESTS[key]) + r" Students also take a short Google Form quiz every few sessions. A score of 25 out of 30 or more in the final test means the student is ready for the next level.\par" + "\n"
    t += r"\section*{Training at Home}" + "\n" + r"\begin{itemize}" + "".join(r"\item " + x for x in ROUTINE[lvl]) + r"\end{itemize}" + "\n"
    t += r"\section*{After This Course}" + "\n" + r"Students who finish this course move on to \textbf{%s}. Ask your coach for a personal roadmap based on your final test and your games.\par" % NEXT[key] + "\n"
    t += r"\par\vspace{1.5cm}\begin{center}\small\color{cdslate} ChessDepth Academy $\cdot$ www.chessdepth.in $\cdot$ info@chessdepth.in $\cdot$ WhatsApp +91 98230 29262\end{center}" + "\n"
    t += r"\end{document}" + "\n"
    t = t.replace(r"\usepackage{xcolor}", r"\usepackage[table]{xcolor}")
    d = os.path.join(OUT, "tex"); os.makedirs(d, exist_ok=True); p = os.path.join(d, c["file"] + ".tex"); open(p, "w").write(t)
    for _ in range(2): r = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "-output-directory", d, p], capture_output=True, text=True)
    if r.returncode: raise SystemExit("\n".join(l for l in open(os.path.join(d, c["file"] + ".log")).read().splitlines() if l.startswith("!") or l.startswith("l."))[:1500])
    os.replace(os.path.join(d, c["file"] + ".pdf"), os.path.join(OUT, c["file"] + ".pdf"))
data = curricula.load()
for c in curricula.COURSES: build(c, *data[c["key"]])
print("ok")
