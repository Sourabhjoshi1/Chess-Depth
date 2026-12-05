# ChessDepth's Opening Principles Guidebook (free). python3 openings.py
from common import *
import chess, chess.svg
d=Doc("ChessDepth's Opening Principles Guidebook",CSS)
def play(s):
    b=chess.Board()
    for t in s.replace('.',' ').split():
        if not t.isdigit(): b.push_san(t)
    return b
def bd(b,arrows=(),fill=None,orient=chess.WHITE,last=True):
    return f'<div class="pz-board">{board_svg(b.fen(),orient=orient,arrows=arrows,fill=fill,lastmove=(b.peek() if last and b.move_stack else None),size=300)}</div>'
def A(a,c,col='#0d9488cc'): return chess.svg.Arrow(chess.parse_square(a),chess.parse_square(c),color=col)
def ok(b,sans):
    for s in sans: b.parse_san(s)
CEN={chess.D4:'#99f6e4',chess.E4:'#99f6e4',chess.D5:'#99f6e4',chess.E5:'#99f6e4'}

cover(d,'♗','Free guidebook','Opening<br>Principles',
 'The rules for the first ten moves: control the centre, develop your pieces, keep your king safe, with examples, famous traps and a quiz',
 ['The centre','Development','King safety','Common mistakes','Traps + quiz'],'For beginners and improving players up to about 1400')
intro(d,'You do not need to memorise long opening lines to play the opening well. If you follow a few simple principles, you will get a good position in almost every game, and you will understand any opening you meet. This guidebook explains those principles with real positions.',
 [('Read the principles','Sections 1 to 5. Set up each example on a board and play through it.'),('Learn the traps','Section 6 shows what happens when the principles are ignored.'),
  ('Follow a model game','Section 7 shows a whole opening played by the principles.'),('Test yourself','Use the checklist in your games and try the quiz in section 9.')],
 [('Three goals of the opening','What you are trying to do'),('Control the centre','Why d4, e4, d5 and e5 matter'),('Develop your pieces','Knights and bishops out, quickly'),
  ('Castle early','King safety and connecting the rooks'),('Common mistakes','Early queen, too many pawn moves, pawn grabbing'),('Famous traps','Fool\'s Mate, Scholar\'s Mate, Légal\'s Mate'),
  ('A model opening','Every move explained'),('Your first-ten-moves checklist','Use it in every game'),('Quiz and answers','Four positions to test yourself')])

sec(d,1,'Three goals of the opening','The opening is roughly the first 10 to 15 moves. In that time, try to reach these three goals, ideally before your opponent does.',
 '<div class="sym" style="grid-template-columns:1fr 1fr 1fr">'+''.join(f'<div><b>{a}</b>{b}</div>' for a,b in [('1. Centre','Put pawns and pieces where they control the middle of the board.'),('2. Development','Bring your knights and bishops off the back rank, onto good squares.'),('3. King safety','Castle, so your king is safe and your rooks can join the game.')])+'</div>'+
 card('Why these goals?',bl(['Pieces in the centre control more squares and can move to either side quickly.','Every move spent developing is a move closer to attack or defence. A player who is "ahead in development" usually has the better game.','A king left in the middle often gets attacked once the centre opens.']))+
 card('Time matters: the idea of a "tempo"',P('A tempo is one move of time. If you move a piece twice when once was enough, or your opponent chases your piece away while developing, you lose a tempo. In the opening, every tempo counts.'))+
 '<p class="tip"><b>Simple test:</b> after about 10 moves, count your developed pieces (knights and bishops off their starting squares) and check if you have castled. Do the same for your opponent. Who is ahead?</p>')

b1=play('1.e4 e5 2.Nf3')
sec(d,2,'Control the centre','The four central squares are d4, e4, d5 and e5. Pawns and pieces that control them make your position strong.',
 '<div class="cols"><div>'+bd(play('1.e4 e5'),fill=CEN)+'<p class="small" style="text-align:center">The four centre squares, after 1.e4 e5.</p></div><div>'+
 card('How to control the centre',bl(['Start with a centre pawn: <b>1.e4</b> or <b>1.d4</b>. Both open lines for your bishop and queen.','Knights on f3 and c3 (or f6 and c6 for Black) attack the centre.','Try to have two pawns in the centre if your opponent allows it, for example e4 and d4.','Control can also come from a distance: a bishop on c4 aims at d5, for example.']))+'</div></div>'+
 card('Knights belong near the centre',P('A knight in the centre can reach up to 8 squares. A knight on the edge reaches only 4, and in the corner only 2. That is why chess coaches say: <b>"A knight on the rim is dim."</b> Develop knights to f3 and c3 (f6 and c6), not to h3 or a3.'))+
 '<div class="cols"><div>'+bd(b1,arrows=[A('f3','e5')])+'<p class="small" style="text-align:center">2.Nf3 develops a piece and attacks the e5 pawn at the same time.</p></div>'+card('Best moves do two jobs',P('The strongest opening moves often develop a piece and attack or defend the centre at once. 2.Nf3 develops, controls d4 and attacks e5. Black answers 2...Nc6, which develops and defends e5.'))+'</div>')

b2=play('1.e4 e5 2.Nf3 Nc6 3.Bc4 Bc5')
sec(d,3,'Develop your pieces','Bring your knights and bishops into play quickly. Pieces on the back rank are not helping.',
 '<div class="cols"><div>'+bd(b2)+'<p class="small" style="text-align:center">After 1.e4 e5 2.Nf3 Nc6 3.Bc4 Bc5: both sides have developed two pieces.</p></div><div>'+
 card('Rules of thumb',bl(['<b>Knights before bishops.</b> It is usually clear where knights belong (f3, c3). Bishops can wait a move to choose the best square.','<b>Move each piece once</b> in the opening, unless you win material or must escape an attack.','<b>Develop towards the centre</b> and towards your opponent\'s king.','<b>Don\'t block your centre pawns</b> with your bishops (for example a bishop on d3 in front of the d2 pawn).']))+'</div></div>'+
 card('Develop with a purpose',P('Every new piece should do something: control a centre square, attack a weakness, prepare castling or defend. Ask yourself: "What does this move do?" If the answer is "nothing much", look for a better move.'))+
 '<p class="tip"><b>Count your moves:</b> in a good opening, White usually develops both knights, both bishops and castles within the first 7 to 10 moves.</p>')

b3=play('1.e4 e5 2.Nf3 Nc6 3.Bc4 Bc5 4.c3 Nf6 5.d3 d6 6.O-O O-O')
sec(d,4,'Castle early','Castling moves your king to safety and brings a rook towards the centre, both in one move.',
 '<div class="cols"><div>'+bd(b3)+'<p class="small" style="text-align:center">Both sides have castled kingside and are ready for the middlegame.</p></div><div>'+
 card('Why castle early?',bl(['The king is safer behind a wall of pawns on the side.','The rook moves from the corner towards the centre.','Once the centre opens, a king on e1 or e8 can be attacked by rooks and the queen.']))+'</div></div>'+
 card('Castling rules (a reminder)',bl(['The king and that rook must not have moved before.','No pieces between the king and the rook.','The king cannot castle out of check, through a square attacked by the opponent, or into check.','Castle kingside (O-O) or queenside (O-O-O). Kingside is quicker because fewer pieces are in the way.']))+
 card('After castling: connect the rooks',P('Your rooks are "connected" when no pieces stand between them on the back rank. Then they protect each other and can move to open files. Connecting the rooks, usually by moving the queen off the back rank, is the last step of a good opening.')))

sec(d,5,'Common mistakes','These mistakes break the principles. Young players make them often, and stronger opponents punish them.',
 '<div class="cols"><div>'+bd(play('1.e4 e5 2.Qh5 Nc6 3.Bc4 g6 4.Qf3 Nf6'))+'<p class="small" style="text-align:center">1.e4 e5 2.Qh5 Nc6 3.Bc4 g6 4.Qf3 Nf6: the white queen has moved twice; Black has developed two knights.</p></div><div>'+
 card('1. Bringing the queen out early',P('The queen is your most valuable piece, so your opponent can chase it with less valuable pieces and develop at the same time. Here Black gained time while the queen moved around. Develop knights and bishops first; the queen usually comes out after them.'))+'</div></div>'+
 card('2. Too many pawn moves',P('Pawn moves like h3, a3, h6 or a6 in the first few moves do not develop anything. One or two centre pawn moves are enough to free your pieces.'))+
 card('3. Weakening your king',P('The f-pawn and g-pawn protect your king. Moving them early (especially f3 or f6) opens a path to your king, as Fool\'s Mate on the next page shows.'))+
 card('4. Grabbing pawns and falling behind',P('Winning a pawn is good, but not if you spend many moves doing it while your opponent develops and attacks. Ask: "Is it safe, and what does my opponent get for it?"')))

f1=play('1.f3 e5 2.g4 Qh4#'); f2=play('1.e4 e5 2.Bc4 Nc6 3.Qh5 Nf6 4.Qxf7#'); f3=play('1.e4 e5 2.Nf3 d6 3.Bc4 Bg4 4.Nc3 g6 5.Nxe5 Bxd1 6.Bxf7+ Ke7 7.Nd5#')
for x in (f1,f2,f3): assert x.is_checkmate()
sec(d,6,'Famous traps','Each of these short games ends in checkmate because one side ignored the opening principles. Play them through on a board.',
 '<div class="dg" style="grid-template-columns:1fr 1fr 1fr;gap:3mm 4mm">'+
 ''.join(f'<div class="ex"><div style="font-size:0">{bd(b)}</div><p><b>{t}</b><br>{m}</p><p>{c}</p></div>' for b,t,m,c in [
  (f1,"Fool's Mate",'1.f3 e5 2.g4 Qh4#','The fastest checkmate. White moved the f- and g-pawns and opened the diagonal to the king.'),
  (f2,"Scholar's Mate",'1.e4 e5 2.Bc4 Nc6 3.Qh5 Nf6?? 4.Qxf7#','The queen and bishop attack f7, the weakest square near the king. 3...g6 or 3...Qe7 defends.'),
  (f3,"Légal's Mate",'1.e4 e5 2.Nf3 d6 3.Bc4 Bg4 4.Nc3 g6? 5.Nxe5! Bxd1?? 6.Bxf7+ Ke7 7.Nd5#','Black grabbed the queen, but White\'s developed pieces deliver mate.')])+'</div>'+
 card('Lessons from the traps',bl(['Protect the f7 square (f2 for White). Early on it is defended only by the king.','Do not weaken your king with early f- and g-pawn moves.','Developed pieces beat greedy ones: Légal\'s Mate shows three minor pieces beating a lone queen.','When your opponent brings the queen out early, look for a move that develops and attacks it.']))+
 '<p class="warn">Don\'t rely on traps yourself. Against a careful opponent, an early queen attack like Scholar\'s Mate just loses time. Play by the principles instead.</p>')

MG=[('1.e4','A centre pawn. It controls d5 and opens lines for the queen and the f1 bishop.'),('1...e5','Black claims the centre too.'),
 ('2.Nf3','Develops a knight towards the centre and attacks e5.'),('2...Nc6','Develops and defends e5.'),
 ('3.Bc4','Develops the bishop to an active square, aiming at f7.'),('3...Bc5','Black does the same, aiming at f2.'),
 ('4.c3','Prepares d4 to build a big centre.'),('4...Nf6','Develops and attacks the e4 pawn.'),
 ('5.d3','Defends e4 and opens the c1 bishop. (5.d4 is the sharper choice.)'),('5...d6','Supports e5 and opens the c8 bishop.'),
 ('6.O-O','King to safety. The rook comes to f1.'),('6...O-O','Black castles too. Both sides have a healthy position.')]
mb=play(' '.join(m for m,_ in MG))
sec(d,7,'A model opening','This is the Italian Game, a classic opening that follows every principle. Each move is explained.',
 tbl(['Move','Why'],[[f'<b>{m}</b>',w] for m,w in MG])+'<div class="cols" style="margin-top:4mm"><div>'+bd(mb)+'</div>'+
 card('Count after 6 moves',bl(['Both sides: two minor pieces developed each.','Both sides: one centre pawn on e4 or e5, supported.','Both sides: castled.','Next steps: bring out the c1 and c8 bishops, connect the rooks and make a plan.']))+'</div>')

d.page('<p class="ans-kicker">Section 8</p><h2 class="h2">Your first-ten-moves checklist</h2><p class="lead">Before each move in the opening, run through these questions. Print this page and keep it with your score sheets.</p>'+
 card('Before every opening move',ck(['Did my opponent\'s last move attack anything or threaten anything?','Does my move help control the centre?','Does it develop a new piece, or is it the same piece again?','Is the piece safe on its new square?','Am I bringing my queen out too early?','Am I making a pawn move I don\'t need?','Can I castle soon? If not, what is in the way?']),'Every move')+
 card('After the opening: score yourself (one point each)',tbl(['Question','Me','Opponent'],[[q,'',''] for q in ['At least one centre pawn on the 4th rank (5th for Black)','Both knights developed','Both bishops developed','Castled','Rooks connected','Queen not chased around','No pieces lost']]).replace('<td></td>','<td style="width:22mm"></td>')))

Q=[(play(''),'White to move','a) 1.h4  b) 1.e4  c) 1.Na3',['h4','e4','Na3'],'b) <b>1.e4</b>. It controls the centre and opens lines for the bishop and queen. 1.h4 does not help the centre, and a knight on a3 is on the rim.'),
 (play('1.e4 e5'),'White to move','a) 2.Qh5  b) 2.Nf3  c) 2.a3',['Qh5','Nf3','a3'],'b) <b>2.Nf3</b>. It develops a piece and attacks e5. 2.Qh5 brings the queen out early, and 2.a3 develops nothing.'),
 (play('1.e4 e5 2.Nf3 Nc6 3.Bc4'),'Black to move','a) 3...Qf6  b) 3...h6  c) 3...Nf6',['Qf6','h6','Nf6'],'c) <b>3...Nf6</b> (3...Bc5 is also good). It develops and attacks e4. 3...Qf6 brings the queen out early and takes the f6 square from the knight; 3...h6 develops nothing.'),
 (play('1.e4 e5 2.Nf3 Nc6 3.Bc4 Bc5 4.c3 Nf6 5.d3 d6'),'White to move','a) 6.O-O  b) 6.h3  c) 6.Ng5',['O-O','h3','Ng5'],'a) <b>6.O-O</b>. White has developed two pieces and can now castle to safety. 6.h3 is a slow pawn move, and 6.Ng5 moves the same knight again with no real threat.')]
for b,_,_,opts,_ in Q: ok(b,opts)
d.page('<p class="ans-kicker">Section 9</p><h2 class="h2">Quiz: which move follows the principles?</h2><p class="lead">Choose the best move in each position using the opening principles. Answers are on the next page.</p><div class="dg">'+
 ''.join(f'<div class="ex">{bd(b,orient=b.turn,last=False)}<p><b>{i+1}. {t}</b><br>{o}</p></div>' for i,(b,t,o,_,_) in enumerate(Q))+'</div>')
d.page('<h2 class="h2">Quiz answers</h2>'+''.join(card(f'Question {i+1}',P(a)) for i,(_,_,_,_,a) in enumerate(Q))+
 '<p class="tip"><b>Want to know the openings themselves?</b> Our free <b>Opening Basics</b> PDF explains 21 major openings from both sides, and the Chess Lab has interactive opening lessons at chessdepth.in/lab.</p>')
closing(d,[('Opening Basics: every major opening from both sides','21 openings, each with main moves, ideas for both sides and a trap. Free.','chessdepth.in/shop')])
d.render('/tmp/openings.html'); to_pdf('/tmp/openings.html','/home/claude/site/repo/downloads/chessdepth-opening-principles.pdf')
