# A Parent's Guide to Chess and Tournaments (free). python3 parents.py
from common import *
d=Doc("A Parent's Guide to Chess and Tournaments",CSS)
cover(d,'♛','Free guide for parents','A Parent\'s<br>Guide to Chess',
 'Classes, coaches, ratings and tournaments explained, and how to support your child at every step',
 ['Choosing a coach','Ratings','Tournament types','Tournament day','Practice at home'],'For parents of young players, from the first lesson to rated tournaments')
intro(d,'You do not need to play chess to be a great chess parent. This guide explains how the chess world works, the words you will hear (ratings, Swiss, time controls, arbiters) and the things that really help a child improve and enjoy the game.',
 [('Start with section 1','Understand the stages of a chess journey and where your child is now.'),
  ('Before choosing classes','Use the questions in section 2 when you talk to coaches and academies.'),
  ('Before the first tournament','Read sections 4 to 6 and use the checklists.'),
  ('Every week','Use the home practice plan in section 7.')],
 [('The chess journey','From first moves to tournaments'),('Choosing a coach','Questions to ask any academy'),
  ('Ratings explained','FIDE, national and online ratings'),('Tournament types','Formats and time controls'),
  ('Tournament day','Before, during and after each round'),('Rules parents should know','What you can and cannot do'),
  ('Practice at home','A simple weekly plan'),('Checklists','First tournament and season planner')])

sec(d,1,'The chess journey','Most players pass through the same stages. Knowing the stage helps you choose the right class, the right events and the right expectations.',
 tbl(['Stage','What it looks like','What helps most'],[
  ['Learning the rules','Knows how pieces move; learning check, checkmate, castling and en passant.','Short fun lessons, games with family, simple puzzles.'],
  ['Beginner','Plays full games, but often leaves pieces undefended and misses simple tactics.','Regular classes, daily tactics, first school or club events.'],
  ['Improving player','Knows basic openings and tactics, starts playing rated games.','A coach, game review, longer games, a few tournaments a year.'],
  ['Tournament player','Plays rated events often and prepares openings.','A structured plan, deeper game analysis, a calendar of events.']])+
 card('How long does improvement take?',P('Chess improvement is slow and uneven. Children often improve quickly for a few months, then seem stuck, then jump again. Regular practice over months matters far more than any single class or tournament. Judge progress over a season, not after one event.'))+
 '<p class="tip"><b>Good to know:</b> a child does not need to be "gifted" to enjoy and benefit from chess. Concentration, patience and handling defeat are learned at the board, step by step.</p>')

sec(d,2,'Choosing a coach or academy','A good coach can make a huge difference. Ask these questions before you sign up, and ask for a trial or demo class.',
 card('Questions to ask',ck([
  'Who will teach my child, and what is their playing and teaching experience? Are they FIDE-rated or titled?',
  'Is there a structured curriculum or course, or is each lesson different?',
  'How are students grouped: by age, by level or both? How many students in a group?',
  'Will my child get homework, and how will it be checked?',
  'Will the coach look at my child\'s tournament games?',
  'How will you report progress to me, and how often?',
  'What are the fees, the payment terms and the policy for missed classes?']),'Before you sign up')+
 '<div class="cols">'+card('One-to-one classes',bl(['Lessons fit your child exactly.','Faster progress for motivated students.','Best for tournament preparation.','Costs more per lesson.']))+card('Group classes',bl(['Lower cost.','Children learn from each other and make friends.','Good for beginners and younger children.','Less individual attention.']))+'</div>'+
 '<p class="tip"><b>A good sign:</b> after a trial class, the coach can tell you clearly what your child does well, what to work on and what the next steps are.</p>')

sec(d,3,'Ratings explained','A rating is a number that measures playing strength from results against other rated players. You will hear about several kinds.',
 tbl(['Rating','Who runs it','Notes'],[
  ['FIDE rating','FIDE, the International Chess Federation','The international rating. Earned in FIDE-rated over-the-board events. You need a FIDE ID, usually through your national federation.'],
  ['National rating','Your country\'s federation (for example AICF in India, ECF in England, US Chess in the USA, Singapore Chess Federation)','Used for national and many local events. Rules and numbers differ from country to country.'],
  ['Online rating','Chess.com, Lichess and other sites','Separate ratings for bullet, blitz, rapid and daily. Not comparable with FIDE or national ratings.']])+
 card('What parents should know about ratings',bl([
  'Ratings go up and down. A drop after one tournament is normal, especially for growing juniors who play much stronger adults.',
  'Juniors often improve faster than their rating shows, because ratings update only after rated games.',
  'Different rating systems use different scales. Do not compare a child\'s online rating with a friend\'s FIDE rating.',
  'Focus on the quality of games and on good habits. A good rating follows.']))+
 '<p class="warn">Rules for registering, getting a FIDE ID and how ratings are calculated change from time to time and differ by country. Check your national federation\'s website or ask your coach for current details.</p>')

sec(d,4,'Tournament types','Tournaments differ in format, time control and who can play. Choose events that fit your child\'s level and stamina.',
 tbl(['Type','What it is','Good for'],[
  ['School and junior events','Short events for children, often age groups, sometimes unrated.','First tournaments.'],
  ['Swiss tournament','The most common format. Players with similar scores meet each round; nobody is knocked out.','Every level.'],
  ['Round robin','Everyone in a small group plays everyone else.','Stronger players, invitation events.'],
  ['Rated open','Open to all, rated by FIDE or the national federation.','Improving and tournament players.'],
  ['Online tournaments','Played on Chess.com, Lichess or similar, sometimes with camera supervision.','Practice, schools and clubs.']])+
 card('Time controls',tbl(['Name','Typical time per player','Notes'],[
  ['Classical (standard)','60 minutes or more, often 90 minutes plus 30 seconds per move','Best for learning. Moves must usually be written down.'],
  ['Rapid','About 10 to 60 minutes','Popular for juniors: one-day events with several rounds.'],
  ['Blitz','Under 10 minutes','Fun, but hard for young players to learn from.']])+
  P('"90+30" means 90 minutes each plus 30 seconds added after every move (the increment).')))

sec(d,5,'Tournament day','Your calm support matters more than anything you say about chess. Children notice when parents are nervous.',
 card('Before the first round',ck(['Arrive 20 to 30 minutes early and find the pairings board or the online pairings.','Pack water, healthy snacks, pens, a warm layer and any ID needed.','Make sure your child has been to the toilet and knows where to find you.','Keep the talk light: "Enjoy it and do your best."']),'Morning')+
 card('During the game',bl(['In most events parents may not stay in the playing area. Wait outside or in a parents\' area.','Never signal, talk to or give anything to your child during a game. It can lead to penalties or a lost game.','If you have a concern, speak to the arbiter (called the TD in the US), not to the other player or their parents.']),'Rounds')+
 card('Between rounds and after the event',bl(['Food, water and rest come first. Keep analysis short: one lesson per game.','If your child lost, follow the three-step recovery: cool down, talk briefly, find one lesson later.','Celebrate good habits and effort as much as wins.','Keep score sheets. The coach will want to see them.']),'After')+
 '<p class="tip"><b>Our free Tournament Ready toolkit</b> has full checklists, a packing list, score sheets and game review sheets. Find it at chessdepth.in/shop.</p>')

sec(d,6,'Rules parents should know','You do not need to know every rule, but these come up often with young players.',
 tbl(['Rule','What it means'],[
  ['Touch-move','If a player deliberately touches one of their pieces, they must move it if they can. If they touch an opponent\'s piece, they must capture it if they can. To adjust a piece, say "I adjust" (or "j\'adoube") first.'],
  ['Completing a move','A move is finished when the player lets go of the piece. In games with a clock, players press the clock with the same hand they moved with.'],
  ['Recording moves','In longer games players must write each move on a score sheet. Our free Notation Helpbook teaches this.'],
  ['Phones and devices','Phones are usually banned in the playing area. A ringing phone can lose the game.'],
  ['Illegal moves','The arbiter can add time to the opponent\'s clock, and repeated illegal moves can lose the game.'],
  ['Claims and disputes','Players stop the clock and call the arbiter. Parents should not get involved.']])+
 '<p class="warn">Most rated events follow the FIDE Laws of Chess. US Chess events follow US Chess rules, which differ in some places, and school events often have simpler rules. Always read the event\'s rules and ask the arbiter or organiser when in doubt.</p>')

sec(d,7,'Practice at home','A little practice every day works better than a long session once a week. Here is a simple plan for a child taking one or two classes a week.',
 tbl(['Day','Activity','Time'],[
  ['Monday','Puzzles (Chess Lab, Chess.com or a puzzle book)','15 to 20 min'],['Tuesday','Class homework','20 to 30 min'],
  ['Wednesday','One longer online game (10 minutes or more each), then look at it','30 min'],['Thursday','Puzzles and an endgame exercise','20 min'],
  ['Friday','Rest or a fun game with family','Optional'],['Weekend','Class, or one game at a club, plus reviewing a game with a parent or coach','45 to 60 min']])+
 card('How you can help without being a chess expert',bl(['Keep a regular time and place for practice, like homework.','Ask your child to teach you what they learned in class. Explaining helps them remember.','Play together. Children love beating their parents, and it builds confidence.','Keep a folder of score sheets and certificates. It shows how far they have come.','Talk with the coach every month or two about progress and goals.'])))

d.page('<p class="ans-kicker">Section 8</p><h2 class="h2">Checklists</h2>'+
 card('Your child\'s first tournament',ck(['Choose a junior or school event at a time control your child has practised.','Check age groups, entry deadline and whether the event is rated.','Play a few practice games with a clock in the weeks before.','Teach the basics: touch-move, pressing the clock, writing moves, raising a hand to call the arbiter.','Pack the bag the night before and get a good night\'s sleep.','Agree on one simple goal, such as "use the blunder check every move".','After the event: celebrate effort, keep score sheets, share them with the coach.']))+
 card('Season planner',tbl(['Month','Event or goal','Rated?','Result and one lesson'],[['','','',''] for _ in range(7)]).replace('<td></td>','<td style="height:8mm"></td>')))
closing(d,[('The Young Chess Mind','Emotions, nerves, focus and motivation for young players, with reflection sheets. Free.','chessdepth.in/shop')])
d.render('/tmp/parents.html'); to_pdf('/tmp/parents.html','/home/claude/site/repo/downloads/chessdepth-parents-guide.pdf')
