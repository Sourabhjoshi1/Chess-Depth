# ChessDepth blindfold practice workbooks, Books 2 and 3 for every level (8 more free PDFs).
# Same design and rules as build.py: every answer is worked out with python-chess, and the mates
# come from puzzles.py (each with exactly one winning first move, checked with Stockfish).
# Usage (from this folder): python3 build2.py OUTDIR
import sys, json, random, math, chess
from build import (Book, STEPS, OUT, sqn, light, knight_targets, knight_route, bishop_reach, pieces_text, moves_text,
                   describe, opening_questions, mate_items, play, WORD)

# ---------- more opening lines (checked by python-chess when used) ----------
OPEN_SHORT2 = [
  ("Petroff Defence", "e4 e5 Nf3 Nf6 Nxe5 d6 Nf3 Nxe4"), ("Vienna Game", "e4 e5 Nc3 Nf6 f4 d5"),
  ("Scandinavian Defence", "e4 d5 exd5 Qxd5 Nc3 Qa5"), ("French Defence, Advance", "e4 e6 d4 d5 e5 c5 c3 Nc6"),
  ("Slav Defence", "d4 d5 c4 c6 Nf3 Nf6 Nc3"), ("English Opening", "c4 e5 Nc3 Nf6 g3 d5 cxd5 Nxd5"),
]
OPEN_SHORT3 = [
  ("King's Gambit Accepted", "e4 e5 f4 exf4 Nf3 g5"), ("Pirc Defence", "e4 d6 d4 Nf6 Nc3 g6 f4 Bg7"),
  ("Two Knights Defence", "e4 e5 Nf3 Nc6 Bc4 Nf6 Ng5 d5 exd5"), ("London System", "d4 d5 Bf4 Nf6 e3 e6 Nf3 c5"),
  ("Dutch Defence", "d4 f5 g3 Nf6 Bg2 g6 Nf3 Bg7"), ("Alekhine's Defence", "e4 Nf6 e5 Nd5 d4 d6 Nf3"),
]
OPEN_MID2 = [
  ("Nimzo-Indian Defence", "d4 Nf6 c4 e6 Nc3 Bb4 e3 O-O Bd3 d5 Nf3 c5 O-O"),
  ("Grünfeld Defence", "d4 Nf6 c4 g6 Nc3 d5 cxd5 Nxd5 e4 Nxc3 bxc3 Bg7 Nf3 c5"),
  ("Sicilian Dragon", "e4 c5 Nf3 d6 d4 cxd4 Nxd4 Nf6 Nc3 g6 Be3 Bg7 f3 O-O Qd2 Nc6"),
  ("Slav Defence, Main Line", "d4 d5 c4 c6 Nf3 Nf6 Nc3 dxc4 a4 Bf5 e3 e6 Bxc4 Bb4"),
  ("Ruy Lopez, Berlin", "e4 e5 Nf3 Nc6 Bb5 Nf6 O-O Nxe4 d4 Nd6 Bxc6 dxc6 dxe5 Nf5"),
  ("French Defence, Tarrasch", "e4 e6 d4 d5 Nd2 Nf6 e5 Nfd7 Bd3 c5 c3 Nc6 Ne2 cxd4 cxd4"),
]
OPEN_MID3 = [
  ("Italian Game, Two Knights", "e4 e5 Nf3 Nc6 Bc4 Nf6 d3 Be7 O-O O-O Re1 d6 c3 Na5 Bb5 a6"),
  ("Queen's Indian Defence", "d4 Nf6 c4 e6 Nf3 b6 g3 Bb7 Bg2 Be7 O-O O-O Nc3 Ne4"),
  ("Catalan Opening", "d4 Nf6 c4 e6 g3 d5 Bg2 Be7 Nf3 O-O O-O dxc4 Qc2 a6 Qxc4 b5"),
  ("Scotch Four Knights", "e4 e5 Nf3 Nc6 Nc3 Nf6 d4 exd4 Nxd4 Bb4 Nxc6 bxc6 Bd3 d5 exd5"),
  ("Caro-Kann, Advance", "e4 c6 d4 d5 e5 Bf5 Nf3 e6 Be2 c5 Be3 Nd7 O-O Ne7"),
  ("King's Indian, Sämisch", "d4 Nf6 c4 g6 Nc3 Bg7 e4 d6 f3 O-O Be3 e5 d5 Nh5 Qd2"),
]
OPEN_LONG2 = [
  ("Sicilian Najdorf, 6.Bg5", "e4 c5 Nf3 d6 d4 cxd4 Nxd4 Nf6 Nc3 a6 Bg5 e6 f4 Be7 Qf3 Qc7 O-O-O Nbd7 g4 b5 Bxf6 Nxf6 g5 Nd7"),
  ("Ruy Lopez, Marshall Attack", "e4 e5 Nf3 Nc6 Bb5 a6 Ba4 Nf6 O-O Be7 Re1 b5 Bb3 O-O c3 d5 exd5 Nxd5 Nxe5 Nxe5 Rxe5 c6 d4 Bd6 Re1 Qh4"),
  ("Nimzo-Indian, Rubinstein", "d4 Nf6 c4 e6 Nc3 Bb4 e3 O-O Bd3 d5 Nf3 c5 O-O Nc6 a3 Bxc3 bxc3 dxc4 Bxc4 Qc7 Bd3 e5"),
  ("Grünfeld, Exchange", "d4 Nf6 c4 g6 Nc3 d5 cxd5 Nxd5 e4 Nxc3 bxc3 Bg7 Nf3 c5 Rb1 O-O Be2 cxd4 cxd4 Qa5+ Bd2 Qxa2 O-O"),
  ("Catalan, Open", "d4 Nf6 c4 e6 g3 d5 Bg2 Be7 Nf3 O-O O-O dxc4 Qc2 a6 Qxc4 b5 Qc2 Bb7 Bd2 Be4 Qc1 Bb7"),
  ("Semi-Slav, Meran", "d4 d5 c4 c6 Nf3 Nf6 Nc3 e6 e3 Nbd7 Bd3 dxc4 Bxc4 b5 Bd3 Bb7 O-O a6 e4 c5 d5 Qc7"),
]
OPEN_LONG3 = [
  ("King's Indian, Mar del Plata", "d4 Nf6 c4 g6 Nc3 Bg7 e4 d6 Nf3 O-O Be2 e5 O-O Nc6 d5 Ne7 Ne1 Nd7 Nd3 f5 Bd2 Nf6 f3 f4"),
  ("Sicilian Sveshnikov", "e4 c5 Nf3 Nc6 d4 cxd4 Nxd4 Nf6 Nc3 e5 Ndb5 d6 Bg5 a6 Na3 b5 Bxf6 gxf6 Nd5 f5"),
  ("French Defence, Classical", "e4 e6 d4 d5 Nc3 Nf6 Bg5 Be7 e5 Nfd7 Bxe7 Qxe7 f4 O-O Nf3 c5 Qd2 Nc6 O-O-O c4"),
  ("Queen's Gambit Accepted", "d4 d5 c4 dxc4 Nf3 Nf6 e3 e6 Bxc4 c5 O-O a6 Qe2 b5 Bb3 Bb7 Rd1 Nbd7 Nc3 Qb8"),
  ("English, Four Knights", "c4 e5 Nc3 Nf6 Nf3 Nc6 g3 d5 cxd5 Nxd5 Bg2 Nb6 O-O Be7 d3 O-O a3 Be6 b4 a5"),
  ("Caro-Kann, Panov", "e4 c6 d4 d5 exd5 cxd5 c4 Nf6 Nc3 e6 Nf3 Be7 cxd5 Nxd5 Bd3 Nc6 O-O O-O Re1 Bf6"),
]
# Famous finishes (players, event, moves, ply where the reader takes over). All end in mate; checked below.
FAMOUS2 = [
  ("Anderssen vs Kieseritzky (the Immortal Game)", "London 1851", "e4 e5 f4 exf4 Bc4 Qh4+ Kf1 b5 Bxb5 Nf6 Nf3 Qh6 d3 Nh5 Nh4 Qg5 Nf5 c6 g4 Nf6 Rg1 cxb5 h4 Qg6 h5 Qg5 Qf3 Ng8 Bxf4 Qf6 Nc3 Bc5 Nd5 Qxb2 Bd6 Bxg1 e5 Qxa1+ Ke2 Na6 Nxg7+ Kd8 Qf6+ Nxf6 Be7#", 40),
  ("Greco vs NN", "1620", "e4 e5 Nf3 f6 Nxe5 fxe5 Qh5+ Ke7 Qxe5+ Kf7 Bc4+ d5 Bxd5+ Kg6 h4 h5 Bxb7 Bxb7 Qf5+ Kh6 d4+ g5 Qf7 Qe7 hxg5+ Qxg5 Rxh5#", 24),
]
FAMOUS3 = [
  ("Anderssen vs Dufresne (the Evergreen Game)", "Berlin 1852", "e4 e5 Nf3 Nc6 Bc4 Bc5 b4 Bxb4 c3 Ba5 d4 exd4 O-O d3 Qb3 Qf6 e5 Qg6 Re1 Nge7 Ba3 b5 Qxb5 Rb8 Qa4 Bb6 Nbd2 Bb7 Ne4 Qf5 Bxd3 Qh5 Nf6+ gxf6 exf6 Rg8 Rad1 Qxf3 Rxe7+ Nxe7 Qxd7+ Kxd7 Bf5+ Ke8 Bd7+ Kf8 Bxe7#", 40),
]
# Opening traps for the Intermediate books: replay the moves blindfold, then find the finish (forced from the given ply).
TRAPS2 = [
  ("The Budapest trap", "d4 Nf6 c4 e5 dxe5 Ng4 Bf4 Nc6 Nf3 Bb4+ Nbd2 Qe7 a3 Ngxe5 axb4 Nd3#", 15),
  ("The Englund Gambit trap", "d4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Bc3 Bb4 Qd2 Bxc3 Qxc3 Qc1#", 15),
]
TRAPS3 = [
  ("The Blackburne Shilling trap", "e4 e5 Nf3 Nc6 Bc4 Nd4 Nxe5 Qg5 Nxf7 Qxg2 Rf1 Qxe4+ Be2 Nf3#", 13),
  ("Légal's mate", "e4 e5 Nf3 d6 Bc4 Bg4 Nc3 g6 Nxe5 Bxd1 Bxf7+ Ke7 Nd5#", 10),
]

def trap_items(lst):
    qa = []
    for name, mv, stop in lst:
        b, sans = play(mv); assert b.is_checkmate(), name
        n = math.ceil((len(sans) - stop) / 2)
        qa.append(('<b>%s</b><br/>%s<br/><i>%s to play and mate in %d.</i>' % (name, moves_text(sans[:stop]), side_word(stop), n), moves_text(sans[stop:], stop)))
    return qa

def J(f, a, b): return json.load(open(f))[a:b]
def side_word(ply): return 'White' if ply % 2 == 0 else 'Black'

# ---------- new kinds of exercise ----------
def square_steps(r, n):
    qa = []
    dirs = [('up', 0, 1), ('down', 0, -1), ('to the right', 1, 0), ('to the left', -1, 0)]
    while len(qa) < n:
        s = r.randrange(64); f, k = chess.square_file(s), chess.square_rank(s)
        (d1, dx1, dy1), (d2, dx2, dy2) = r.sample(dirs, 2)
        if dx1 and dx2 or dy1 and dy2: continue
        a, b = r.randint(1, 4), r.randint(1, 4); nf, nk = f + dx1 * a + dx2 * b, k + dy1 * a + dy2 * b
        if not (0 <= nf < 8 and 0 <= nk < 8): continue
        t = chess.square(nf, nk)
        qa.append(('Start on %s. Go %d square%s %s, then %d %s.' % (sqn(s), a, '' if a == 1 else 's', d1, b, d2), '%s (a %s square)' % (sqn(t), 'light' if light(t) else 'dark')))
    return qa

def diagonal_squares(pairs):
    qa = []
    for a, b in pairs:
        A, B = chess.parse_square(a), chess.parse_square(b)
        sq = list(chess.SquareSet(chess.between(A, B))) + [B]
        sq = sorted(sq, key=lambda s: chess.square_distance(A, s))
        qa.append(('Name every square a bishop crosses from %s to %s' % (a, b), ', '.join(sqn(s) for s in sq)))
    return qa

def queen_reach(sqs):
    out = []
    for s in sqs:
        q = len(chess.SquareSet(chess.BB_DIAG_ATTACKS[s][0])) + 14
        out.append(('Queen on %s' % sqn(s), '%d squares (14 like a rook, plus %d on the diagonals)' % (q, q - 14)))
    return out

def check_or_not(r, n):
    qa = []
    while len(qa) < n:
        b = chess.Board(None)
        bk, wk = r.sample(range(64), 2)
        if chess.square_distance(bk, wk) < 2: continue
        b.set_piece_at(bk, chess.Piece(chess.KING, chess.BLACK)); b.set_piece_at(wk, chess.Piece(chess.KING, chess.WHITE))
        pt = r.choice([chess.QUEEN, chess.ROOK, chess.BISHOP, chess.KNIGHT])
        s = r.choice([x for x in range(64) if not b.piece_at(x)]); b.set_piece_at(s, chess.Piece(pt, chess.WHITE))
        b.turn = chess.BLACK
        if not b.is_valid() and not b.is_check(): continue
        chk = b.is_check()
        if chk != (len(qa) % 2 == 0): continue                           # alternate: check, no check, check...
        qa.append(('White: K%s, %s%s. Black: K%s. Is the black king in check?' % (sqn(wk), 'QRBN'[[chess.QUEEN, chess.ROOK, chess.BISHOP, chess.KNIGHT].index(pt)], sqn(s), sqn(bk)),
                   ('yes, from the %s on %s' % (WORD[pt], sqn(s))) if chk else 'no'))
    r.shuffle(qa)
    return qa

def count_moves_items(r, fens, kind):
    qa = []
    for f in fens:
        b = chess.Board(f); b.turn = chess.WHITE
        if kind == 'captures':
            ms = [m for m in b.legal_moves if b.is_capture(m)]; ask = 'How many captures can White make? Name them.'
        else:
            ms = [m for m in b.legal_moves if b.gives_check(m)]; ask = 'How many checking moves does White have? Name them.'
        qa.append(('%s<br/><i>%s</i>' % (pieces_text(b), ask), '%d: %s' % (len(ms), ', '.join(sorted(b.san(m) for m in ms)) or 'none')))
    return qa

def famous_items(lst):
    qa = []
    for players, event, mv, stop in lst:
        b, sans = play(mv); assert b.is_checkmate(), players
        n = math.ceil((len(sans) - stop) / 2)
        qa.append(('<b>%s, %s</b><br/>%s<br/><i>%s to play and mate in %d. Write the whole line.</i>' % (players, event, moves_text(sans[:stop]) if stop else '(start from the opening position)', side_word(stop), n),
                   moves_text(sans[stop:], stop)))
    return qa

def openings(bk, r, lst, n_q, extra, cols):
    for name, mv in lst:
        txt, qs = opening_questions(name, mv, r, n_q, extra)
        bk.P('<b>%s:</b> %s' % (name, txt), 'body'); bk.items(qs, cols=cols)

LEVELS = {'Beginner': ('rating up to 1000', 'BEGINNER · UP TO 1000', 'beginner'), 'Intermediate': ('rating 1000 to 1500', 'INTERMEDIATE · 1000 TO 1500', 'intermediate'),
          'Advanced': ('rating 1500 to 1900', 'ADVANCED · 1500 TO 1900', 'advanced'), 'Elite': ('rating 1900 and above', 'ELITE · 1900 AND ABOVE', 'elite')}
def new_book(level, v, lead):
    sub, rng, slug = LEVELS[level]
    bk = Book(level + ' · Book %d' % v, sub)
    bk.intro('Blindfold Practice: %s, Book %d' % (level, v), rng.replace(' · ', ' · BOOK %d · ' % v, 1), lead, STEPS)
    return bk, '/chessdepth-blindfold-practice-%s-%d.pdf' % (slug, v)

def beginner(v):
    r = random.Random(1100 + v)
    bk, fn = new_book('Beginner', v, 'More square work, your first checks seen without a board, short openings and new mates in one. Do Book 1 first if you have not already.' if v == 2 else
                      'The last beginner book: walk around the board in your head, trace diagonals, spot checks and solve a fresh set of mates in one.')
    bk.section('Light or dark?', 'Is the square light or dark? Remember: a1 is dark and h1 is light.')
    bk.items([(sqn(s), 'light' if light(s) else 'dark') for s in r.sample(range(64), 16)], cols=2, inline=True)
    bk.section('Walk around the board', 'Start on the first square and follow the directions ("up" means towards Black\'s side). Where do you finish?')
    bk.items(square_steps(r, 10), cols=1)
    if v == 2:
        bk.section('Knight jumps', 'A knight stands alone. Name every square it can jump to.')
        ks = [chess.parse_square(s) for s in ['c3', 'h1', 'e8', 'b6', 'g5', 'a4', 'd2', 'f7']]
        bk.items([('Knight on %s' % sqn(s), '%d squares: %s' % (len(knight_targets(s)), ', '.join(sqn(t) for t in knight_targets(s)))) for s in ks], cols=2)
    else:
        bk.section('Along the diagonal', 'Name every square a bishop passes on its way, including the last one.')
        bk.items(diagonal_squares([('c1', 'h6'), ('a8', 'h1'), ('b1', 'h7'), ('f1', 'a6'), ('h3', 'c8'), ('a2', 'g8')]), cols=1)
    bk.section('Check or not?', 'Picture the three pieces. Is the black king in check?')
    bk.items(check_or_not(r, 8), cols=1)
    bk.section('Follow the opening', 'Play these moves in your head from the starting position, then answer without looking back.')
    openings(bk, r, OPEN_SHORT2 if v == 2 else OPEN_SHORT3, 2, False, 2)
    bk.section('Blindfold mate in one', 'Picture the pieces, then find the one move that gives checkmate.')
    bk.items(mate_items(J('m1_beg_b.json', 0, 13) if v == 2 else J('m1_beg_b.json', 13, 26), 1), cols=1, space=2)
    bk.build(OUT + fn, 'Next: ' + ('try Beginner Book 3, ' if v == 2 else 'move on to the Intermediate workbooks, ') + 'and play the Easy drills on chessdepth.in/blindfold/.')

def intermediate(v):
    r = random.Random(1200 + v)
    bk, fn = new_book('Intermediate', v, 'Queens and bishops on an empty board, long knight routes, new opening lines and fresh mates in one and two, all from the written position.' if v == 2 else
                      'The last intermediate book: diagonals, checks, longer knight routes, six new opening lines and a new set of two-move mates.')
    if v == 2:
        bk.section('Queen reach', 'A queen stands alone on an empty board. How many squares can it reach in one move?')
        bk.items(queen_reach([chess.parse_square(s) for s in ['d4', 'a1', 'e6', 'h5', 'c2', 'f7', 'b4', 'g1']]), cols=2)
    else:
        bk.section('Along the diagonal', 'Name every square a bishop crosses, including the last one.')
        bk.items(diagonal_squares([('a1', 'h8'), ('h2', 'b8'), ('c8', 'h3'), ('a5', 'd8'), ('g1', 'a7'), ('e1', 'h4')]), cols=1)
    bk.section('Knight routes', 'Fewest knight moves from the first square to the second, and one route.')
    pairs = [('a1', 'c3'), ('b2', 'b3'), ('e1', 'e8'), ('h8', 'a1'), ('d5', 'e4'), ('c1', 'h3'), ('g7', 'b2'), ('f1', 'f8')] if v == 2 else \
            [('a8', 'b7'), ('h1', 'h8'), ('c4', 'd5'), ('e5', 'a1'), ('b8', 'g7'), ('d1', 'd8'), ('a4', 'h5'), ('g3', 'c7')]
    bk.items([('%s to %s' % (a, b), '%d moves: %s' % (len(knight_route(chess.parse_square(a), chess.parse_square(b))) - 1, ' – '.join(sqn(s) for s in knight_route(chess.parse_square(a), chess.parse_square(b))))) for a, b in pairs], cols=2)
    bk.section('Check or not?', 'Is the black king in check? If yes, name the checking piece.')
    bk.items(check_or_not(r, 8), cols=1)
    bk.section('Follow the opening', 'Play the moves in your head, then answer without looking back.')
    openings(bk, r, OPEN_MID2 if v == 2 else OPEN_MID3, 2, False, 2)
    bk.section('Opening traps', 'Replay the moves in your head from the starting position, then find the mate. No board!')
    bk.items(trap_items(TRAPS2 if v == 2 else TRAPS3), cols=1)
    bk.section('Blindfold mate in one', 'Find the one mating move.')
    bk.items(mate_items(J('m1_int_b.json', 0, 13) if v == 2 else J('m1_int_b.json', 13, 26), 1), cols=1)
    bk.section('Blindfold mate in two', 'White plays, Black replies, White mates. Write the full line.')
    bk.items(mate_items(J('m2_int_b.json', 0, 11) if v == 2 else J('m2_int_b.json', 11, 22), 2), cols=1)
    bk.build(OUT + fn, 'Next: ' + ('try Intermediate Book 3, ' if v == 2 else 'move on to the Advanced workbooks, ') + 'and play the Medium drills on chessdepth.in/blindfold/.')

def advanced(v):
    r = random.Random(1300 + v)
    bk, fn = new_book('Advanced', v, 'Calculation without a board: count captures and checks in full positions, follow long main lines, and solve new two-move mates.' if v == 2 else
                      'The last advanced book: hold busy positions, find every check, follow six more main lines and solve a fresh set of mates in two.')
    holds = J('hold_b.json', 0, 7) if v == 2 else J('hold_b.json', 7, 14)
    bk.section('Count the captures' if v == 2 else 'Count the checks', 'Read the position once, then answer without looking back at it.')
    bk.items(count_moves_items(r, [p['fen'] for p in holds[:4]], 'captures' if v == 2 else 'checks'), cols=1)
    bk.section('Hold the position', 'Read the position, then answer both questions without looking back.')
    qa = []
    for p in holds[4:7]:
        b = chess.Board(p['fen']); b.turn = chess.WHITE
        cands = [s for s in chess.SquareSet(b.occupied_co[chess.WHITE]) if b.piece_at(s).piece_type in (chess.QUEEN, chess.ROOK, chess.BISHOP, chess.KNIGHT)]
        if not cands: continue
        s = r.choice(cands); pc = b.piece_at(s); ms = [m for m in b.legal_moves if m.from_square == s]
        att = [t for t in chess.SquareSet(b.attacks_mask(s)) if b.piece_at(t) and b.piece_at(t).color == chess.BLACK]
        qa.append(('%s<br/><i>a) How many legal moves does the white %s on %s have?  b) Which black pieces does it attack?</i>' % (pieces_text(b), WORD[pc.piece_type], sqn(s)),
                   'a) %d: %s.  b) %s' % (len(ms), ', '.join(sorted(sqn(m.to_square) for m in ms)) or 'none', ', '.join('%s on %s' % (WORD[b.piece_at(t).piece_type], sqn(t)) for t in att) or 'none')))
    bk.items(qa, cols=1)
    bk.section('Follow the opening', 'Long main lines. Play them in your head, then answer the three questions.')
    openings(bk, r, (OPEN_LONG2 if v == 2 else OPEN_LONG3)[:4], 2, True, 1)
    bk.section('Blindfold mate in two', 'Find the first move, Black\'s best reply and the mate.')
    bk.items(mate_items(J('m2_adv_b.json', 0, 12) if v == 2 else J('m2_adv_b.json', 12, 24), 2), cols=1)
    bk.build(OUT + fn, 'Next: ' + ('try Advanced Book 3, ' if v == 2 else 'take on the Elite workbooks, ') + 'and play the Hard drills on chessdepth.in/blindfold/.')

def elite(v):
    r = random.Random(1400 + v)
    bk, fn = new_book('Elite', v, 'Famous attacking games played in your head, long theoretical lines, checks in crowded positions, and new mates in two and three.' if v == 2 else
                      'The last elite book: opening traps and classics replayed from memory, six more main lines, and a fresh set of crowded mates.')
    bk.section('Famous finishes', 'Play the game in your head from the start, without a board. Then find the mate and write the whole line.')
    bk.items(famous_items(FAMOUS2 if v == 2 else FAMOUS3), cols=1, space=4)
    bk.section('Count the checks', 'Read the position once. How many checking moves does White have? Name them all.')
    holds = J('hold_b.json', 14, 18) if v == 2 else J('hold_b.json', 18, 22)
    bk.items(count_moves_items(r, [p['fen'] for p in holds[:3]], 'checks'), cols=1)
    bk.section('Opening main lines', 'Play each line in your head, then answer the three questions.')
    openings(bk, r, (OPEN_LONG2 if v == 2 else OPEN_LONG3)[2:], 2, True, 1)
    bk.section('Crowded mate in two', 'Many pieces, and only one first move works.')
    bk.items(mate_items(J('m2_eli_b.json', 0, 9) if v == 2 else J('m2_eli_b.json', 9, 18), 2), cols=1)
    bk.section('Blindfold mate in three', 'White\'s first move, the best defence, and mate on the third move. Write the main line.')
    bk.items(mate_items(J('m3_b.json', 0, 11) if v == 2 else J('m3_b.json', 11, 22), 3), cols=1)
    bk.build(OUT + fn, 'Next: ' + ('try Elite Book 3, ' if v == 2 else '') + 'play full blindfold games against the computer on chessdepth.in/blindfold/, and replay your own games in your head.')

if __name__ == '__main__':
    only = sys.argv[2:] or ['beginner', 'intermediate', 'advanced', 'elite']
    for name in only:
        for v in (2, 3):
            try: globals()[name](v); print('built', name, v)
            except FileNotFoundError as e: print('skipped', name, v, e)
