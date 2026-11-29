# Tournament Ready: The Chess Player's Toolkit (free). python3 toolkit.py
from lib import *
CSS='''
.ck{list-style:none;display:grid;gap:2.3mm;margin-top:3mm;font-size:9.3pt;color:#374151;line-height:1.45}
.ck li{position:relative;padding-left:6.4mm}
.ck li:before{content:"";position:absolute;left:0;top:.6mm;width:3.8mm;height:3.8mm;border:1.4px solid #6366f1;border-radius:1mm}
.card{background:#f9fafb;border-radius:3mm;padding:5mm 5.5mm;margin-top:5mm}
.card h3{display:flex;align-items:center;gap:2mm}
.card h3 span{background:#4f46e5;color:#fff;border-radius:1.5mm;font-size:8pt;padding:.6mm 2mm}
.p{font-size:9.5pt;color:#374151;line-height:1.6;margin-top:2.5mm}
.tbl{width:100%;border-collapse:collapse;margin-top:3mm;font-size:8.8pt}
.tbl th{background:#eef2ff;color:#3730a3;text-align:left;padding:2mm 2.5mm;font-weight:700}
.tbl td{border-bottom:1px solid #e5e7eb;padding:2.2mm 2.5mm;color:#374151;vertical-align:top;line-height:1.45}
.fill td{height:9.5mm}
.lines{margin-top:2mm}.lines div{border-bottom:1px solid #d1d5db;height:8mm}
.lab{font-size:8.3pt;font-weight:700;color:#4338ca;margin-top:4.5mm;text-transform:uppercase;letter-spacing:.08em}
.ss-head{display:grid;grid-template-columns:repeat(4,1fr);gap:2mm 5mm;margin-top:3mm;font-size:8.3pt;color:#374151}
.ss-head div{border-bottom:1px solid #9ca3af;padding:4.5mm 0 .8mm}
.ss{display:grid;grid-template-columns:1fr 1fr;gap:6mm;margin-top:4mm}
.ss table{width:100%;border-collapse:collapse;font-size:8pt}
.ss th{background:#eef2ff;color:#3730a3;padding:1.2mm;font-weight:700}
.ss td{border:1px solid #d1d5db;height:6.55mm}
.ss td:first-child{width:9mm;text-align:center;color:#6b7280;background:#f9fafb}
.note{font-size:8pt;color:#6b7280;margin-top:3mm;line-height:1.5}
.warn{border-left:4px solid #f59e0b;background:#fffbeb;border-radius:0 3mm 3mm 0;padding:3.5mm 4.5mm;margin-top:5mm;font-size:8.8pt;color:#78350f;line-height:1.5}
.cols{display:grid;grid-template-columns:1fr 1fr;gap:5mm}
'''
d=Doc('Tournament Ready: The Chess Player\'s Toolkit', CSS)
d.page(f'''<div class="cover-inner">
  <div class="cover-top">{LOGO}<span>ChessDepth Academy</span></div>
  <div class="cover-glyph">♜</div>
  <p class="cover-kicker">Free printable toolkit</p>
  <h1 class="cover-title">Tournament<br>Ready</h1>
  <p class="cover-sub">Checklists, routines, the rules you must know, preparation sheets and score sheets for your next chess tournament</p>
  <ul class="cover-topics"><li>Checklists</li><li>Time management</li><li>Rules &amp; etiquette</li><li>Tiebreaks</li><li>Score sheets</li></ul>
  <p class="cover-level">For players of every level, and parents of young players</p>
  <p class="cover-url">chessdepth.in</p>
</div>''','cover',False)

toc=[('Before the tournament','Two weeks out, the week before, the night before'),('Tournament day','Packing list and the routine between rounds'),
 ('At the board','A thinking routine and how to use your clock'),('Rules and etiquette','What every player must know'),
 ('Tiebreaks explained','How equal scores are separated'),('Your sheets','Opponent prep, game review, tournament log and score sheets')]
rows=''.join(f'<li><span class="toc-n">{i+1}</span><span class="toc-t">{a}</span><span class="toc-p">{b}</span></li>' for i,(a,b) in enumerate(toc))
d.page(f'''<h2 class="h2">How to use this toolkit</h2>
<p class="lead">Most points in a tournament are not lost to a brilliant opponent. They are lost to tiredness, time trouble, nerves and small mistakes away from the board. This toolkit helps you arrive prepared, stay calm and learn from every game.</p>
<div class="steps">
 <div class="step"><b>1</b><div><h3>Print it once</h3><p>Print the whole toolkit, or just the checklists and sheets you need. It is laid out on A4; on US Letter choose "Fit to page".</p></div></div>
 <div class="step"><b>2</b><div><h3>Tick the checklists</h3><p>Use the checklists in the days before the event and on the morning of the first round.</p></div></div>
 <div class="step"><b>3</b><div><h3>Fill in a sheet per game</h3><p>Prepare with the opponent sheet when you know the pairing, and fill in the review sheet after each round.</p></div></div>
 <div class="step"><b>4</b><div><h3>Keep your log</h3><p>The tournament log shows patterns: which openings, times of day and situations cost you points.</p></div></div>
</div>
<div class="box" style="margin-top:6mm"><h3>What's inside</h3><ol class="toc">{rows}</ol></div>
<p class="warn"><b>About the rules in this toolkit.</b> The rules section summarises the FIDE Laws of Chess used at most rated events, including events run by the Singapore Chess Federation. Many US tournaments use US Chess rules, which differ in places. Every event can also set its own rules, so always read the tournament regulations and ask the arbiter (called the TD, tournament director, in the US) when in doubt.</p>''')

d.page(f'''<p class="ans-kicker">Section 1</p><h2 class="h2">Before the tournament</h2>
<p class="lead">Good tournaments start before the first round. Your aim is to arrive rested, confident in your openings and with nothing left to organise.</p>
<div class="card"><h3><span>2 weeks out</span> Get ready to play</h3><ul class="ck">
<li>Read the tournament rules: time control, number of rounds, start times, byes and tiebreaks.</li>
<li>Check the dress code, food options and how long it takes to get to the venue.</li>
<li>Choose your openings for the event: one plan with White and one answer each to 1.e4 and 1.d4.</li>
<li>Play some games at the same time control as the tournament, online or over the board.</li>
<li>Solve tactics every day, even if only 15 minutes.</li></ul></div>
<div class="card"><h3><span>The week before</span> Sharpen, don't cram</h3><ul class="ck">
<li>Revise your openings lightly. No new openings this week.</li>
<li>Play through two or three of your own recent games and note one lesson from each.</li>
<li>Practise with a real board and a chess clock if you can.</li>
<li>Go to bed at the same time every night, close to the time you will need during the event.</li></ul></div>
<div class="card"><h3><span>The night before</span> Rest and pack</h3><ul class="ck">
<li>Pack your bag using the list on the next page.</li>
<li>Check the venue address, the round 1 start time and when to arrive (usually 20 to 30 minutes early).</li>
<li>Light review only: one look at your openings, then stop.</li>
<li>No screens late at night. Sleep is your best preparation.</li></ul></div>''')

d.page(f'''<p class="ans-kicker">Section 2</p><h2 class="h2">Tournament day</h2>
<div class="cols">
<div class="card"><h3>Packing list</h3><ul class="ck">
<li>ID, registration confirmation and your rating ID (FIDE ID, US Chess ID or federation ID)</li>
<li>Two pens and a spare</li><li>Water bottle</li><li>Healthy snacks: fruit, nuts, a sandwich</li>
<li>A warm layer: playing halls are often cold</li><li>Your own chess set and clock, if the event asks players to bring them</li>
<li>This toolkit: prep sheets and review sheets</li><li>A book or puzzles for between rounds</li>
<li>Phone charged but <b>switched off</b> in your bag (see the rules)</li></ul></div>
<div class="card"><h3>Morning of round 1</h3><ul class="ck">
<li>Eat a proper breakfast, not just sugar</li><li>Arrive 20 to 30 minutes early</li>
<li>Find your board number on the pairings sheet</li><li>Visit the restroom before the round starts</li>
<li>Sit down, write your name and your opponent's on the score sheet</li><li>Breathe slowly for one minute before the first move</li></ul></div>
</div>
<div class="card"><h3>Between rounds</h3><ul class="ck">
<li><b>Don't check your game with an engine</b> during the event. It drains confidence. Note one lesson on the review sheet instead.</li>
<li>Eat something light and drink water. Avoid a heavy meal just before you play.</li>
<li>Get some fresh air or take a short walk.</li>
<li>Look at your next opponent's openings for 10 to 15 minutes at most, using the prep sheet.</li>
<li>Whatever happened last round, the next game starts at 0–0. Leave the result behind.</li></ul></div>
<div class="nx" style="margin-top:5mm"><h3>For parents</h3><p>Ask "What did you learn?" before "Did you win?". Keep snacks and water ready, help with timing, and let the coach talk about the moves. A calm parent makes a calm player.</p></div>''')

d.page(f'''<p class="ans-kicker">Section 3</p><h2 class="h2">At the board</h2>
<p class="lead">Most tournament games are decided by one or two mistakes. A fixed routine before every move catches most of them.</p>
<div class="card"><h3>Your routine before every move</h3><ul class="ck">
<li><b>What does my opponent want?</b> Look at their last move. What does it attack? What does it threaten next?</li>
<li><b>Checks, captures, threats.</b> List every check, capture and threat, for both sides.</li>
<li><b>Choose 2 or 3 candidate moves</b> and compare them.</li>
<li><b>Blunder check.</b> Before you touch a piece: after my move, can my opponent check, capture or fork? Is anything left undefended?</li>
<li>Write the move on your score sheet (if the rules allow writing first), then play it and press the clock.</li></ul></div>
<div class="card"><h3>Using your clock</h3>
<table class="tbl"><tr><th>Phase</th><th>Aim to use about</th><th>Why</th></tr>
<tr><td>Opening (moves 1–12)</td><td>10–15% of your time</td><td>Play known moves quickly; think when you leave your preparation.</td></tr>
<tr><td>Middlegame</td><td>50–60%</td><td>The critical decisions: plans, tactics, exchanges.</td></tr>
<tr><td>Endgame</td><td>Keep at least 20–25% in hand</td><td>Endgames need precise calculation, and flags fall here.</td></tr></table>
<ul class="ck" style="margin-top:4mm">
<li>Spend real time on <b>critical moments</b>: captures, pawn breaks, the first move out of your preparation, and whenever the position changes character.</li>
<li>If you have found a good move, don't spend 10 more minutes looking for a perfect one.</li>
<li>Check your clock every few moves. With little time left, play safe, simple moves and keep pieces defended.</li></ul></div>''')

d.page(f'''<p class="ans-kicker">Section 4</p><h2 class="h2">Rules and etiquette</h2>
<p class="lead">A summary of the FIDE Laws that cause the most problems in real tournaments. Always follow your event's own regulations and the arbiter's instructions.</p>
<table class="tbl">
<tr><th style="width:32%">Situation</th><th>What the rules say</th></tr>
<tr><td><b>Touch-move</b></td><td>If you deliberately touch one of your pieces, you must move it (if it has a legal move). If you touch an opponent's piece, you must capture it if you legally can.</td></tr>
<tr><td><b>Adjusting a piece</b></td><td>To straighten a piece on its square, say "I adjust" (or "j'adoube") <i>before</i> you touch it.</td></tr>
<tr><td><b>The clock</b></td><td>Press the clock with the same hand you used to move. Don't keep your hand over the clock.</td></tr>
<tr><td><b>Writing the moves</b></td><td>In standard games you must record each move. Under FIDE rules you may stop recording when you have less than 5 minutes left in a period, unless there is an increment of 30 seconds or more per move.</td></tr>
<tr><td><b>Offering a draw</b></td><td>Make your move, then offer the draw, then press your clock. Don't offer again and again: repeated offers can count as disturbing your opponent.</td></tr>
<tr><td><b>Illegal moves</b></td><td>In FIDE standard games, the first illegal move gives your opponent 2 extra minutes and the second one loses the game. Rapid, blitz and US Chess events have their own penalties.</td></tr>
<tr><td><b>Repetition and the 50-move rule</b></td><td>A draw can be claimed when the same position occurs three times, or after 50 moves by each side with no capture and no pawn move. Stop your clock and call the arbiter to claim; you can claim before playing your move if that move would create the third repetition.</td></tr>
<tr><td><b>Flag falls</b></td><td>If your time runs out, you lose, unless your opponent cannot possibly checkmate you by any series of legal moves: then it is a draw.</td></tr>
<tr><td><b>Phones and devices</b></td><td>Under FIDE rules, having a phone or other electronic device on you in the playing area can lose the game. Many events allow it switched off in a bag. Check the event rules.</td></tr>
<tr><td><b>Talking</b></td><td>Don't talk about games in progress. If something is wrong, stop the clock and call the arbiter or TD. Never argue with your opponent.</td></tr>
</table>
<div class="nx" style="margin-top:5mm"><h3>Good sportsmanship</h3><p>Shake hands before and after the game. Resign by stopping the clock or offering your hand, and sign both score sheets with the result. Analyse quietly, away from games still in progress.</p></div>''')

d.page(f'''<p class="ans-kicker">Section 5</p><h2 class="h2">Tiebreaks explained</h2>
<p class="lead">When players finish on the same score, tiebreaks decide the order. The tournament rules say which are used and in what order.</p>
<table class="tbl"><tr><th style="width:30%">Tiebreak</th><th>How it works</th></tr>
<tr><td><b>Direct encounter</b></td><td>If the tied players met each other, the result between them decides.</td></tr>
<tr><td><b>Buchholz</b> (called <b>Solkoff</b> in the US)</td><td>Add up your opponents' final scores. Beating strong opponents counts for more.</td></tr>
<tr><td><b>Buchholz Cut 1</b></td><td>The same, but leave out your lowest-scoring opponent.</td></tr>
<tr><td><b>Median Buchholz</b> (<b>Modified Median</b> in the US)</td><td>Leave out the highest and lowest opponent scores. US Chess adjusts which scores are left out depending on whether the player's score is above or below 50%.</td></tr>
<tr><td><b>Sonneborn-Berger</b></td><td>Add the scores of the opponents you beat, plus half the scores of the opponents you drew with.</td></tr>
<tr><td><b>Cumulative</b></td><td>Add up your running score after each round. Players who won early (and so met tougher opponents later) rank higher.</td></tr>
<tr><td><b>Number of wins</b></td><td>More wins rank higher than the same score made with more draws.</td></tr></table>
<div class="card"><h3>Worked example: Buchholz</h3><p class="p">Anna and Ben both score 4/5. Anna's five opponents finished on 3, 2½, 4, 2 and 3½: her Buchholz is 3 + 2½ + 4 + 2 + 3½ = <b>15</b>. Ben's opponents finished on 2, 3, 2, 1½ and 3: his Buchholz is <b>11½</b>. Anna is ranked above Ben because she played the stronger opponents.</p></div>
<p class="note">How forfeits, byes and unplayed games count in tiebreaks varies from event to event. Ask the arbiter or check the regulations.</p>''')

def sheet_prep():
    f=''.join(f'<div class="lab">{t}</div><div class="lines">{"<div></div>"*n}</div>' for t,n in [('Their openings with White',2),('Their openings with Black',2),('Style and habits (time trouble? attacking? solid?)',2),('My plan with White against them',2),('My plan with Black against them',2),('Things to remember at the board',2)])
    return f'''<p class="ans-kicker">Section 6 · Your sheets</p><h2 class="h2">Opponent preparation sheet</h2>
<div class="ss-head"><div>Round</div><div>Opponent</div><div>Rating</div><div>My colour</div></div>{f}
<p class="note">Spend 10 to 15 minutes at most. Look up your opponent's games on Lichess, Chess.com or a database if they are public. Don't change your whole repertoire for one game.</p>'''
d.page(sheet_prep())
f=''.join(f'<div class="lab">{t}</div><div class="lines">{"<div></div>"*n}</div>' for t,n in [('Opening: where did I leave my preparation, and was the position OK?',2),('The critical moment: the move that decided the game',2),('What was I thinking? What did I miss?',2),('Time: how much did I have left after move 20 and at the end?',1),('One lesson I will take into the next game',2)])
d.page(f'''<h2 class="h2">Game review sheet</h2><p class="lead" style="margin-top:1.5mm">Fill this in soon after the game, <b>before</b> you check it with an engine. Your own thoughts are what you are training.</p>
<div class="ss-head"><div>Round</div><div>Opponent</div><div>Colour</div><div>Result</div></div>{f}''')
rows=''.join(f'<tr><td>{r}</td><td></td><td></td><td></td><td></td><td></td><td></td></tr>' for r in range(1,10))
d.page(f'''<h2 class="h2">Tournament log</h2>
<div class="ss-head"><div>Tournament</div><div>Dates</div><div>Time control</div><div>Final score</div></div>
<table class="tbl fill" style="margin-top:6mm"><tr><th>Rd</th><th>Colour</th><th>Opponent</th><th>Rating</th><th>Result</th><th>Opening</th><th style="width:30%">Key lesson</th></tr>{rows}</table>
<div class="lab">After the tournament: my three biggest lessons</div><div class="lines"><div></div><div></div><div></div></div>
<div class="lab">What I will train before my next event</div><div class="lines"><div></div><div></div></div>''')
def scoresheet():
    def col(a,b): return '<table><tr><th>#</th><th>White</th><th>Black</th></tr>'+''.join(f'<tr><td>{i}</td><td></td><td></td></tr>' for i in range(a,b+1))+'</table>'
    return f'''<h2 class="h2" style="font-size:16pt">Score sheet</h2>
<div class="ss-head"><div>Event</div><div>Round · Board</div><div>Date</div><div>Time control</div><div>White</div><div>Rating</div><div>Black</div><div>Rating</div></div>
<div class="ss">{col(1,30)}{col(31,60)}</div>
<div class="ss-head" style="grid-template-columns:1fr 1fr 1fr"><div>Result: 1–0 · ½–½ · 0–1</div><div>White's signature</div><div>Black's signature</div></div>'''
d.page(scoresheet()); d.page(scoresheet())
d.page(f'''<h2 class="h2">Keep improving with ChessDepth</h2>
<p class="lead">Tournaments show you exactly what to work on. Here is where to go next.</p>
<div class="next">
 <div class="nx"><h3>Free training packs</h3><p>Tactics, checkmate patterns, endgames, openings and pawn structures, with full answers.</p><p class="url">chessdepth.in/shop</p></div>
 <div class="nx"><h3>90-day improvement plans</h3><p>Day-by-day plans for beginners, club players and tournament players: what to study, which puzzles to solve and how many games to play.</p><p class="url">chessdepth.in/shop/#plans</p></div>
 <div class="nx"><h3>Live coaching</h3><p>One-to-one or small-group classes online with our coaches, at times that suit your time zone, including US and Singapore evenings. Your first demo class is free.</p><p class="url">chessdepth.in/register</p></div>
</div>
<div class="contact"><div>{LOGO}<b>ChessDepth</b></div><p>Think Deep. Play Deeper! · chessdepth.in · info@chessdepth.in · WhatsApp +91 98230 29262</p></div>
<p class="credits">© 2026 ChessDepth. You may print this toolkit for your own use and for the players you coach. Rules summarised from the FIDE Laws of Chess; always check the regulations of your event.</p>''')
d.render('/home/claude/newpdf/build/toolkit.html')
to_pdf('/home/claude/newpdf/build/toolkit.html','/home/claude/newpdf/build/chessdepth-tournament-toolkit.pdf')
