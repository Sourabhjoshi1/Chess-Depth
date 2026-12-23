# Join self-play runs, check every puzzle again at depth 22 and add the good ones to assets/lab/originals.json.
import json, sys, os, chess, chess.engine
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.environ.get('ORIGINALS') or os.path.join(HERE, '../../assets/lab/originals.json')
def check(x):
    eng = chess.engine.SimpleEngine.popen_uci('/usr/games/stockfish'); eng.configure({'Hash': 128}); b = chess.Board(x['fen']); ok = b.is_valid(); why = 'ok'
    mv = x['moves'].split()
    for k, u in enumerate(mv):
        m = chess.Move.from_uci(u)
        if m not in b.legal_moves: ok, why = False, 'illegal'; break
        if k % 2 == 0:
            r = eng.analyse(b, chess.engine.Limit(depth=22), multipv=2); s1 = r[0]['score'].pov(b.turn); v = s1.score(mate_score=10000)
            a = b.copy(); a.push(m)
            if k == len(mv) - 1 and a.is_checkmate(): b = a; continue      # any mate on the last move is accepted by the trainer
            if r[0]['pv'][0] != m: ok, why = False, 'other best'; break
            if v < 170: ok, why = False, 'not winning'; break
            if len(r) > 1:
                w = r[1]['score'].pov(b.turn); w2 = w.score(mate_score=10000)
                if w2 >= 220 or v - w2 < 170: ok, why = False, 'not unique'; break
        b.push(m)
    eng.quit(); return ok, why
def real_sacrifice(x):
    """The first move really offers material: it can be taken by something cheaper, or nothing defends it."""
    V = {1: 1, 2: 3, 3: 3, 4: 5, 5: 9, 6: 0}; b = chess.Board(x['fen']); m = chess.Move.from_uci(x['moves'].split()[0]); got = b.piece_at(m.to_square); b.push(m)
    v = V[b.piece_at(m.to_square).piece_type] - (V[got.piece_type] if got else 0); taker = [V[b.piece_at(r.from_square).piece_type] for r in b.legal_moves if r.to_square == m.to_square]
    return bool(taker) and (v if not b.attackers(not b.turn, m.to_square) else v - min(taker)) >= 2
if __name__ == '__main__':
    L = [json.loads(l) for f in sys.argv[1:] for l in open(f)]
    d = json.load(open(OUT)); have = {p[1].split()[0] for p in d['puzzles']}; ids = {p[0] for p in d['puzzles']}; pool = []; perGame = {}
    for x in L:
        k = x['fen'].split()[0]; g = x['game']
        near = [y for y in perGame.get(g, []) if abs(y['ply'] - x['ply']) < 8 and y['moves'].split()[0][2:] == x['moves'].split()[0][2:]]
        if k in have or near: continue
        have.add(k); perGame.setdefault(g, []).append(x); pool.append(x)
    with Pool(2) as p: res = p.map(check, pool, chunksize=1)
    import collections; print('checked', len(pool), collections.Counter(w for _, w in res))
    good = sorted((x for x, (ok, _) in zip(pool, res) if ok), key=lambda x: x['rating']); n = 0
    for x in good:
        n += 1
        while f'cdg-{n:03d}' in ids: n += 1
        ids.add(f'cdg-{n:03d}')
        t = [z for z in x['themes'] if z != 'hangingPiece' or len(x['themes']) == 1]; t = [z for z in t if z != 'sacrifice' or real_sacrifice(x)] or ['quietMove' if 'quietMove' in x['themes'] else 'advantage']
        mate = next((f'Mate in {w}: find the first move.' if n2 > 1 else 'Checkmate in one move.' for n2, w in ((1, 'one'), (2, 'two'), (3, 'three')) if f'mateIn{n2}' in t), None)
        d['puzzles'].append([f'cdg-{n:03d}', x['fen'], x['moves'], x['rating'], ' '.join(t), mate or 'From a game: find the winning move.'])
    json.dump(d, open(OUT, 'w'), ensure_ascii=False, separators=(',', ':')); print('added', len(good), 'total', len(d['puzzles']))
