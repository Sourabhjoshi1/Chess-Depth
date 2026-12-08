"""Shared helpers for Beginner II sessions."""
from cdb2 import *
from cdb2 import _mark, _used_now
import random

SRC = r" \textit{(Positions from real games, Lichess puzzle database.)}"
def X(s): return s.replace('#', r'\#')
def S(fen): return side(fen)

def best_item(x, q=None, note=""):
    fen, sol = x["fen"], x["sol"]
    a = rf"\textbf{{{X(sol[0])}}}" + (rf". {line_text(fen, sol)}" if len(sol) > 1 else "")
    a += ("." if not a.endswith(".") else "") + (" " + note if note else "")
    return dict(fen=fen, q=q or rf"{S(fen)} to move. Find the best move.", a=a)

def mate_item(x, n=None):
    fen, sol = x["fen"], x["sol"]; n = n or (len(sol) + 1) // 2
    return best_item(x, rf"{S(fen)} to move. Mate in {'one' if n == 1 else 'two' if n == 2 else 'three'}.")

def final_board(fen, sol):
    b = chess.Board(fen)
    for m in sol: b.push_san(m)
    return b

def mate_shape(fen, sol):
    """describe the final mate: checking pieces, king square, helpers"""
    b = final_board(fen, sol)
    if not b.is_checkmate(): return None
    k = b.king(b.turn); win = not b.turn
    checkers = [b.piece_type_at(s) for s in b.checkers()]
    near = [s for s in chess.SquareSet(chess.BB_KING_ATTACKS[k])]
    helpers = set()
    for s in near:
        for a in b.attackers(win, s): helpers.add(b.piece_type_at(a))
    own_block = sum(1 for s in near if b.piece_at(s) and b.piece_at(s).color == b.turn)
    return dict(k=k, checkers=checkers, helpers=helpers, own_block=own_block, board=b, win=win)

def is_smothered(fen, sol):
    m = mate_shape(fen, sol); return bool(m) and m["checkers"] == [chess.KNIGHT] and all(
        (m["board"].piece_at(s) and m["board"].piece_at(s).color != m["win"]) for s in chess.SquareSet(chess.BB_KING_ATTACKS[m["k"]]))
def is_back_rank(fen, sol):
    m = mate_shape(fen, sol)
    if not m: return False
    r = chess.square_rank(m["k"]); b = m["board"]
    if r not in (0, 7): return False
    cs = list(b.checkers()); return len(cs) == 1 and b.piece_type_at(cs[0]) in (chess.ROOK, chess.QUEEN) and chess.square_rank(cs[0]) == r
def is_rook_knight(fen, sol):
    m = mate_shape(fen, sol)
    return bool(m) and set(m["checkers"]) & {chess.ROOK, chess.QUEEN} and chess.KNIGHT in m["helpers"] and not is_back_rank(fen, sol) or (bool(m) and m["checkers"] == [chess.KNIGHT] and chess.ROOK in m["helpers"])
def is_queen_bishop(fen, sol):
    m = mate_shape(fen, sol)
    if not m or m["checkers"] != [chess.QUEEN]: return False
    b = m["board"]; q = list(b.checkers())[0]
    return any(b.piece_type_at(a) == chess.BISHOP for a in b.attackers(m["win"], q))
def is_two_bishops(fen, sol):
    m = mate_shape(fen, sol)
    if not m or m["checkers"] != [chess.BISHOP]: return False
    b = m["board"]; return len(b.pieces(chess.BISHOP, m["win"])) >= 2 and chess.BISHOP in m["helpers"]

def loose(fen, color, minval=1):
    b = chess.Board(fen); out = []
    for sq, p in b.piece_map().items():
        if p.color == color and p.piece_type != chess.KING and VAL[p.piece_type] >= minval and not b.is_attacked_by(color, sq):
            out.append((p.piece_type, chess.square_name(sq)))
    return sorted(out, key=lambda x: (-VAL[x[0]], x[1]))

def no_mate(st, so, p=None): return not any(m.endswith('#') for m in so)
def first_is(piece):
    return lambda st, so, p=None: mover(st, so[0]) == piece
def both(*fs): return lambda st, so, p=None: all(f(st, so, p) for f in fs)
def black(st, so, p=None): return not chess.Board(st).turn
def white(st, so, p=None): return chess.Board(st).turn

def fill(p, n, *specs):
    """specs: (theme, kwargs) tried in order until n items"""
    out = []
    for theme, kw, mk in specs:
        if len(out) >= n: break
        for x in pick(theme, n - len(out), **kw): out.append(mk(x))
    assert len(out) == n, (n, len(out), specs[0][0])
    return out

def flag_engine():
    return chess.engine.SimpleEngine.popen_uci("/usr/games/stockfish")
def verify_mate(fen, n, depth=20):
    m, moves = fastest(fen, depth)
    assert m == n, (fen, m, moves)
    return moves
mark = _mark; used_now = _used_now
def pad(C, theme, mk, n=6, **kw):
    if len(C) < n: C += [mk(x) for x in pick(theme, n - len(C), **kw)]
    assert len(C) == n, (theme, len(C))
    return C
