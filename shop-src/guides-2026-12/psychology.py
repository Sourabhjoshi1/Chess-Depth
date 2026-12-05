# The Young Chess Mind (free guide). python3 psychology.py
from common import *
d=Doc('The Young Chess Mind',CSS)
cover(d,'♚','Free guide for students, parents and coaches','The Young<br>Chess Mind',
 'The psychology of young chess players: emotions, nerves, focus, motivation and how to bounce back from a loss',
 ['Handling losses','Tournament nerves','Focus','Motivation','Healthy habits'],'For students aged 6 to 16, their parents and their coaches')
intro(d,'Young players rarely lose because they do not know enough chess. More often they lose because they rushed, got upset after a mistake, felt nervous or stopped concentrating. This guide explains what is going on in a young player\'s mind at the board and gives simple, practical tools for students, parents and coaches.',
 [('Students','Read the sections on nerves, focus and losing. Try one tool at a time in your games.'),
  ('Parents','Read the sections on emotions, motivation and what to say after a game. Small words make a big difference.'),
  ('Coaches','Use the reflection sheet after games and the routines in class.'),
  ('Everyone','Remember: chess skill grows slowly. Habits and attitude grow faster.')],
 [('How young players think','What changes from age 6 to 16'),('Emotions and losing','Why losses hurt and how to recover'),
  ('Nerves and pressure','Calming tools before and during a game'),('Focus at the board','Habits that stop careless mistakes'),
  ('Motivation','Process goals, praise and growth mindset'),('Online chess and tilt','Why "one more game" goes wrong'),
  ('Balance and burnout','Warning signs and keeping chess fun'),('Reflection sheets','Questions to ask after every game')],
 '<p class="warn">This guide shares practical experience from chess coaching. It is not medical or psychological advice. If a child\'s anxiety, sadness or anger seems strong or lasts a long time, please speak to a doctor, school counsellor or qualified professional.</p>')

sec(d,1,'How young players think','Children are not small adults at the chessboard. Their thinking changes a lot as they grow, and good coaching and parenting fit the stage the child is in.',
 tbl(['Age (roughly)','What you often see','What helps'],[
  ['6 to 8','Plays fast, follows one idea, forgets the opponent can also attack. Feels a loss very strongly but forgets it quickly.','Short lessons, lots of games, simple rules of thumb ("Is my piece safe?"). Praise good habits, not results.'],
  ['9 to 12','Starts to calculate two or three moves, learns patterns quickly, compares themselves with friends and ratings.','Clear routines, puzzles every day, small goals like "check every capture". Talk about effort and learning.'],
  ['13 to 16','Can plan and think deeply, but pressure, ratings and school stress grow. Wants more independence.','Let them set their own goals, review games together as equals, protect sleep and balance with school.']])+
 card('Three things every young player struggles with',bl([
  '<b>Impulse.</b> The first move that looks good is played at once. The cure is a routine that slows the hand down, not just "think more".',
  '<b>Seeing only their own plan.</b> Young players often forget to ask what the opponent wants. A single question before every move fixes a lot: "What is my opponent threatening?"',
  '<b>Emotion after a mistake.</b> One blunder leads to two more because the player is upset. Recovering quickly is a skill that can be trained.']))+
 '<p class="tip"><b>Key idea:</b> every age can learn good habits. The habits from this guide matter more than learning one more opening.</p>')

sec(d,2,'Emotions and losing','Losing hurts, especially for children who care. Tears, anger or silence after a game are normal. What matters is what happens next.',
 card('A three-step recovery after a loss',ck([
  '<b>Cool down (10 to 30 minutes).</b> Water, a snack, a short walk. No analysis yet, and no questions about the result.',
  '<b>Talk about feelings, briefly.</b> "That was a tough one. How are you feeling?" Listen more than you speak.',
  '<b>Find one lesson, later.</b> Once calm, look at the game with a coach or alone and write down one thing to do better. One lesson is enough.']),'After the game')+
 card('What parents and coaches say matters',say(
  ['"I saw how hard you fought."','"What did you learn from this game?"','"Mistakes are how every strong player learned."','"Let\'s get a snack, we can look at it later."'],
  ['"Why did you lose to him? He is lower rated."','"You should have won that!"','"I spent all this money and you lost."','Any comparison with brothers, sisters or friends.']))+
 card('For students: a reset you can use during a tournament',bl([
  'Losing one game does not decide a tournament. Strong players lose games too.',
  'Before the next round, say to yourself: "That game is finished. This is a new game."',
  'Do one thing that relaxes you: a short walk, music between rounds, a joke with a friend.',
  'Write your one lesson on the score sheet or in a notebook, then let the game go.']))
)

sec(d,3,'Nerves and pressure','Feeling nervous before an important game is normal and even helpful: it means you care. The goal is not to remove nerves but to stop them taking over.',
 '<div class="cols">'+card('Before the game',ck(['Sleep well the night before. Tired players blunder.','Eat a light meal 1 to 2 hours before the round.','Arrive early so you are not rushing.','Do a few easy puzzles to warm up, not new openings.','Think about your routine, not about the result.']))+
 card('At the board',ck(['Feet flat on the floor, sit up straight.','Breathe slowly: in for 4 counts, hold for 4, out for 4, hold for 4. Repeat three times.','If your heart is racing, look away from the board for a moment.','Focus on the next move only, not on rating points or prizes.','Drink some water.']))+'</div>'+
 card('Pressure from outside',P('Many young players feel pressure from parents, coaches, ratings or friends watching. Signs include not wanting to play, stomach aches before games, or crying even after a win. If you see these, take the focus off results for a while: play for fun, play casual games, celebrate effort.'))+
 card('Words that help before a game',say(['"Enjoy the game and do your best."','"Use your checklist on every move."','"Whatever happens, I\'m proud of you."'],['"You have to win this one."','"This game decides your rating."','"Don\'t lose to this kid."'])))

sec(d,4,'Focus at the board','Most points young players lose come from a short loss of focus: one quick move without checking. These habits protect against that.',
 card('The blunder check before every move',ck([
  '<b>What did my opponent\'s last move do?</b> Does it attack something? Does it threaten mate?',
  '<b>Checks, captures, threats.</b> Look at every check and capture for both sides.',
  '<b>Is the piece I am moving safe on its new square?</b>',
  '<b>Did my move leave anything undefended?</b>']),'Every move')+
 card('Habits that slow the hand down',bl([
  '<b>Sit on your hands</b> when you think you have found a good move, and check it once more.',
  '<b>When you see a good move, look for a better one.</b> This is an old chess saying because it works.',
  '<b>Don\'t touch a piece until you are sure.</b> In serious games you must move the piece you touch.',
  '<b>Write your opponent\'s move first</b>, then think. In FIDE events you may not write your own move before you play it.']))+
 card('Staying focused for a long game',bl([
  'Long games are tiring. When it is your opponent\'s turn, think about their threats and your plan instead of looking around the hall.',
  'Short breaks away from the board are allowed in most events, but your clock keeps running and some events have rules, so check first.',
  'Practise long games at home too. Players who only play 3-minute online games find a 90-minute game very hard.']))
)

sec(d,5,'Motivation','Young players stay motivated when they feel they are improving and enjoying the game. Results come and go; improvement and enjoyment keep children in chess.',
 card('Result goals and process goals',tbl(['Result goal (less in your control)','Process goal (fully in your control)'],[
  ['Win the tournament','Use the blunder check on every move'],['Reach 1500 rating','Solve 15 puzzles every day for a month'],
  ['Beat my friend','Review every tournament game with my coach'],['Never lose','Spend at least 2 minutes on every important move']])+
  P('Set one or two process goals for each tournament. Even after a bad result, a player who met their process goals has done well.'))+
 card('Praise that builds strong players',say(['"You checked every capture, great habit."','"You kept fighting in a worse position."','"You used your time well today."'],['"You\'re a genius!"','"You\'re so talented, you don\'t need to practise."','Praise only for wins.']))+
 '<p class="tip"><b>Growth mindset:</b> children who believe ability grows with practice handle losses better than children who believe they are "naturally good" or "naturally bad". Praise effort, strategies and progress, and share stories of strong players who lost many games on their way up.</p>')

sec(d,6,'Online chess and tilt','Online chess is a great way to practise, but it has a trap: "tilt", playing on while upset, usually faster and worse.',
 card('Signs of tilt',bl(['Clicking "new game" straight after a loss, especially to win rating back.','Playing faster and faster.','Feeling angry at the opponent, the internet or the site.','Losing three or more games in a row.']))+
 card('Simple rules that protect your rating and your mood',ck(['<b>Stop after two losses in a row.</b> Take a break or solve puzzles instead.','Set a time limit before you start, for example 45 minutes.','Play longer time controls (10 minutes or more) to learn. Very fast games build bad habits.','Look at one of your games after every session.','Turn off chat if it upsets you.']))+
 card('For parents',P('Screen time and chess time can mix together. Agree on clear rules: when online chess is allowed, for how long, and that the device goes away at bedtime. Our free guide <b>How to Play Chess Online</b> covers safety settings in detail.')))

sec(d,7,'Balance and burnout','Chess should add to a child\'s life, not take it over. Even very strong juniors need sleep, school, friends, sport and time off.',
 card('Warning signs of burnout',bl(['No longer wants to play or train, or makes excuses before classes.','Gets very upset over small things in chess.','Sleep, school work or mood get worse during tournament periods.','Plays only to please parents or coaches.']))+
 card('What helps',ck(['Plan breaks: a week off after a big tournament is healthy.','Mix serious training with fun: chess variants, puzzles with friends, blitz with family.','Keep physical activity in the week. A fit body helps a tired mind in long games.','Let the child have a say in which tournaments they play.','Talk to the coach if you notice warning signs.']))+
 '<p class="warn">If a child seems very anxious or sad for a long time, or talks about not wanting to do anything at all, please speak to a doctor or school counsellor. Chess can wait.</p>')

def sheet(t):
    return card(t,f'''<div class="lab">Event and round</div>{lines(1)}<div class="lab">Before the game: how did I feel? (calm / nervous / tired / excited)</div>{lines(1)}
<div class="lab">Did I use the blunder check on every move? (always / mostly / sometimes)</div>{lines(1)}<div class="lab">The moment the game changed was move</div>{lines(1)}
<div class="lab">How did I feel after a mistake, and what did I do?</div>{lines(2)}<div class="lab">One thing I did well</div>{lines(1)}<div class="lab">One lesson for next time</div>{lines(1)}''')
d.page('<p class="ans-kicker">Section 8</p><h2 class="h2">Reflection sheets</h2><p class="lead">Fill in one after each serious game, once you are calm. After a few tournaments, read them back: patterns become clear.</p>'+sheet('Game reflection 1'))
d.page('<h2 class="h2">Reflection sheet</h2><p class="lead">Print as many copies as you need.</p>'+sheet('Game reflection 2'))
closing(d,[('A Parent\'s Guide to Chess and Tournaments','Ratings, tournament types, choosing a coach and how to support your child on tournament day. Free.','chessdepth.in/shop')])
d.render('/tmp/psychology.html'); to_pdf('/tmp/psychology.html','/home/claude/site/repo/downloads/chessdepth-young-chess-mind.pdf')
