from b2lib import *
import random
eng = flag_engine()
SEEN18 = set()
def ev(b, d=16):
    r = eng.analyse(b, chess.engine.Limit(depth=d))["score"].pov(b.turn); return r
def rand_pos(white_pieces, black_pieces, turn, seed):
    rnd = random.Random(seed)
    while True:
        b = chess.Board(None); b.turn = turn
        sq = rnd.sample(range(64), 2 + len(white_pieces) + len(black_pieces))
        b.set_piece_at(sq[0], chess.Piece(chess.KING, True)); b.set_piece_at(sq[1], chess.Piece(chess.KING, False)); i = 2
        ok = True
        for pt in white_pieces:
            if pt == chess.PAWN and chess.square_rank(sq[i]) in (0, 7): ok = False
            b.set_piece_at(sq[i], chess.Piece(pt, True)); i += 1
        for pt in black_pieces:
            if pt == chess.PAWN and chess.square_rank(sq[i]) in (0, 7): ok = False
            b.set_piece_at(sq[i], chess.Piece(pt, False)); i += 1
        if ok and b.is_valid(): return b
def perpetual(n, seed0):
    """Black to move, down a lot, has Q (+pawns) vs Q+R; eval ~0 and best move is check"""
    out = []; s = seed0
    while len(out) < n:
        s += 1
        b = rand_pos([chess.QUEEN, chess.ROOK, chess.PAWN, chess.PAWN], [chess.QUEEN, chess.PAWN], chess.BLACK, s)
        if b.is_check() or chess.square_rank(b.king(True)) > 1 or chess.square_rank(b.king(False)) < 6: continue
        if any(b.is_capture(m) for m in b.legal_moves if b.piece_type_at(m.to_square) in (chess.QUEEN, chess.ROOK)): continue
        if b.is_attacked_by(True, list(b.pieces(chess.QUEEN, False))[0]): continue
        r = eng.analyse(b, chess.engine.Limit(depth=14), multipv=2)
        s1 = r[0]["score"].pov(b.turn)
        if s1.is_mate() or abs(s1.score()) > 30: continue
        m = r[0]["pv"][0]
        if not b.gives_check(m): continue
        s2 = r[1]["score"].pov(b.turn) if len(r) > 1 else None
        if s2 is not None and not s2.is_mate() and s2.score() > -300: continue
        if s2 is not None and s2.is_mate() and s2.mate() > 0: continue
        if b.fen() in SEEN18: continue
        SEEN18.add(b.fen())
        out.append((b.fen(), b.san(m), b.variation_san(r[0]["pv"][:6])))
    return out
def stalemate_trick(n, seed0):
    """Black to move, black K boxed (no king moves), black has R (+ maybe pawns blocked); white up a lot; eval ~0, best is rook move that is check or offers"""
    out = []; s = seed0
    while len(out) < n:
        s += 1
        b = rand_pos([chess.QUEEN, chess.PAWN, chess.PAWN], [chess.ROOK], chess.BLACK, s)
        if b.is_check(): continue
        k = b.king(False)
        if any(b.piece_type_at(m.from_square) == chess.KING for m in b.legal_moves): continue
        if b.is_attacked_by(True, list(b.pieces(chess.ROOK, False))[0]): continue
        r = eng.analyse(b, chess.engine.Limit(depth=14), multipv=2)
        s1 = r[0]["score"].pov(b.turn)
        if s1.is_mate() or abs(s1.score()) > 30: continue
        s2 = r[1]["score"].pov(b.turn) if len(r) > 1 else None
        if s2 is not None and (s2.is_mate() and s2.mate() > 0 or (not s2.is_mate() and s2.score() > -300)): continue
        mv = r[0]["pv"][0]; c = b.copy(); c.push(mv)
        rs = list(c.pieces(chess.ROOK, False))
        caps = [x for x in c.legal_moves if rs and x.to_square == rs[0]]
        if not caps or not all((lambda d: (d.push(x), d.is_stalemate())[1])(c.copy()) for x in caps): continue
        if b.fen() in SEEN18: continue
        SEEN18.add(b.fen())
        out.append((b.fen(), b.san(mv), b.variation_san(r[0]["pv"][:4])))
    return out
def kqk_stalemate_q(n, seed0):
    out = []; s = seed0
    while len(out) < n:
        s += 1
        b = rand_pos([chess.QUEEN], [], chess.WHITE, s)
        k = b.king(False)
        if b.is_check() or not (chess.square_rank(k) in (0, 7) or chess.square_file(k) in (0, 7)): continue
        stal = []; mates = []
        for m in b.legal_moves:
            c = b.copy(); c.push(m)
            if c.is_stalemate() and b.piece_type_at(m.from_square) == chess.QUEEN: stal.append(b.san(m))
            if c.is_checkmate(): mates.append(b.san(m))
        if 1 <= len(stal) <= 3 and b.fen() not in SEEN18:
            SEEN18.add(b.fen()); out.append((b.fen(), sorted(stal), sorted(mates)))
    return out
def classify(n, seed0):
    out = []; s = seed0; kinds = {"stalemate": 0, "checkmate": 0, "neither": 0}
    while len(out) < n:
        s += 1
        b = rand_pos([chess.QUEEN] if s % 2 else [chess.ROOK, chess.PAWN], [chess.PAWN], chess.BLACK, s)
        kd = "stalemate" if b.is_stalemate() else "checkmate" if b.is_checkmate() else "neither"
        if kd == "neither":
            if len(list(b.legal_moves)) > 2: continue
        if kinds[kd] >= (n + 2) // 3: continue
        if b.fen() in SEEN18: continue
        SEEN18.add(b.fen()); kinds[kd] += 1; out.append((b.fen(), kd))
    return out

def trick_note(fen, san):
    b = chess.Board(fen); b.push_san(san)
    r = list(b.pieces(chess.ROOK, False))
    caps = [m for m in b.legal_moves if r and m.to_square == r[0]]
    if caps and all((lambda c: (c.push(m), c.is_stalemate())[1])(b.copy()) for m in caps):
        return "If White takes the rook, it is stalemate."
    return "The rook keeps checking, and White cannot escape without allowing stalemate or a repetition."
