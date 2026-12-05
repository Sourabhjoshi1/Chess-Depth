# How to Play Chess Online (free). python3 online.py
from common import *
d=Doc('How to Play Chess Online',CSS)
cover(d,'♞','Free guide for players and parents','How to Play<br>Chess Online',
 'Choose a site, set up a safe account, pick the right time control and turn online games into real improvement',
 ['Chess.com & Lichess','Safe accounts','Time controls','Online ratings','Fair play'],'For beginners to club players, and parents of young players')
intro(d,'Online chess lets you play a game any time, against players of your level from all over the world. Used well, it is one of the best ways to improve. Used badly, it becomes hours of fast games and little learning. This guide shows how to get the good side.',
 [('New to online chess','Read sections 1 to 3 and set up your account with the checklist.'),('Already playing','Read sections 4 to 6 on time controls, ratings and learning from games.'),
  ('Parents','Read section 7 on safety and screen time.'),('Everyone','Use the weekly plan in section 8.')],
 [('Choosing a site','Chess.com, Lichess and ChessKid'),('Setting up your account','Usernames, settings and safety'),('Playing your first games','How a game works online'),
  ('Time controls','Bullet, blitz, rapid and daily'),('Online ratings','What the number means'),('Learning from your games','Analysis, puzzles and tools'),
  ('Safety and fair play','For players and parents'),('A weekly online plan','Practice that works')])

sec(d,1,'Choosing a site','There are many chess sites. These are the ones most of our students use.',
 tbl(['Site','What it offers','Good to know'],[
  ['Chess.com','The largest chess site. Games, puzzles, lessons, tournaments and clubs.','Free to play. Some features, such as unlimited puzzles, lessons and game reviews, need a paid membership.'],
  ['Lichess.org','Free and open source, with no ads. Games, puzzles, studies, analysis and tournaments.','Everything is free. It has a "Kid mode" setting that turns off chat and other social features.'],
  ['ChessKid.com','A site for children from Chess.com, with extra safety controls for parents and schools.','Good for younger children.']])+
 card('Which one should I choose?',bl(['Most players start with Chess.com or Lichess. Both are excellent for games and puzzles.','For younger children, ChessKid or Lichess with Kid mode switched on is a safer start.','If your coach or club runs tournaments on one site, open an account there too.']))+
 '<p class="tip"><b>ChessDepth tools:</b> our free Chess Lab (chessdepth.in/lab) has puzzles, endgames and courses, and ChessDepth AI (chessdepth.in/ai) turns a chess screenshot into a board you can analyse and open on Lichess.</p>')

sec(d,2,'Setting up your account','A few minutes of setup makes online chess safer and more useful.',
 card('Account checklist',ck([
  '<b>Choose a username that does not show your full name, age, school or city.</b>',
  'Use a strong password, and a parent\'s email for young children.',
  'Set your starting level honestly if the site asks (for example "beginner"). This helps you get fair opponents.',
  'Turn on Kid mode (Lichess) or the child account settings (Chess.com and ChessKid) for children.',
  'Choose who can message you or challenge you, or turn chat off.',
  'Turn on move confirmation if the site offers it, especially in slower games, to avoid mouse slips.']),'Step by step')+
 card('Useful settings',tbl(['Setting','Why it helps'],[
  ['Board and piece style','A clear board makes it easier to see the position and avoid blunders.'],
  ['Show legal moves','Helpful for beginners. Turn it off later to train your eyes.'],
  ['Auto-promote to queen','Saves time, but now and then you will need a knight. Know how to choose another piece.'],
  ['Premoves','Let you make a move before your opponent moves. Useful in fast games, dangerous in slow ones.'],
  ['Sound','A sound when your opponent moves helps you notice their move.']])))

sec(d,3,'Playing your first games','An online game works like a game over the board, with a few differences.',
 '<div class="cols">'+card('How a game works',bl(['Choose a time control and press play. The site finds an opponent with a similar rating.','Move by dragging or clicking. The clock switches automatically.','If your time runs out, you lose (unless your opponent cannot possibly checkmate).','You can resign, offer a draw or ask for a takeback, depending on the site.']))+
 card('Differences from over-the-board chess',bl(['No touch-move, but a released piece is a played move.','The site handles draw rules such as repetition, sometimes automatically and sometimes with a claim button.','Illegal moves are impossible: the site will not allow them.','You don\'t need to write the moves; the site records the game for you.']))+'</div>'+
 card('Etiquette online',ck(['Say "hi" or "good game" if you like, but never be rude.','Do not leave a lost game and let your clock run out. Resign instead.','Accept or decline draw offers politely.','Report players who are rude or who you think are cheating. Don\'t accuse them in chat.'])))

sec(d,4,'Time controls','The time control is how much time each player has. It changes the kind of chess you play more than anything else.',
 tbl(['Type','Roughly','Learning value'],[
  ['Bullet','Under 3 minutes each','Very low. Mostly speed and mouse skills.'],
  ['Blitz','3 to 10 minutes','Some. Good for practising openings you know.'],
  ['Rapid','10 minutes or more','High. Time to think and use your checklist.'],
  ['Daily (correspondence)','A day or more per move','High. Lets you think deeply. Rules on help from books or engines differ by site, so read them.']])+
 P('The exact limits differ a little between sites. A time control like <b>10+5</b> means 10 minutes each, plus 5 seconds added after every move (the increment). The increment means you can never run completely out of time in a won position if you move quickly.')+
 card('Our recommendation',bl(['<b>Beginners and children:</b> rapid games, 10+5 or 15+10.','<b>Club players:</b> mostly rapid, with some blitz to practise openings.','<b>Before a tournament:</b> play the slowest games you can, close to the tournament time control.','Avoid bullet until you are a strong player. It builds the habit of moving without thinking.'])))

sec(d,5,'Online ratings','Every site gives you a rating that goes up when you win and down when you lose. It helps the site find opponents of your level.',
 card('What to know',bl([
  'You have a separate rating for each time control: bullet, blitz, rapid and daily.',
  'New accounts change a lot in the first games. Your rating settles after 20 or 30 games.',
  'Online ratings are not the same as FIDE or national ratings, and sites use different scales. A rating of 1200 on one site is not the same as 1200 on another.',
  'Ratings go up and down by tens of points in a day. Look at the trend over months, not one session.']))+
 card('Don\'t play for rating',P('Players who chase rating points often play too many fast games, avoid strong opponents and get upset. Play for good games and learning. If you review your games and solve puzzles, the rating will rise on its own.'))+
 '<p class="tip"><b>Rule of thumb:</b> stop after two losses in a row. Do puzzles, take a break, or look at those two games instead.</p>')

sec(d,6,'Learning from your games','The biggest advantage of online chess is that every game is saved. Players who look at their games improve much faster.',
 card('After every game, take 3 to 5 minutes',ck(['Open the game in the analysis board.','Before turning on the engine, find the move where you think the game changed.','Then turn on the engine and look at your biggest mistake.','Ask "why": did you miss a check, a capture or a threat? Did you rush?','Write one lesson in a notebook.']),'Review')+
 card('Use the computer wisely',bl(['The engine tells you which move is best, but not why. Try to understand the idea, or ask your coach.','Don\'t look at every small inaccuracy. Big mistakes first.','Never use an engine or any help during a game. That is cheating.']))+
 card('Other great tools',bl(['<b>Puzzles:</b> rated puzzles on Chess.com and Lichess, and themed puzzles in our Chess Lab.','<b>Studies and lessons:</b> interactive lessons on Lichess and Chess.com.','<b>Opening explorer:</b> see which moves strong players choose in a position.','<b>ChessDepth AI:</b> analyse a position from a book or screenshot without setting it up by hand.'])))

sec(d,7,'Safety and fair play','Most players on chess sites are friendly. A few simple rules keep online chess safe and fair.',
 card('Safety for children',ck(['Never share your real name, age, school, address, phone number or photos.','Do not move a conversation to another app, email or social media.','Tell a parent if anyone makes you uncomfortable, and use the block and report buttons.','Use Kid mode or child accounts, and keep chat off for young children.','Parents: agree on when and how long online chess is allowed, and keep devices out of bedrooms at night.']),'Players and parents')+
 card('Fair play',bl(['Using an engine, another person or any help during a game is cheating. Accounts are closed, ratings removed and players banned from events.','Some online tournaments ask players to use a camera and share their screen. Follow the organiser\'s rules exactly.','If you think your opponent cheated, report them to the site. Don\'t argue in chat.']))+
 '<p class="warn">Sites change their features, settings and rules from time to time. Check the site\'s own help pages for the latest details, especially the settings for children.</p>')

sec(d,8,'A weekly online plan','A balanced week of online practice for a beginner or club player, about 20 to 30 minutes a day.',
 tbl(['Day','Online practice'],[
  ['Monday','15 puzzles, then 1 rapid game (10+5) and review it'],['Tuesday','Class homework, then a puzzle rush or streak in Chess Lab'],
  ['Wednesday','2 rapid games (15+10), review both'],['Thursday','An endgame lesson or study, then 10 puzzles'],
  ['Friday','Fun day: blitz with friends or a chess variant'],['Saturday','An online tournament or 3 rapid games, then review the losses'],['Sunday','Rest, or play through a famous game or a blog report']])+
 card('My online goals this month',f'<div class="lab">Time control I will play most</div>{lines(1)}<div class="lab">Puzzles per day</div>{lines(1)}<div class="lab">Games I will review each week</div>{lines(1)}<div class="lab">One habit I want to build</div>{lines(1)}'))
closing(d,[('ChessDepth Notation Helpbook','Learn to read and write chess moves, so you can follow lessons, books and your own online games. Free.','chessdepth.in/shop')])
d.render('/tmp/online.html'); to_pdf('/tmp/online.html','/home/claude/site/repo/downloads/chessdepth-play-chess-online.pdf')
