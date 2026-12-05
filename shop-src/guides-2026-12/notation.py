# ChessDepth's Notation Helpbook (free). python3 notation.py
from common import *
import chess, chess.svg
d=Doc("ChessDepth's Notation Helpbook",CSS)
EMPTY='8/8/8/8/8/8/8/8 w - - 0 1'
def bd(fen,orient=chess.WHITE,arrows=(),fill=None,last=None):
    return f'<div class="pz-board">{board_svg(fen,orient=orient,arrows=arrows,fill=fill,lastmove=last,size=300)}</div>'
def A(a,b,c='#0d9488cc'): return chess.svg.Arrow(chess.parse_square(a),chess.parse_square(b),color=c)
def check(fen,uci,expect):
    b=chess.Board(fen); s=b.san(chess.Move.from_uci(uci)); assert s==expect,(s,expect); return s

cover(d,'♙','Free helpbook','Notation<br>Helpbook',
 'Learn to read and write chess moves: squares, pieces, captures, checks, castling, score sheets and the symbols in every chess book',
 ['Squares','Piece letters','Special moves','Score sheets','Practice + answers'],'For beginners, young players and anyone starting tournaments')
intro(d,'Chess notation is the language of chess. With it you can write down your games, read books and blog reports, follow lessons and look at your games with a coach. It looks strange at first, but it takes less than an hour to learn.',
 [('Learn the squares','Every square has a name. Start with section 1 and the square quiz.'),('Learn to write a move','Sections 2 and 3: piece letters and the special symbols.'),
  ('Practise','Section 7 has exercises. Write your answers, then check the answers page.'),('Use it','Write down your next games on a score sheet. That is the best practice of all.')],
 [('The squares','Files, ranks and square names'),('Writing a move','Piece letters and simple moves'),('Special symbols','Captures, checks, castling, promotion'),
  ('Two pieces, one square','How to show which piece moved'),('Comments and results','!, ?, 1-0 and more'),('The score sheet','How to record a tournament game'),
  ('Practice','Square quiz, write the move, read a game'),('Answers','Check your work'),('Other notations','Figurines, PGN and FEN')])

sec(d,1,'The squares','The board has 8 columns and 8 rows. Every square gets a name from its column letter and its row number.',
 '<div class="cols"><div>'+bd(EMPTY,fill={chess.E4:'#fde68a',chess.D5:'#99f6e4'})+'<p class="small" style="text-align:center">The yellow square is <b>e4</b>. The green square is <b>d5</b>.</p></div><div>'+
 card('Files and ranks',bl(['<b>Files</b> are the columns, named <b>a to h</b> from left to right, seen from White\'s side.','<b>Ranks</b> are the rows, numbered <b>1 to 8</b>, starting from White\'s side.','A square is named <b>file first, then rank</b>: e4, not 4e.','White\'s pieces start on ranks 1 and 2. Black\'s start on ranks 7 and 8.']))+'</div></div>'+
 card('Easy ways to remember',bl(['The bottom-right square from White\'s side is always a <b>light</b> square: h1. "Light on the right."','The queen starts on her own colour: the white queen on d1 (light), the black queen on d8 (dark).','Kings start on the e-file: e1 and e8.','From Black\'s side the board is upside down, but the square names never change. a1 is always the same square.']))+
 '<p class="tip"><b>Practice idea:</b> in the free ChessDepth Chess Lab (chessdepth.in/lab) there is a coordinates trainer that shows a square name and times how fast you find it.</p>')

sec(d,2,'Writing a move','A move is written as the piece letter followed by the square it moves to.',
 tbl(['Piece','Letter','Example','Means'],[
  ['King','K','Ke2','The king moves to e2.'],['Queen','Q','Qh5','The queen moves to h5.'],['Rook','R','Rd1','A rook moves to d1.'],
  ['Bishop','B','Bc4','A bishop moves to c4.'],['Knight','N','Nf3','A knight moves to f3. (N, because K is the king.)'],['Pawn','no letter','e4','A pawn moves to e4. Only the square is written.']])+
 card('Moves are numbered in pairs',P('White\'s move and Black\'s reply share a number. <b>1.e4 e5 2.Nf3 Nc6</b> means: move 1, White plays e4 and Black plays e5; move 2, White plays Nf3 and Black plays Nc6.')+
 P('When a book shows only a Black move, it uses three dots: <b>2...Nc6</b> means Black\'s second move was Nc6.'))+
 '<div class="cols"><div>'+bd('rnbqkbnr/pppp1ppp/8/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R b KQkq - 1 2',last=chess.Move.from_uci('g1f3'))+'<p class="small" style="text-align:center">After 1.e4 e5 2.Nf3</p></div>'+
 card('Capital letters only for pieces',bl(['Piece letters are capitals: N, B, R, Q, K.','Files are small letters: a to h.','So <b>Bb5</b> means the bishop goes to b5.','In other languages the letters change (for example in German a knight is S). Some books use small piece pictures instead.']))+'</div>')

sec(d,3,'Special symbols','A few extra signs show captures, checks, castling and other special moves.',
 '<div class="sym">'+''.join(f'<div><b>{a}</b>{b}</div>' for a,b in [
  ('x','<b>Capture.</b> Bxf7 = the bishop captures on f7.'),('+','<b>Check.</b> Bb5+ = bishop to b5, giving check.'),('#','<b>Checkmate.</b> Qxf7# = the queen captures on f7, checkmate.'),
  ('O-O','<b>Castling kingside</b> (the short side). Written with capital letter O, not zero.'),('O-O-O','<b>Castling queenside</b> (the long side).'),('=Q','<b>Promotion.</b> e8=Q = the pawn reaches e8 and becomes a queen.'),
  ('exd5','<b>Pawn captures:</b> write the file the pawn came from, then x and the square.'),('e.p.','<b>En passant</b> (optional). exd6 e.p. = pawn captures en passant on d6.'),('1-0','<b>Result.</b> White won. 0-1 Black won. ½-½ draw.')])+'</div>'+
 '<div class="dg">'+
 '<div class="ex">'+bd('rnbqkbnr/ppp1pppp/8/3P4/8/8/PPPP1PPP/RNBQKBNR b KQkq - 0 2',last=chess.Move.from_uci('e4d5'))+'<p><b>1.e4 d5 2.exd5</b>: the e-pawn captures on d5.</p></div>'+
 '<div class="ex">'+bd('r1bqkb1r/pppp1Qpp/2n2n2/4p3/2B1P3/8/PPPP1PPP/RNB1K1NR b KQkq - 0 4',last=chess.Move.from_uci('h5f7'))+'<p><b>4.Qxf7#</b>: the queen captures on f7 with checkmate (the Scholar\'s Mate).</p></div></div>')
check('r1bqkb1r/pppp1ppp/2n2n2/4p2Q/2B1P3/8/PPPP1PPP/RNB1K1NR w KQkq - 4 4','h5f7','Qxf7#')

sec(d,4,'Two pieces, one square','Sometimes two pieces of the same kind can move to the same square. Then you add a little extra to show which one moved.',
 '<div class="dg"><div class="ex">'+bd('rnbqkb1r/ppp2ppp/4pn2/3p4/3P4/4PN2/PPP2PPP/RNBQKB1R w KQkq - 0 4',arrows=[A('b1','d2')])+'<p>Both knights (b1 and f3) can go to d2. The knight from the <b>b-file</b> moves: <b>Nbd2</b>.</p></div>'+
 '<div class="ex">'+bd('7k/8/8/R7/8/8/8/R5K1 w - - 0 1',arrows=[A('a1','a3')])+'<p>Both rooks are on the a-file, so the file does not help. Use the <b>rank</b> the rook came from: <b>R1a3</b>.</p></div></div>'+
 card('The rule',bl(['First try the <b>file</b> (letter) of the piece that moved: Nbd2, Rad1.','If both pieces are on the same file, use the <b>rank</b> (number): R1a3, N5f3.','Very rarely, with three queens or more, you need both: Qh4e1.','Pawn captures always show the file the pawn came from: exd5, cxd4.'])))
check('rnbqkb1r/ppp2ppp/4pn2/3p4/3P4/4PN2/PPP2PPP/RNBQKB1R w KQkq - 0 4','b1d2','Nbd2'); check('7k/8/8/R7/8/8/8/R5K1 w - - 0 1','a1a3','R1a3')

sec(d,5,'Comments and results','Books, coaches and blog reports add symbols to show how good a move was.',
 '<div class="sym">'+''.join(f'<div><b>{a}</b>{b}</div>' for a,b in [('!','A good move.'),('!!','A brilliant move.'),('!?','An interesting move, worth trying.'),
  ('?','A mistake.'),('??','A blunder: a very bad mistake.'),('?!','A dubious move: doubtful, probably not best.'),('+-','White is winning.'),('=','The position is equal.'),('-+','Black is winning.')])+'</div>'+
 card('Results',tbl(['Written','Means'],[['1-0','White won.'],['0-1','Black won.'],['½-½ (or 1/2-1/2)','Draw.'],['*','The game is not finished, or the result is unknown.']]))+
 card('How a game looks in a book',P('<b>1.e4 e5 2.Nf3 Nc6 3.Bc4 Nd4?!</b> 4.Nxe5? Qg5! ...')+P('This says: Black\'s third move is dubious, White\'s fourth move is a mistake, and Black\'s reply is a good move. You can read these symbols in our World Championship game reports on chessdepth.in/blog.')))

sec(d,6,'The score sheet','In tournaments with longer time controls, players must write down every move on a score sheet.',
 card('Rules to remember',bl(['Write both players\' moves, in order, in algebraic notation.','In FIDE events you must make your move on the board first, then write it. Writing your move before you play it is not allowed.','If you have less than 5 minutes left and there is no increment of 30 seconds or more, you may stop writing (FIDE rules). Other events can have different rules.','Write clearly. If there is a dispute, the arbiter uses the score sheets.','At the end, both players sign both score sheets and write the result.']),'In tournaments')+
 card('A filled-in example',tbl(['No.','White','Black'],[['1','e4','e5'],['2','Nf3','Nc6'],['3','Bc4','Bc5'],['4','O-O','Nf6'],['5','d3','d6'],['6','c3','O-O']]))+
 '<p class="tip"><b>Need score sheets?</b> Free printable score sheets (A4 and US Letter) are on our shop page, and the Tournament Ready toolkit has two more.</p>')
B=chess.Board()
for m in 'e4 e5 Nf3 Nc6 Bc4 Bc5 O-O Nf6 d3 d6 c3 O-O'.split(): B.push_san(m)

# practice
SQ=[chess.C3,chess.F6,chess.H1,chess.A7]
d.page('<p class="ans-kicker">Section 7</p><h2 class="h2">Practice 1: name the squares</h2><p class="lead">Write the name of the highlighted square under each board. The first two boards are seen from White\'s side, the last two from Black\'s side.</p><div class="dg">'+
 ''.join(f'<div class="ex">{bd(EMPTY,orient=(chess.WHITE if i<2 else chess.BLACK),fill={s:"#fde68a"})}<p><b>{i+1}.</b> The square is: ______</p></div>' for i,s in enumerate(SQ))+'</div>')
EX=[('rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1','e2e4','e4'),('rnbqkbnr/pppp1ppp/8/4p3/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2','g1f3','Nf3'),
 ('rnbqkbnr/ppp1pppp/8/3p4/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2','e4d5','exd5'),('r1bqk1nr/pppp1ppp/2n5/2b1p3/2B1P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 4 4','e1g1','O-O'),
 ('rnbqkbnr/ppp2pp1/3p3p/4p3/2B1P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 0 4','c4f7','Bxf7+'),('8/4P1k1/8/8/8/8/5K2/8 w - - 0 1','e7e8q','e8=Q')]
for f,u,s in EX: check(f,u,s)
d.page('<h2 class="h2">Practice 2: write the move</h2><p class="lead">The arrow shows White\'s move. Write it in algebraic notation. Remember x for captures, + for check and the special signs for castling and promotion.</p><div class="dg">'+
 ''.join(f'<div class="ex">{bd(f,arrows=[A(u[:2],u[2:4])])}<p><b>{i+1}.</b> White plays: ______</p></div>' for i,(f,u,s) in enumerate(EX))+'</div>')
G='1.e4 e5 2.Nf3 Nc6 3.Bc4 Nd4 4.Nxe5 Qg5 5.Nxf7 Qxg2 6.Rf1 Qxe4+ 7.Be2 Nf3#'
b=chess.Board()
for m in [x for x in G.split() if not x[0].isdigit() or '.' not in x]+[x.split('.')[1] for x in G.split() if '.' in x]: pass
gb=chess.Board()
for tok in G.replace('.',' ').split():
    if not tok.isdigit(): gb.push_san(tok)
assert gb.is_checkmate()
d.page('<h2 class="h2">Practice 3: read a game</h2><p class="lead">Set up a board and play through this short game. It is a famous trap. Then answer the questions.</p>'+
 card('The game',f'<p class="p" style="font-size:11pt"><b>{G}</b></p>')+
 card('Questions',f'''<p class="p">1. Which piece did Black move on move 3?</p>{lines(1)}<p class="p">2. On move 4, what did White capture, and with which piece?</p>{lines(1)}
<p class="p">3. What does the + after 6...Qxe4+ mean?</p>{lines(1)}<p class="p">4. On which square did the game end, and what does # mean?</p>{lines(1)}<p class="p">5. Who won? Write the result in notation.</p>{lines(1)}'''))
ans_sq=', '.join(f'{i+1}. {chess.square_name(s)}' for i,s in enumerate(SQ))
ans_mv=', '.join(f'{i+1}. {s}' for i,(f,u,s) in enumerate(EX))
d.page('<p class="ans-kicker">Section 8</p><h2 class="h2">Answers</h2>'+
 card('Practice 1: name the squares',P(ans_sq+'. On boards 3 and 4 the board is seen from Black\'s side, but the square names do not change.'))+
 card('Practice 2: write the move',P(ans_mv+'. Number 4 is kingside castling, written with capital letter O. Number 5 captures on f7 with check.'))+
 card('Practice 3: read a game',bl(['1. The knight from c6 went to d4: 3...Nd4.','2. White\'s knight captured the pawn on e5: 4.Nxe5.','3. The + means check: the black queen took on e4 and attacked White\'s king.','4. The game ended with the knight move to f3, checkmate (#). White\'s king on e1 is attacked and has no escape: e2 is blocked by White\'s own bishop.','5. Black won: 0-1.']))+
 '<div style="max-width:70mm;margin:4mm auto 0">'+bd(gb.fen(),last=gb.peek())+'<p class="small" style="text-align:center">The final position after 7...Nf3#.</p></div>')

sec(d,9,'Other notations you may see','Algebraic notation is the standard today, but you may meet these too.',
 card('Figurine notation',P('Books in many countries use small piece pictures instead of letters: ♘f3 means Nf3. It works in every language.'))+
 card('Descriptive notation (old books)',P('Older English books name squares from each player\'s side and use piece names for files: <b>P-K4</b> means "pawn to king four", which is e4 for White and e5 for Black. You only need it for old books; modern books and tournaments use algebraic notation.'))+
 card('PGN',P('PGN (Portable Game Notation) is the file format chess programs use to save games. It is ordinary algebraic notation plus details such as the players, event and result. You can download PGN files of our blog games and open them in Lichess or any chess app.'))+
 card('FEN',P('FEN describes one position in a single line of text, for example <b>rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1</b> for the starting position. ChessDepth AI can make a FEN for you from a screenshot.')))
closing(d,[("ChessDepth's Opening Principles Guidebook",'The rules for the first ten moves, with examples, famous traps and a quiz. Free.','chessdepth.in/shop')])
d.render('/tmp/notation.html'); to_pdf('/tmp/notation.html','/home/claude/site/repo/downloads/chessdepth-notation-helpbook.pdf')
