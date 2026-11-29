# Chess Escape Room: The Mystery of the Missing Crown. python3 escape.py
import json, random, chess
from lib import *
S=json.load(open('/home/claude/newpdf/selected.json'))
NAMES={1:'pawn',2:'knight',3:'bishop',4:'rook',5:'queen',6:'king'}
VAL={1:1,2:3,3:3,4:5,5:9,6:0}
def san_line(fen, pv, n=None):
    b=chess.Board(fen); return b.variation_san([chess.Move.from_uci(m) for m in pv[:n]])
def explain(kind, x):
    b=chess.Board(x['fen']); m=chess.Move.from_uci(x['move']); san=b.san(m); pc=b.piece_at(m.from_square).piece_type
    side='White' if b.turn else 'Black'
    if kind=='mate1':
        b2=b.copy(); b2.push(m); k=b2.king(b2.turn)
        guard=[s for s in b.attackers(b.turn, m.to_square) if s!=m.from_square]
        g=f' The {NAMES[pc]} is protected by the {NAMES[b.piece_at(guard[0]).piece_type]} on {chess.square_name(guard[0])}, so the king cannot take it.' if guard and chess.square_distance(k,m.to_square)==1 else ''
        return f'<b>{san}</b> The {NAMES[pc]} gives check and the king has no safe square to run to.{g}'
    if kind=='mate2':
        return f'<b>{san_line(x["fen"],x["pv"],3)}</b> The first move is a check that forces the reply, and then comes checkmate.'
    if kind=='free':
        cap=b.piece_at(m.to_square).piece_type; defended=bool(b.attackers(not b.turn, m.to_square))
        why='Nothing can take back.' if not defended else f'Even if it is taken back, a {NAMES[pc]} ({VAL[pc]}) for a {NAMES[cap]} ({VAL[cap]}) is a great trade.'
        chk=' It even comes with check!' if b.gives_check(m) else ''
        return f'<b>{san}</b> wins the {NAMES[cap]} on {chess.square_name(m.to_square)}. {why}{chk}'
    if kind=='fork' and x['move']=='f6e7':
        return '<b>41...Ke7!</b> Even the king can fork: it attacks the rook on d6 and the knight on d7. White saves the rook with <b>42.Rd1</b>, but after <b>42...Rbd8</b> the knight is attacked twice and defended only once, so Black wins it.'
    if kind=='fork':
        b2=b.copy(); b2.push(m)
        tg=[s for s in b2.attacks(m.to_square) if b2.piece_at(s) and b2.piece_at(s).color==b2.turn and (b2.piece_at(s).piece_type==6 or VAL[b2.piece_at(s).piece_type]>=3)]
        tg.sort(key=lambda s: -100 if b2.piece_at(s).piece_type==6 else -VAL[b2.piece_at(s).piece_type])
        parts=[f'the {NAMES[b2.piece_at(s).piece_type]}' + ('' if b2.piece_at(s).piece_type==6 else f' on {chess.square_name(s)}') for s in tg]
        names=parts[0] if len(parts)==1 else ', '.join(parts[:-1])+' and '+parts[-1]
        return f'<b>{san}</b> attacks {names} at the same time. Your opponent can only save one: <b>{san_line(x["fen"],x["pv"],3)}</b>.'
ROOMS=[
 ('The Gate Hall','mate1',[0,1,2,4],'CLUE','Checkmate in one move','The castle gate is locked with a chess spell. Only four checkmates will open it. In each puzzle, find the move that checkmates <b>straight away</b>.'),
 ('The Armoury','free',[3,4,5,7],'ROOK','Win a free piece','The thief dropped weapons all over the armoury. In each puzzle, one move <b>captures a piece for free</b>, or wins far more than it gives. Find it.'),
 ('The Knight\'s Tower','fork',[0,1,4,3],'OPEN','Forks: attack two at once','The stairs of the tower are guarded. Find the move that <b>attacks two things at the same time</b>, so your opponent cannot save both.'),
 ('The Royal Library','mate2',[1,2,3,4],'WISE','Checkmate in two moves','The library books are full of famous mates. Each puzzle is a <b>mate in two</b>: your first move forces the reply, and your second move is checkmate.'),
 ('The Throne Room','mix',[('mate1',3),('free',2),('mate1',6),('free',6)],'NEAR','Mixed challenge','The last door! These four puzzles are mixed: two checkmates in one and two free pieces. Read each position carefully.'),
]
ROOMS[4]=('The Throne Room','mix',[('mate1',3),('free',2),('mate1',6),('free',6)],'NEAR','Mixed challenge','The last door! These four puzzles are mixed: two checkmates in one move and two free pieces. Read each position carefully.')
CSS='''
.story{background:linear-gradient(135deg,#fef3c7,#fde68a);border-radius:4mm;padding:6mm 7mm;margin-top:5mm;color:#78350f;font-size:10.5pt;line-height:1.65}
.story b{color:#7c2d12}
.room{display:flex;gap:4mm;align-items:center;padding-bottom:3mm;border-bottom:2px solid #eef2ff}
.room-n{flex-shrink:0;width:13mm;height:13mm;border-radius:3mm;background:linear-gradient(135deg,#f59e0b,#b45309);color:#fff;font-weight:800;font-size:16pt;display:flex;align-items:center;justify-content:center}
.room h2{font-size:18pt;font-weight:800}.room p{font-size:9pt;color:#4b5563;margin-top:.8mm;line-height:1.45}
.pz4{display:grid;grid-template-columns:1fr 1fr;gap:4mm 9mm;margin-top:4mm}
.pz-board svg{width:62mm;height:62mm}
.code-box{display:flex;align-items:center;gap:3mm;margin-top:2mm;font-size:8.5pt;color:#374151}
.code-box span{width:9mm;height:9mm;border:1.6px solid #b45309;border-radius:1.5mm;display:inline-block}
.cipher{border-collapse:collapse;margin:5mm auto 0}
.cipher td{width:12.5mm;height:12.5mm;text-align:center;font-weight:800;font-size:15pt;color:#1e1b4b}
.cipher tr:nth-child(odd) td.sq:nth-child(odd),.cipher tr:nth-child(even) td.sq:nth-child(even){background:#e0e7ff}
.cipher td.sq{border:1px solid #c7d2fe}
.cipher td.lbl{font-size:9pt;color:#6b7280;font-weight:600;width:6mm}
.howto{display:grid;grid-template-columns:repeat(4,1fr);gap:3mm;margin-top:5mm}
.howto div{background:#f9fafb;border-radius:3mm;padding:3.5mm;font-size:8.5pt;color:#374151;line-height:1.45}
.howto b{display:block;color:#b45309;font-size:12pt}
.word{display:flex;justify-content:center;gap:4mm;margin-top:6mm}
.word span{width:16mm;height:18mm;border:2px solid #b45309;border-radius:2.5mm;background:#fffbeb}
.word-l{text-align:center;font-size:9pt;color:#6b7280;margin-top:2mm}
.final{display:flex;justify-content:center;gap:3mm;margin-top:5mm}
.final span{width:18mm;height:20mm;border:2.5px solid #7c3aed;border-radius:3mm;background:#f5f3ff;display:flex;align-items:flex-end;justify-content:center;font-size:7pt;color:#7c3aed;padding-bottom:1mm}
.cert{border:3px double #b45309;border-radius:4mm;padding:10mm;text-align:center;margin-top:8mm;background:#fffbeb}
.cert h2{font-size:24pt;color:#78350f}.cert p{font-size:11pt;color:#78350f;margin-top:4mm}
.cert .line{border-bottom:1.5px solid #b45309;width:110mm;margin:12mm auto 2mm}
'''
d=Doc('Chess Escape Room: The Mystery of the Missing Crown', CSS)
d.page(f'''<div class="cover-inner">
  <div class="cover-top">{LOGO}<span>ChessDepth Academy</span></div>
  <div class="cover-glyph">♔</div>
  <p class="cover-kicker">Chess escape room · ages 7 to 12</p>
  <h1 class="cover-title">The Mystery of<br>the Missing Crown</h1>
  <p class="cover-sub">Solve 20 chess puzzles, crack five secret codes and escape the castle with the crown</p>
  <ul class="cover-topics"><li>Mate in one</li><li>Free pieces</li><li>Forks</li><li>Mate in two</li><li>Secret codes</li></ul>
  <p class="cover-level">For children who know how the pieces move · Play alone, with a parent or as a class</p>
  <p class="cover-url">chessdepth.in</p>
</div>''','cover',False)
d.page(f'''<h2 class="h2">The story</h2>
<div class="story">Long ago, in <b>Castle Caïssa</b>, named after the goddess of chess, a golden crown sat on the king's throne. One stormy night it vanished! The thief locked every door behind them with a <b>chess spell</b>: each door opens only for someone who can solve its chess puzzles.<br><br>You are the castle's youngest chess detective. Solve the puzzles in all five rooms, crack each room's secret code word, and the codes will tell you <b>where the crown is hidden</b>.</div>
<h2 class="h2" style="margin-top:7mm;font-size:15pt">How to escape a room</h2>
<div class="howto">
<div><b>1</b>Solve the four puzzles in the room. Write each answer move on its line.</div>
<div><b>2</b>Look at the square your piece <b>moves to</b> in the answer (in Qh7#, that is h7).</div>
<div><b>3</b>Find that square on the room's <b>code board</b> and write down its letter.</div>
<div><b>4</b>The four letters, in order, spell the room's code word. Right word: the door opens!</div>
</div>
<div class="two" style="margin-top:7mm">
 <div class="box"><h3>Reading the diagrams</h3><ul class="plain">
 <li>The side to move is always at the <b>bottom</b> of the board.</li>
 <li><span class="dot w"></span> White to move · <span class="dot b"></span> Black to move</li>
 <li>Square names are printed around the board.</li>
 <li><b>+</b> check · <b>#</b> checkmate · <b>x</b> capture</li></ul></div>
 <div class="box"><h3>Tips for detectives</h3><ul class="plain">
 <li>Look at every <b>check</b> first, then every <b>capture</b>.</li>
 <li>Check your answer: does the code word make sense? If not, look again!</li>
 <li>Parents and teachers: the answers and explanations are at the back.</li></ul></div>
</div>''')
random.seed(11)
ALPHA='ABCDEFGHIJKLMNOPRSTUVWY'
pz_n=0; ANS=[]
for ri,(title,kind,idx,word,sub,intro) in enumerate(ROOMS):
    items=[(kind,S[kind][i]) for i in idx] if kind!='mix' else [(k,S[k][i]) for k,i in idx]
    dests=[chess.square_name(chess.Move.from_uci(x['move']).to_square) for _,x in items]
    assert len(set(dests))==4
    cells={}
    for s in chess.SQUARES: cells[chess.square_name(s)]=random.choice(ALPHA)
    for dsq,ch in zip(dests,word): cells[dsq]=ch
    grid=''.join('<div class="pz"><div class="pz-head"><span><span class="pz-n">{n}</span><span class="pz-side"><span class="dot {c}"></span>{side} to move</span></span></div><div class="pz-board">{svg}</div><p class="pz-line">Answer:</p><div class="code-box">Letter from the code board: <span></span></div></div>'.format(
        n=pz_n+k+1, c='w' if chess.Board(x['fen']).turn else 'b', side='White' if chess.Board(x['fen']).turn else 'Black', svg=board_svg(x['fen'],size=300)) for k,(kk,x) in enumerate(items))
    d.page(f'<div class="room"><div class="room-n">{ri+1}</div><div><h2>{title}</h2><p><b>{sub}.</b> {intro}</p></div></div><div class="pz4">{grid}</div>')
    rows=''
    for r in range(8,0,-1):
        rows+=f'<tr><td class="lbl">{r}</td>'+''.join(f'<td class="sq">{cells[f+str(r)]}</td>' for f in 'abcdefgh')+'</tr>'
    rows+='<tr><td></td>'+''.join(f'<td class="lbl">{f}</td>' for f in 'abcdefgh')+'</tr>'
    d.page(f'''<div class="room"><div class="room-n">{ri+1}</div><div><h2>{title}: the code board</h2><p>For each puzzle, find the square your piece moved to and copy its letter into the boxes below, in puzzle order.</p></div></div>
<table class="cipher">{rows}</table>
<div class="word">{"<span></span>"*4}</div><p class="word-l">Puzzles {pz_n+1}, {pz_n+2}, {pz_n+3} and {pz_n+4}: the code word for {title}</p>''')
    for k,(kk,x) in enumerate(items): ANS.append((pz_n+k+1, x, explain(kk if kk!='mix' else kk, x), dests[k], word[k], title))
    pz_n+=4
d.page(f'''<h2 class="h2">The final secret</h2>
<div class="story">You escaped all five rooms! The thief left one last message: <b>"Take the first letter of every code word, in the order of the rooms, and you will know what you have found... and where it waits."</b></div>
<div class="final">{"".join(f"<span>Room {i}</span>" for i in range(1,6))}</div>
<p class="word-l">First letters of your five code words</p>
<div class="story" style="background:linear-gradient(135deg,#ede9fe,#ddd6fe);color:#4c1d95">Now read the Throne Room's code word again: the crown was hidden <b>near</b> the throne all along, tucked behind the king's chair. Well done, detective!</div>
<div class="cert"><h2>Certificate of Escape</h2><p>This certifies that</p><div class="line"></div><p>solved all 20 puzzles and found the Missing Crown of Castle Caïssa.</p><p style="margin-top:8mm">Date: ____________________ &nbsp;&nbsp;&nbsp; Signed: ____________________</p></div>''')
# answers
sols=''
blocks=[]
for n,x,txt,dsq,ch,room in ANS:
    b=chess.Board(x['fen']); m=chess.Move.from_uci(x['move'])
    blocks.append(f'<div class="sol"><div class="sol-board">{board_svg(x["fen"],size=200,arrows=[chess.svg.Arrow(m.from_square,m.to_square,color="#16a34acc")])}</div><div class="sol-text"><p class="sol-h"><span class="pz-n">{n}</span>{room}<span class="sol-r">square {dsq} → letter {ch}</span></p><p>{txt}</p></div></div>')
for i in range(0,len(blocks),6):
    head='<p class="ans-kicker">For parents and teachers</p><h2 class="h2">Answers</h2>' if i==0 else ''
    d.page(f'{head}<div class="sols">{"".join(blocks[i:i+6])}</div>','answers')
codes=' · '.join(f'Room {i+1}: <b>{r[3]}</b>' for i,r in enumerate(ROOMS))
d.page(f'''<h2 class="h2">The code words</h2><p class="lead">{codes}. The first letters spell <b>CROWN</b>.</p>
<h2 class="h2" style="margin-top:9mm">Keep the adventure going</h2>
<div class="next">
 <div class="nx"><h3>Free: Chess from Zero</h3><p>Every rule, every piece and your first checkmates, with 62 exercises. Perfect if a younger brother or sister wants to start.</p><p class="url">chessdepth.in/shop/chess-from-zero</p></div>
 <div class="nx"><h3>100 Checkmate Patterns</h3><p>The next step after this book: ten mating patterns, each trained with ten puzzles.</p><p class="url">chessdepth.in/shop/checkmate-patterns</p></div>
 <div class="nx"><h3>Live classes for kids</h3><p>Small online groups of 2 to 4 children, at times that suit your time zone. The first demo class is free.</p><p class="url">chessdepth.in/register</p></div>
</div>
<div class="contact"><div>{LOGO}<b>ChessDepth</b></div><p>Think Deep. Play Deeper! · chessdepth.in · info@chessdepth.in</p></div>
<p class="credits">© 2026 ChessDepth. You may print copies for your own family or the students you teach. Every puzzle was checked with Stockfish.</p>''')
d.render('/home/claude/newpdf/build/escape.html')
to_pdf('/home/claude/newpdf/build/escape.html','/home/claude/newpdf/build/chessdepth-chess-escape-room.pdf')
