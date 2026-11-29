# Chess Brain Teasers. python3 teasers.py
import json, chess
from lib import *
CSS='''
.tz{display:grid;grid-template-columns:1fr 1fr;gap:6mm;margin-top:5mm}
.t{background:#f9fafb;border-radius:3mm;padding:4.5mm 5mm;display:flex;flex-direction:column}
.t.wide{grid-column:span 2}
.t-h{display:flex;align-items:center;gap:2.5mm}
.t-n{display:inline-flex;align-items:center;justify-content:center;min-width:8mm;height:8mm;border-radius:2mm;background:linear-gradient(135deg,#4f46e5,#7c3aed);color:#fff;font-weight:800;font-size:10.5pt}
.t-h h3{font-size:11pt}
.t-stars{margin-left:auto;color:#f59e0b;font-size:9pt;letter-spacing:.5mm}
.t p{font-size:9.2pt;color:#374151;line-height:1.55;margin-top:2.5mm}
.t svg{width:56mm;height:56mm;display:block;margin:3mm auto 0}
.ans-line{font-size:8pt;color:#9ca3af;margin-top:auto;padding-top:3mm;border-bottom:1px dashed #d1d5db;padding-bottom:1mm}
.grid6{border-collapse:collapse;margin:4mm auto 0}
.grid6 td{width:11mm;height:11mm;border:1px solid #c7d2fe;text-align:center;font-weight:700;font-size:11pt;color:#3730a3}
.grid6 tr:nth-child(odd) td:nth-child(even),.grid6 tr:nth-child(even) td:nth-child(odd){background:#eef0fb}
.grid6.sm td{width:7.5mm;height:7.5mm;font-size:8pt}
.ans{display:grid;gap:3mm;margin-top:4mm}
.a{display:flex;gap:4mm;background:#f9fafb;border-radius:3mm;padding:3mm 4mm;align-items:flex-start}
.a svg{width:30mm;height:30mm;flex-shrink:0}
.a p{font-size:8.8pt;color:#374151;line-height:1.5}
.a b.k{color:#4338ca}
.fact{border-left:4px solid #f59e0b;background:#fffbeb;border-radius:0 3mm 3mm 0;padding:3.5mm 4.5mm;margin-top:5mm;font-size:8.8pt;color:#78350f;line-height:1.5}
'''
d=Doc('Chess Brain Teasers', CSS)
d.page(f'''<div class="cover-inner">
  <div class="cover-top">{LOGO}<span>ChessDepth Academy</span></div>
  <div class="cover-glyph">♛</div>
  <p class="cover-kicker">Puzzle book</p>
  <h1 class="cover-title">Chess Brain<br>Teasers</h1>
  <p class="cover-sub">25 puzzles beyond the game: knight's tours, the eight queens, counting challenges and the shortest games ever possible</p>
  <ul class="cover-topics"><li>Knight puzzles</li><li>Knight's tours</li><li>Queens &amp; peaceful pieces</li><li>Chess counting</li><li>Record games</li></ul>
  <p class="cover-level">For curious players aged 8 and up, and anyone who loves maths and logic</p>
  <p class="cover-url">chessdepth.in</p>
</div>''','cover',False)
d.page('''<h2 class="h2">How to use this book</h2>
<p class="lead">These puzzles use the chessboard and the way the pieces move, but you don't need to be a strong player to solve them. You need patience, logic and a pencil. Strong players love them too: they train visualisation, the skill of seeing the board in your head.</p>
<div class="steps">
 <div class="step"><b>1</b><div><h3>Use a board</h3><p>Set up a real board or a printed one. Move the pieces around while you think: that is allowed here.</p></div></div>
 <div class="step"><b>2</b><div><h3>Stars show difficulty</h3><p>★ warm-up, ★★ needs some thought, ★★★ a real challenge. Start where you like.</p></div></div>
 <div class="step"><b>3</b><div><h3>Write it down</h3><p>Write your answer on the line under each teaser before you check the answers at the back.</p></div></div>
 <div class="step"><b>4</b><div><h3>Ask "why?"</h3><p>The answers explain the idea, not just the number. The idea is what you will use again.</p></div></div>
</div>
<div class="two">
 <div class="box"><h3>Square names</h3><ul class="plain"><li>Files (columns) are a to h, from left to right on White's side.</li><li>Ranks (rows) are 1 to 8, from White's side.</li><li>a1 is the bottom-left corner, h8 the top-right.</li></ul></div>
 <div class="box"><h3>What's inside</h3><ol class="toc">
 <li><span class="toc-n">1</span><span class="toc-t">Knight puzzles</span><span class="toc-p">1–6</span></li>
 <li><span class="toc-n">2</span><span class="toc-t">Knight's tours</span><span class="toc-p">7–8</span></li>
 <li><span class="toc-n">3</span><span class="toc-t">Queens and peaceful pieces</span><span class="toc-p">9–15</span></li>
 <li><span class="toc-n">4</span><span class="toc-t">Chess counting</span><span class="toc-p">16–20</span></li>
 <li><span class="toc-n">5</span><span class="toc-t">Record games and routes</span><span class="toc-p">21–25</span></li></ol></div>
</div>
<p class="fact"><b>Did you know?</b> Puzzles like these have been studied for centuries. The mathematician Leonhard Euler wrote about knight's tours in the 1750s, and the eight queens puzzle was published in 1848.</p>''')

T=[]  # (n, title, stars, text, svg_or_html, wide)
def B(fen, fill=None, arrows=(), orient=True): return board_svg(fen, orient=orient, fill=fill, arrows=arrows, size=260)
sq=chess.parse_square
def only(pieces):
    b=chess.Board(None)
    for s,p in pieces: b.set_piece_at(sq(s), chess.Piece.from_symbol(p))
    return b.fen()
HL='#fde68a'
T.append(('The long journey','★','A knight stands on a1. What is the smallest number of moves it needs to reach h8?', B(only([('a1','N')]),{sq('h8'):HL})))
T.append(('The tricky neighbour','★★','Now the knight wants to go from a1 to b2, the square right next to it diagonally. How many moves does it need? Guess first, then work it out.', B(only([('a1','N')]),{sq('b2'):HL})))
T.append(('Odd or even?','★★','Can a knight go from a1 to h8 in <b>exactly 7</b> moves? (Moving back and forth is allowed.) Explain why or why not. Hint: look at the colour of the squares.', B(only([('a1','N')]),{sq('h8'):HL})))
T.append(('The farthest square','★★','From a1, which square of the board takes a knight the <b>most</b> moves to reach? How many?', B(only([('a1','N')]))))
T.append(('Knight in the middle','★','A knight on d4 has 8 possible moves. How many different squares can it reach in exactly <b>two</b> moves (not counting squares it could reach in one move or d4 itself)?', B(only([('d4','N')]))))
T.append(('Corner knight','★','A knight in the corner (a1) has only 2 moves; on d4 it has 8. How many squares on the whole board give a knight exactly <b>8</b> moves?', B(only([('a1','N'),('d4','N')]))))
tours=[json.load(open('/home/claude/newpdf/tour6.json')),json.load(open('/home/claude/newpdf/tour6b.json'))]
def grid6(tr, full=False, sm=False):
    N=tr['N']; inv={int(v):int(k) for k,v in tr['clues'].items()}; full_inv={s:i+1 for i,s in enumerate(tr['sol'])}
    rows=''
    for r in range(N-1,-1,-1):
        rows+='<tr>'+''.join(f'<td>{(full_inv[r*N+c] if full else inv.get(r*N+c,""))}</td>' for c in range(N))+'</tr>'
    return f'<table class="grid6{" sm" if sm else ""}">{rows}</table>'
T.append(('Knight\'s tour A','★★★','A knight starts on the square marked 1 and visits <b>every</b> square of this 6×6 board exactly once, ending on 36. Each number is one knight move from the number before it. Fill in the missing numbers. There is only one answer.', grid6(tours[0])))
T.append(('Knight\'s tour B','★★★','Same rules, a different tour. Start at 1 and fill in the missing numbers so that each one is a knight move from the one before. There is only one answer.', grid6(tours[1])))
q3=only([('a1','Q'),('e2','Q'),('h3','Q')])
T.append(('Eight queens','★★★','Place 8 queens so that no queen attacks another (no two on the same rank, file or diagonal). Three are already placed. Add the other five. There is only one way to do it.', B(q3)))
T.append(('How many ways?','★★','Without any queens placed in advance, how many different ways are there to put 8 queens on the board so that none attacks another? Guess: about 10, about 100 or about 1,000?', B(chess.Board(None).fen())))
T.append(('Five queens rule the board','★★★','Place just <b>5</b> queens so that every square of the board is either attacked or occupied by a queen. Hint: none of the queens is on the edge of the board.', B(chess.Board(None).fen())))
T.append(('Peaceful kings','★★','What is the largest number of white kings you can place on the board so that no king touches another (not even diagonally)?', B(only([('a1','K'),('c1','K')]))))
T.append(('Peaceful bishops','★★★','What is the largest number of bishops you can place so that no bishop attacks another? Bishops of both square colours are allowed.', B(only([('a1','B'),('b1','B')]))))
T.append(('Peaceful knights','★★','What is the largest number of knights you can place so that no knight attacks another? Hint: think about the colour of the squares.', B(only([('a1','N'),('a3','N')]))))
T.append(('Peaceful rooks','★★','You can place 8 rooks so that none attacks another. In how many different ways can you do it?', B(only([('a1','R'),('b2','R'),('c3','R'),('d4','R'),('e5','R'),('f6','R'),('g7','R'),('h8','R')]))))
T.append(('Hidden squares','★★','The board has 64 small squares. How many squares of <b>all sizes</b> can you find on it (1×1, 2×2 and so on up to the whole 8×8 board)?', B(chess.Board(None).fen(), {s:HL for s in [sq('a1'),sq('b1'),sq('a2'),sq('b2')]})))
T.append(('Hidden rectangles','★★★','And how many rectangles of all sizes are there (squares count as rectangles too)? Hint: a rectangle is chosen by picking two of the 9 vertical lines and two of the 9 horizontal lines.', B(chess.Board(None).fen(), {s:HL for s in [sq('c3'),sq('d3'),sq('e3')]})))
T.append(('The first move','★','In the starting position, how many different first moves can White play?', B(chess.STARTING_FEN)))
T.append(('One move each','★★','White plays a first move and Black replies. How many different ways can this happen?', B(chess.STARTING_FEN)))
T.append(('Queen power','★','On an empty board, how many squares does a queen on d4 attack? And a queen in the corner on a1?', B(only([('d4','Q')]))))
T.append(('The fastest checkmate','★','Find the shortest possible game that ends in checkmate. Black gives mate on move 2. (It is called Fool\'s Mate.)', B(chess.STARTING_FEN)))
T.append(('White mates on move 3','★★','Find a game where <b>White</b> gives checkmate on move 3, with the queen. Black has to help by playing badly!', B(chess.STARTING_FEN)))
loyd='5bnr/4p1pq/4Qpkr/7p/7P/4P3/PPPP1PP1/RNB1KBNR b KQ - 2 10'
T.append(('Stalemate in ten','★★★','In this position Black is to move but is not in check and has no legal move: stalemate, after only 10 moves by each side! Sam Loyd found it. Can you find the moves that lead here?', B(loyd, orient=True)))
T.append(('The rook\'s grand tour','★★','A rook starts on a1 and must pass over <b>every</b> square of the board. Show a route that does it in only 15 moves.', B(only([('a1','R')]))))
T.append(('Colour puzzle','★','A bishop starts on c1. Can it ever reach h3? Can it reach h6? Explain why.', B(only([('c1','B')]),{sq('h3'):HL,sq('h6'):HL})))

secs={1:('Knight puzzles','The knight is the only piece that jumps. Its L-shaped move hides some surprises.'),7:('Knight\'s tours','Can a knight visit every square exactly once? These puzzles are smaller boards to fill in.'),9:('Queens and peaceful pieces','Place pieces so that they rule the board, or so that they leave each other in peace.'),16:('Chess counting','The chessboard is full of numbers. Count carefully!'),21:('Record games and routes','The fastest checkmates, a famous stalemate, a rook\'s tour and a colour puzzle.')}
starts=sorted(secs)
for si,st in enumerate(starts):
    en=starts[si+1]-1 if si+1<len(starts) else len(T)
    items=list(range(st,en+1)); first=True
    while items:
        take=items[:2] if first else items[:4]; items=items[len(take):]
        head=f'<div class="sec-head"><div class="sec-n">{si+1}</div><div><h2 class="h2">{secs[st][0]}</h2><p>{secs[st][1]}</p></div></div>' if first else ''
        cards=''.join(f'<div class="t"><div class="t-h"><span class="t-n">{n}</span><h3>{T[n-1][0]}</h3><span class="t-stars">{T[n-1][1]}</span></div><p>{T[n-1][2]}</p>{T[n-1][3]}<p class="ans-line">Answer:</p></div>' for n in take)
        d.page(f'{head}<div class="tz">{cards}</div>'); first=False
# answers
def AB(fen,fill=None,arrows=()): return board_svg(fen, orient=True, fill=fill, arrows=arrows, size=200)
sol8=[0,4,7,5,2,6,1,3]
q8=only([(chess.square_name(r*8+c),'Q') for r,c in enumerate(sol8)])
kings=only([(chess.square_name(r*8+f),'K') for r in range(0,8,2) for f in range(0,8,2)])
bish=only([(chess.square_name(chess.A1+f),'B') for f in range(8)]+[(chess.square_name(chess.A8+f),'B') for f in range(1,7)])
knights=only([(chess.square_name(s),'N') for s in range(64) if (s%8+s//8)%2==1][:32])
five=only([(x,'Q') for x in ['b2','c2','f2','d5','e6']])
A=[
 ('6 moves.','For example a1–b3–c5–d7–f8–g6–h8. Each knight move changes the file and rank by 3 in total, and h8 is 7 files plus 7 ranks away (14), so at least 5 moves are needed; and by the colour rule in teaser 3 the number must be even, so 6.',None),
 ('4 moves!','b2 is right next to a1, but it is one of the hardest squares to reach. For example a1–c2–e3–c4–b2. Try shorter routes on a board: from a1 the knight only has b3 and c2, and from neither of them can it reach b2 in two more moves.',None),
 ('No.','Every knight move goes from a light square to a dark square or the other way round. a1 and h8 are both dark, so the knight needs an <b>even</b> number of moves to get from one to the other. 7 is odd, so it is impossible.',None),
 ('h8, the opposite corner: 6 moves.','Every other square can be reached from a1 in 5 moves or fewer.',None),
 ('26 squares.','From d4 the knight reaches 8 squares in one move. In two moves it can reach 26 new squares (plus d4 itself and some of the one-move squares again, which don\'t count).',None),
 ('16 squares.','The knight has all 8 moves on the 16 squares of the centre block c3 to f6. On every other square some of its moves would leave the board.',None),
 ('Tour A.','The full tour is shown here. Check it: each number is a knight move from the one before.',grid6(tours[0],True,True)),
 ('Tour B.','The full tour is shown here.',grid6(tours[1],True,True)),
 ('Queens on a1, e2, h3, f4, c5, g6, b7 and d8.','Every rank and file has exactly one queen, and no two share a diagonal.',AB(q8)),
 ('92 ways.','There are 92 solutions in all. If you count solutions that are just reflections or rotations of each other as the same, there are 12 different patterns.',None),
 ('Queens on b2, c2, f2, d5 and e6.','Together they attack or stand on all 64 squares. Five is the smallest number of queens that can do this.',AB(five)),
 ('16 kings.','Put a king on every other square of every other rank, for example on a1, c1, e1, g1, a3, c3 and so on. Divide the board into 16 blocks of 2×2 squares: each block can hold only one king, so 16 is the most.',AB(kings)),
 ('14 bishops.','For example, all 8 squares of the first rank and the 6 middle squares of the eighth rank (b8 to g8). 14 is the most possible.',AB(bish)),
 ('32 knights.','Put a knight on every square of one colour. A knight always attacks squares of the other colour, so knights on the same colour never attack each other.',AB(knights)),
 ('40,320 ways.','The rook on the first rank has 8 files to choose from, the next one 7, then 6 and so on: 8 × 7 × 6 × 5 × 4 × 3 × 2 × 1 = 40,320.',None),
 ('204 squares.','64 squares of 1×1, 49 of 2×2, 36 of 3×3, 25 of 4×4, 16 of 5×5, 9 of 6×6, 4 of 7×7 and 1 of 8×8: 64 + 49 + 36 + 25 + 16 + 9 + 4 + 1 = 204.',None),
 ('1,296 rectangles.','There are 9 vertical lines, and 36 ways to choose two of them. The same for the horizontal lines. 36 × 36 = 1,296.',None),
 ('20 moves.','Each of the 8 pawns can move one or two squares (16 moves), and each knight has two moves (4 moves).',None),
 ('400 ways.','White has 20 first moves, and after any of them Black also has 20 replies: 20 × 20 = 400.',None),
 ('27 squares from d4, and 21 from a1.','From d4: 7 along the rank, 7 along the file and 13 on the two diagonals. From a1: 7 + 7 + 7.',None),
 ('1.f3 e5 2.g4 Qh4#','Other move orders work too, such as 1.g4 e5 2.f4 Qh4# or 1.f4 e6 2.g4 Qh4#. The idea is always to open the e1–h4 diagonal.',AB('rnb1kbnr/pppp1ppp/8/4p3/6Pq/5P2/PPPPP2P/RNBQKBNR w KQkq - 1 3',arrows=[chess.svg.Arrow(sq('h4'),sq('e1'),color='#dc2626aa')])),
 ('For example 1.e4 g5 2.Nc3 f5 3.Qh5#','Black weakened the e8–h5 diagonal with ...f5 and ...g5. There are other move orders, such as 1.e4 f6 2.d4 g5 3.Qh5#.',AB('rnbqkbnr/ppppp2p/8/5ppQ/4P3/2N5/PPPP1PPP/R1B1KBNR b KQkq - 1 3')),
 ('1.e3 a5 2.Qh5 Ra6 3.Qxa5 h5 4.h4 Rah6 5.Qxc7 f6 6.Qxd7+ Kf7 7.Qxb7 Qd3 8.Qxb8 Qh7 9.Qxc8 Kg6 10.Qe6','Stalemate. The white queen eats almost the whole black army, and Black\'s own pieces block every move.',None),
 ('Snake across the board.','a1–h1, h2–a2, a3–h3 and so on: 8 moves along the ranks and 7 moves up the files, 15 moves in all.',None),
 ('h6 yes, h3 no.','A bishop always stays on squares of the same colour. c1 and h6 are both dark squares; h3 is a light square, so the c1 bishop can never get there.',None),
]
ans=''
blocks=[]
for k,(h,t,dia) in enumerate(A):
    blocks.append(f'<div class="a">{dia or ""}<p><b class="k">{k+1}.</b> <b>{h}</b> {t}</p></div>')
per=[7,6,6,6]
k=0; first=True
for n in per:
    if k>=len(blocks): break
    head='<p class="ans-kicker">Answers</p><h2 class="h2">Solutions</h2>' if first else ''
    d.page(f'{head}<div class="ans">{"".join(blocks[k:k+n])}</div>'); k+=n; first=False
while k<len(blocks): d.page(f'<div class="ans">{"".join(blocks[k:k+6])}</div>'); k+=6
d.page(f'''<h2 class="h2">More from ChessDepth</h2>
<p class="lead">Enjoyed thinking on the board? Put the same skills to work in real games.</p>
<div class="next">
 <div class="nx"><h3>Chess Escape Room</h3><p>Solve chess puzzles to crack the codes and escape five rooms. For young players learning tactics.</p><p class="url">chessdepth.in/shop</p></div>
 <div class="nx"><h3>Free training packs</h3><p>Tactics, checkmate patterns and endgames, with full answers.</p><p class="url">chessdepth.in/shop</p></div>
 <div class="nx"><h3>Live coaching</h3><p>One-to-one or small-group classes online, at times that suit your time zone. The first demo class is free.</p><p class="url">chessdepth.in/register</p></div>
</div>
<div class="contact"><div>{LOGO}<b>ChessDepth</b></div><p>Think Deep. Play Deeper! · chessdepth.in · info@chessdepth.in</p></div>
<p class="credits">© 2026 ChessDepth. For personal use and for the students you teach. All answers were checked by computer.</p>''')
d.render('/home/claude/newpdf/build/teasers.html')
to_pdf('/home/claude/newpdf/build/teasers.html','/home/claude/newpdf/build/chessdepth-chess-brain-teasers.pdf')
