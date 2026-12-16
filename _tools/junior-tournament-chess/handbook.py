"""Book 3: Tournament Handbook."""
import sys
from common import *

def card(title, rows):
    return (r"\begin{tcolorbox}[enhanced,colback=white,colframe=ink,boxrule=0.8pt,arc=3pt,left=12pt,right=12pt,top=8pt,bottom=8pt,fonttitle=\sffamily\bfseries,coltitle=white,colbacktitle=ink,title={%s}]" % title
            + r"\begin{enumerate}[label={\sffamily\bfseries\color{brass}\arabic*},leftmargin=1.6em,itemsep=3pt]" + "".join(r"\item " + r for r in rows) + r"\end{enumerate}\end{tcolorbox}")

def chap(b, n, title, lead):
    b.chapter("Part %d" % n, title, lead)

def scoresheet(b):
    b.add(r"\newpage\thispagestyle{plain}{\sffamily\bfseries\large\color{ink}Score sheet}\par\vspace{4pt}")
    b.add(r"{\small Event \rule{5.2cm}{0.4pt}\quad Round \rule{1cm}{0.4pt}\quad Board \rule{1cm}{0.4pt}\quad Date \rule{2.4cm}{0.4pt}}\par\vspace{6pt}")
    b.add(r"{\small White \rule{6cm}{0.4pt}\quad Black \rule{6cm}{0.4pt}}\par\vspace{8pt}")
    def col(a):
        rows = "".join(r"\sffamily\footnotesize %d & & \\ \hline " % i for i in range(a, a + 30))
        return r"\begin{tabular}[t]{|>{\centering\arraybackslash}p{0.6cm}|p{2.55cm}|p{2.55cm}|}\hline\rowcolor{ink}\textcolor{white}{\sffamily\scriptsize No.} & \textcolor{white}{\sffamily\scriptsize White} & \textcolor{white}{\sffamily\scriptsize Black}\\ \hline " + rows + r"\end{tabular}"
    b.add(r"{\renewcommand{\arraystretch}{1.12}\noindent" + col(1) + r"\hfill" + col(31) + r"}\par\vspace{8pt}")
    b.add(r"{\small Result:\enspace $\square$ 1--0\quad $\square$ \textonehalf--\textonehalf\quad $\square$ 0--1 \hfill Signatures \rule{3cm}{0.4pt}\enspace \rule{3cm}{0.4pt}}")

def review(b):
    b.add(r"\newpage\thispagestyle{plain}{\sffamily\bfseries\large\color{ink}Game review sheet}\par\vspace{2pt}{\small Fill this in the same day, before you check your game with anyone else.}\par\vspace{6pt}")
    qs = ["Event, round, opponent, my colour, result:",
          "The opening: where did I leave what I know? Was my position good after move 12?",
          "The turning point: the move where the game changed. What did I miss, and why?",
          "Tactics: did either side miss a capture, check or threat? Write the move numbers.",
          "Time: how much time did I have left at the end? Where did I spend too much or too little?",
          "My best move in this game:",
          "One lesson I will use in my next game:"]
    for q, n in zip(qs, [1, 3, 3, 2, 2, 1, 2]):
        b.add(r"\noindent{\sffamily\small\bfseries\color{ink}%s}\par\vspace{6pt}" % q + r"\foreach \i in {1,...,%d}{\noindent\textcolor{black!35}{\rule{\linewidth}{0.4pt}}\par\vspace{10pt}}" % n)

def tlog(b):
    b.add(r"\newpage\thispagestyle{plain}{\sffamily\bfseries\large\color{ink}Tournament log}\par\vspace{8pt}")
    head = " & ".join(r"\textcolor{white}{\sffamily\bfseries\scriptsize %s}" % h for h in ["Date", "Event", "Rounds", "Score", "Rating", "Change", "Notes"])
    rows = "".join(r"\rule{0pt}{20pt} & & & & & & \\ \hline " for _ in range(22))
    b.add(r"{\noindent\begin{tabularx}{\linewidth}{|p{1.7cm}|p{3.4cm}|p{1.1cm}|p{1.1cm}|p{1.2cm}|p{1.2cm}|X|}\hline\rowcolor{ink}" + head + r"\\ \hline " + rows + r"\end{tabularx}}")

def build(paper="a4"):
    b = Book(3, "Tournament Handbook", "Rules, routines and everything you need on the day", "Tournament Handbook", paper)
    b.front(toc=True)

    chap(b, 1, "Your First Tournament", "What a tournament looks like, how pairings work and what to expect on the day.")
    b.section("How junior tournaments work")
    b.p(r"Most junior tournaments use the \textbf{Swiss system}. Everyone plays every round. After each round, players with the same score are paired against each other, so you meet opponents who are doing about as well as you are. You never play the same opponent twice, and the organiser tries to give you White and Black in turn.")
    b.p(r"A win scores 1 point, a draw \textonehalf\ and a loss 0. After the last round the player with the most points wins. If players finish on the same score, a \textbf{tie-break} decides the order; the rules are published by the organiser.")
    b.p(r"Tournaments are often split into \textbf{sections} by age or by rating, so that you play people close to your level. Many events have a section for players with no rating yet. That is a good place to start.")
    b.section("Time controls")
    b.table("l X", ["Type", "What it means"], [
        [r"\textbf{Classical}", "Long games, usually 60 minutes or more for each player. Moves are written down. This is where you learn most."],
        [r"\textbf{Rapid}", "Under FIDE rules, more than 10 and less than 60 minutes each (counting any increment). Many junior events are rapid."],
        [r"\textbf{Blitz}", "10 minutes or less each. Fun, but you learn less from it."]])
    b.p(r"Time controls are written like \textbf{60+30}: 60 minutes for each player plus 30 seconds added after every move (an \textbf{increment}). In the United States you will also see \textbf{delay}, written like \textbf{G/45;d5}: 45 minutes each, and the clock waits 5 seconds before it starts counting down on every move.")
    b.section("What to bring")
    b.items(["Two pens or pencils, in case one stops working.", "A water bottle and a healthy snack for between rounds (some events allow drinks at the board).",
             "A watch without any smart features, if you like to know the time. Smart watches are usually not allowed.",
             "A warm layer. Playing halls are often cold.", "This handbook, open at the thinking routine card.",
             "In many US scholastic events, players in the higher sections bring their own set, board and clock. In the UK and Singapore, equipment is usually provided. Always read the entry information."])
    b.tourn("Arrive at least 20 minutes before the first round. Find your board on the pairings list, check the time control, and visit the toilet before the round starts.")

    chap(b, 2, "The Rules You Must Know", "Tournament chess has rules that casual chess does not. Knowing them saves points and stress.")
    b.p(r"Most international and many national events use the \textbf{FIDE Laws of Chess}. In the United States, most events use the \textbf{US Chess rules}, which are very similar but differ in a few details. The arbiter (called the tournament director in the US) has the final word. If anything is unclear, stop the clock and raise your hand.")
    b.section("Touch-move")
    b.items([r"If you deliberately touch one of your pieces, you must move it, if it has a legal move.",
             r"If you deliberately touch an opponent's piece, you must capture it, if you can.",
             r"To straighten a piece on its square, say \textbf{``I adjust''} (or \emph{j'adoube}) \emph{before} you touch it.",
             r"Once you let go of a piece on a square, the move cannot be changed if it is legal.",
             r"To castle, touch and move the king first, then the rook, using one hand."])
    b.section("Illegal moves")
    b.p(r"An illegal move counts as completed once you press the clock. Under FIDE rules, the position is put back. In a classical game the arbiter gives your opponent \textbf{two extra minutes} for your first completed illegal move; in rapid it is \textbf{one minute}. A \textbf{second} completed illegal move \textbf{loses the game}. Moving with two hands, or pressing the clock without making a move, also counts as an illegal move. US Chess rules handle illegal moves with time penalties too, but the details differ, so learn the rules for your event.")
    b.watch(r"The most common illegal move in junior chess is leaving or putting your own king in check. The blunder check before every move protects you from this too.")
    b.section("The clock")
    b.items(["Press the clock with the same hand you used to move.", "Do not hold your hand over the clock or bang it.",
             "If your time runs out, you lose, unless your opponent has no way at all to checkmate you. Then the game is a draw.",
             "If something goes wrong with the clock, stop it and ask the arbiter."])
    b.section("Writing the moves")
    b.p(r"In classical games you must write every move, yours and your opponent's, on the score sheet. Under FIDE rules you may stop writing when you have less than five minutes left in a time control without an increment of 30 seconds or more. In rapid and blitz you usually do not have to write the moves. In US Chess events, notation is normally required in rated sections, but not in fast time controls. Check your event's rules.")
    b.section("Draws")
    b.items([r"\textbf{Stalemate}: the player to move has no legal move and is not in check. It is a draw.",
             r"\textbf{Agreed draw}: make your move, offer the draw, then press the clock. Do not offer again and again.",
             r"\textbf{Threefold repetition}: the same position three times, with the same player to move. You claim it with the arbiter, usually before you make the move that repeats.",
             r"\textbf{50-move rule}: 50 moves by each player with no capture and no pawn move. Claim it with the arbiter.",
             r"\textbf{No mating material}: for example king against king, or king and bishop against king. The game is drawn."])
    b.section("Promotion")
    b.p("When a pawn reaches the last rank, take it off and put the new piece on the square. If there is no spare queen, stop the clock and ask the arbiter for one. Do not use an upside-down rook: in many events that counts as a rook.")
    b.section("Behaviour and fair play")
    b.items(["No talking during the game, except to offer a draw, to say ``I adjust'' or to call the arbiter.",
             "Phones and other electronic devices must be switched off and put away. In many events, a phone that makes a sound loses the game.",
             "Do not look at other games for ideas about your own, and do not ask anyone for advice.",
             "Shake hands before and after the game. Report the result as the organiser asks, and both players should check it.",
             "If you need the toilet during a game, tell the arbiter if the rules require it, and never take your phone."])

    chap(b, 3, "Notation and Score Sheets", "Writing your moves lets you claim draws, settle disputes and, most importantly, learn from your games.")
    b.section("Algebraic notation")
    b.p(r"Each square has a name: a letter for the file (a to h, from White's left) and a number for the rank (1 to 8, from White's side). Pieces have capital letters: \textbf{K} king, \textbf{Q} queen, \textbf{R} rook, \textbf{B} bishop, \textbf{N} knight. Pawns have no letter.")
    b.example("r1bqkbnr/pppp1ppp/2n5/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R w KQkq - 0 1", r"After \textbf{1.e4 e5 2.Nf3 Nc6}. White's next move \textbf{3.Bb5} would mean: bishop to b5. Every move is a piece letter (none for pawns) plus the square it goes to.", caption="White to move")
    b.table("l l X", ["Symbol", "Example", "Meaning"], [
        ["x", "Nxe5", "a capture: the knight takes on e5"], ["+", "Qh5+", "check"], [r"\#", r"Qxf7\#", "checkmate"],
        ["0-0", "0-0", "castling on the king's side"], ["0-0-0", "0-0-0", "castling on the queen's side"],
        ["=Q", "e8=Q", "a pawn promotes to a queen"], ["exd5", "exd5", "a pawn on the e-file takes on d5"],
        ["Nbd2", "Nbd2", "when two knights can go to d2, the b-file knight goes"]])
    b.watch(r"Make your move first, then write it down. Under FIDE rules it is \textbf{forbidden} to write your move on the score sheet before you play it, and players have been penalised for it. Some US events allow writing first, but only when the organiser says so. The safe habit everywhere: blunder check, move, press the clock, then write.", "Move first, then write")
    b.p("Practice score sheets are at the back of this handbook. Use them for your slow games at home so that writing moves becomes automatic before your first tournament.")

    chap(b, 4, "Thinking at the Board", "A routine you use every move, so that good decisions happen even when you are nervous or short of time.")
    b.p("Strong players do not think randomly. They ask the same questions in the same order, every move. Here is the routine taught in the Course Book. Cut out the card on the next page, or copy it, and look at it during your practice games until you do it without thinking.")
    b.add(card("The ChessDepth thinking routine", [
        r"\textbf{What did my opponent's last move do?} What does it attack? What does it threaten?",
        r"\textbf{Checks, captures, threats} for both sides. Is anything free? Is there a mate?",
        r"\textbf{Candidate moves.} Choose two or three moves that fit the position.",
        r"\textbf{Calculate.} For each candidate, look at your opponent's best reply.",
        r"\textbf{Blunder check.} Imagine the move on the board. What can they capture or check now? Then play it."]))
    b.section("Using your time well")
    b.items([r"\textbf{Opening:} play known moves at a steady pace.", r"\textbf{Middlegame:} spend your time at the critical moments: before captures, pawn breaks and attacks.",
             r"\textbf{Simple positions:} move faster when nothing is happening.", r"\textbf{Time trouble:} keep pieces defended, keep your king safe, and keep the blunder check, even if it is quick."])
    b.p(r"A rough guide for a 60-minute game: try to have at least half your time left after move 15, and at least a quarter after move 30. With an increment you will always have a little time, but do not rely on it.")
    b.tourn("When it is your opponent's turn, look at the whole board and plan. Do not get up and walk around after every move.")

    chap(b, 5, "Before, During and Between Rounds", "Good tournament results come from good habits away from the board too.")
    b.section("The night before and the morning")
    b.items(["Sleep well. A tired brain misses tactics.", "Do not try to learn a new opening the night before. Look over your own ideas instead.",
             "Eat a proper breakfast. Long games need energy.", "Solve a few easy puzzles to warm up, not hard ones."])
    b.section("During the game")
    b.items(["Sit up, keep your hands away from the pieces while thinking, and use your routine.", "Drink water. Take a few deep breaths when you feel nervous.",
             "If your opponent does something that bothers you, stop the clock and tell the arbiter calmly. Do not argue with your opponent.",
             "Play until the end. Many games are saved because the other player relaxed."])
    b.section("Between rounds")
    b.items(["Have a snack and some water, and rest your eyes.", "If you lost, give yourself ten minutes to feel bad, then let it go. The next game is a new game.",
             "Do not analyse your loss for an hour. Write the moves and one note, and review it properly at home.",
             "Check the pairings and your board number in good time."])
    b.section("Nerves")
    b.p(r"Everyone gets nervous, including grandmasters. Nerves mean you care. A simple breathing exercise helps: breathe in for four counts, hold for four, breathe out for four, hold for four, and repeat a few times. Then go back to your routine: checks, captures, threats.")
    b.coach("Set goals you control. Instead of ``win four games'', try ``use the blunder check every move'' or ``write every move neatly''. You can achieve those every round, and the results will follow.")

    chap(b, 6, "After the Tournament", "The tournament is over, but the learning is just starting. Your own games are your best teachers.")
    b.section("Review every game")
    b.items(["Fill in a Game Review sheet for each game, the same day if you can, before you look at it with a computer or a coach.",
             "Find the turning point: the move where the game changed.", "Look for missed tactics, for both sides.",
             "Write one lesson from each game. Over a few months, these lessons show what to work on next."])
    b.section("Keep a tournament log")
    b.p("Write every tournament in the log at the back of this book: event, score, rating and one note. It is very motivating to look back after a year and see how far you have come.")

    chap(b, 7, "Ratings and Where to Play", "How ratings work, and where to find tournaments in the United States, the United Kingdom and Singapore.")
    b.section("What a rating is")
    b.p(r"A rating is a number that goes up when you score better than expected and down when you score worse. Beating a higher-rated player gains more points than beating a lower-rated one. Most countries have a national rating, and there is also an international \textbf{FIDE} rating for events registered with FIDE.")
    b.remember("Ratings go up and down. Judge your progress over months, not after one event.")
    b.section("United States")
    b.p(r"Most tournaments are rated by \textbf{US Chess}, and you need a US Chess membership to play in rated sections. Scholastic tournaments, often held at schools on weekends, are the usual starting point; many have unrated sections for new players. US Chess also runs national scholastic championships. Look for events on the US Chess website and through your state chess association.")
    b.section("United Kingdom")
    b.p(r"In England, games are rated by the \textbf{English Chess Federation (ECF)}, and you need ECF membership to play in many rated events; at the time of writing, the ECF offers juniors free membership in their first year. Junior players often start with school and club events, county junior events and junior congresses. Well-known junior events include the \textbf{London Junior Chess Championships} and the \textbf{British Chess Championships}. The ECF website has a calendar of events. Scotland and Wales have their own federations.")
    b.section("Singapore")
    b.p(r"The \textbf{Singapore Chess Federation (SCF)} runs national events under the FIDE Laws of Chess. Its most important junior event is the \textbf{National Age Group Championships}, held towards the end of the year, with categories for different ages. There are also regular junior rapid tournaments run by clubs and academies. Check the SCF website for the current calendar.")
    b.coach("For your first event, choose a junior or beginners' section with a rapid or medium time control, close to home, with no pressure. The goal is the experience: the clock, the score sheet, the handshake.")

    b.add(r"\clearpage\markboth{Forms}{Forms}\phantomsection\addcontentsline{toc}{section}{Forms: routine card, game review, score sheets, tournament log}")
    b.add(r"\thispagestyle{plain}{\fontsize{26}{30}\selectfont\color{ink}Forms to print}\par\vspace{6pt}{\color{brass}\rule{1.4cm}{1.5pt}}\par\vspace{8pt}")
    b.p("Print as many copies of these pages as you need. Cut out the card below and keep it in your pencil case.")
    b.add(r"\begin{tcolorbox}[enhanced,colback=white,colframe=brass,boxrule=1pt,arc=4pt,borderline={0.6pt}{3pt}{brass,dashed},left=12pt,right=12pt,top=10pt,bottom=10pt]")
    b.add(r"{\sffamily\bfseries\color{ink}Before every move}\par\vspace{4pt}\begin{enumerate}[label={\sffamily\bfseries\color{brass}\arabic*},leftmargin=1.5em,itemsep=2pt]\item What did my opponent's last move do?\item Checks, captures, threats: both sides.\item Two or three candidate moves.\item Calculate: their best reply.\item Blunder check, then play.\end{enumerate}{\sffamily\scriptsize\color{brass}ChessDepth \textbullet\ Junior Tournament Chess}")
    b.add(r"\end{tcolorbox}")
    for _ in range(2): review(b)
    for _ in range(4): scoresheet(b)
    tlog(b)
    return b.build("JTC-3-Tournament-Handbook")

if __name__ == "__main__":
    print(build(sys.argv[1] if len(sys.argv) > 1 else "a4"))
