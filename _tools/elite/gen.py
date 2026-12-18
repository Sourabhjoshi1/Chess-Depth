"""Generic Advanced session builder: theory book + practice file from a compact spec."""
import sys, random, json, os, fcntl
from alib import *
import chess, chess.engine
from cdb2 import puzzles, pz_prepare, _used_now, _mark, SEENF

BANDS = {"Intermediate 1": (950, 1300), "Intermediate 2": (1100, 1450), "Intermediate 3": (1250, 1600), "Advanced 1": (1450, 1850), "Advanced 2": (1650, 2050), "Advanced 3": (1850, 2250), "Elite": (2050, 2500)}
PREF = {"Intermediate 1": "I1", "Intermediate 2": "I2", "Intermediate 3": "I3", "Advanced 1": "A1", "Advanced 2": "A2", "Advanced 3": "A3", "Elite": "E"}

# ---------- material / type filters ----------
def kinds(fen):
    b = chess.Board(fen); return {p.piece_type for p in b.piece_map().values()} - {chess.KING, chess.PAWN}
def is_rook_end(st, so, p=None): return kinds(st) == {chess.ROOK}
def is_minor_end(st, so, p=None): return kinds(st) <= {chess.BISHOP, chess.KNIGHT} and kinds(st)
def is_queen_end(st, so, p=None): return chess.QUEEN in kinds(st) and len(chess.Board(st).piece_map()) <= 9
def is_pawn_end(st, so, p=None): return not kinds(st)
def few(n): return lambda st, so, p=None: len(chess.Board(st).piece_map()) <= n
def not_mate(st, so, p=None): return not so[-1].endswith("#")
def ends_mate(st, so, p=None): return so[-1].endswith("#")
def first_quiet(st, so, p=None):
    b = chess.Board(st); m = b.parse_san(so[0]); return not b.is_capture(m) and not b.gives_check(m)
def first_capture(st, so, p=None): b = chess.Board(st); return b.is_capture(b.parse_san(so[0]))
def first_check(st, so, p=None): return "+" in so[0] or "#" in so[0]
def first_piece(*pt): return lambda st, so, p=None: chess.Board(st).piece_type_at(chess.Board(st).parse_san(so[0]).from_square) in pt
def first_pawn(st, so, p=None): return first_piece(chess.PAWN)(st, so)
def first_king(st, so, p=None): return first_piece(chess.KING)(st, so)
def all_of(*fs): return lambda st, so, p=None: all(f(st, so, p) for f in fs)
def minlen(n): return lambda st, so, p=None: len(so) >= n
def has_piece(pt, color=None):
    def f(st, so, p=None):
        b = chess.Board(st); c = b.turn if color is None else color
        return bool(b.pieces(pt, c))
    return f
def opp_castled_short(st, so, p=None):
    b = chess.Board(st); k = b.king(not b.turn); return chess.square_file(k) >= 6
def fianchetto_opp(st, so, p=None):
    b = chess.Board(st); c = not b.turn; k = b.king(c)
    g = chess.G7 if c == chess.BLACK else chess.G2
    pawn_g = chess.G6 if c == chess.BLACK else chess.G3
    return chess.square_file(k) >= 6 and b.piece_type_at(pawn_g) == chess.PAWN and b.color_at(pawn_g) == c
def bishop_pair(st, so, p=None):
    b = chess.Board(st); return len(b.pieces(chess.BISHOP, b.turn)) == 2
def material_imb(st, so, p=None):
    b = chess.Board(st); w = {t: len(b.pieces(t, True)) for t in (1, 2, 3, 4, 5)}; k = {t: len(b.pieces(t, False)) for t in (1, 2, 3, 4, 5)}
    return w[5] != k[5] or w[4] != k[4] or (w[2] + w[3]) != (k[2] + k[3])
def greek_gift(st, so, p=None):
    b = chess.Board(st); m = b.parse_san(so[0])
    return b.piece_type_at(m.from_square) == chess.BISHOP and chess.square_name(m.to_square) in ("h7", "h2") and b.is_capture(m)
def under_attack(st, so, p=None):
    b = chess.Board(st); return b.is_check() or threat(st, 14) is not None

# ---------- picking (shuffled within band, shared used list) ----------
_CF = "/home/claude/adv/pickcache.json"
def _cache():
    import time
    for _ in range(20):
        try: return json.load(open(_CF)) if os.path.exists(_CF) else {}
        except ValueError: time.sleep(0.2)
    return json.load(open(_CF))
def _save(key, val):
    with open(_CF + ".lock", "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        c = _cache(); c[key] = val; json.dump(c, open(_CF + ".tmp", "w")); os.replace(_CF + ".tmp", _CF); fcntl.flock(lk, fcntl.LOCK_UN)
_ENG = None
def eng():
    global _ENG
    if _ENG is None: _ENG = chess.engine.SimpleEngine.popen_uci("/usr/games/stockfish"); _ENG.configure({"Threads": 1, "Hash": 64})
    return _ENG
def an(fen, depth=15, k=2):
    global _ENG
    b = chess.Board(fen)
    for _ in range(3):
        try:
            r = eng().analyse(b, chess.engine.Limit(depth=depth), multipv=k); break
        except Exception:
            try: _ENG.quit()
            except Exception: pass
            _ENG = None
    else: raise RuntimeError("engine failed")
    return [(b.san(i["pv"][0]), i["score"].pov(b.turn), i["pv"]) for i in r]
def pick2(key, theme, n, lo, hi, maxlen=7, need=None, gap=150):
    c = _cache()
    if key in c: return c[key]
    res = []; G = _used_now(); rng = random.Random(key)
    tiers = [(theme, need, w) for w in (0, 150, 300, 450, 600, 800)]
    for th_, need_, widen in tiers:
        pool = [p for p in puzzles() if (th_ is None or th_ in p[4].split()) and lo - widen <= p[3] <= hi + widen]
        rng.shuffle(pool)
        for p in pool:
            if p[0] in G: continue
            start, sol = pz_prepare(p)
            if len(sol) > maxlen or start.split()[0] in G or start.split()[0] in SEENF: continue
            if need_ and not need_(start, sol, p): continue
            if any(start == x["fen"] for x in res): continue
            r = an(start, 15, 2)
            if r[0][0] != sol[0]: continue
            s1 = r[0][1]; s2 = r[1][1] if len(r) > 1 else None
            if s1.is_mate() and s1.mate() > 0: ok = not (s2 and s2.is_mate() and s2.mate() > 0)
            else:
                v1 = s1.score(); v2 = s2.score(mate_score=10000) if s2 else -10000
                ok = v1 is not None and v1 >= 150 and v1 - v2 >= gap
            if not ok: continue
            G = _used_now()
            if p[0] in G: continue
            _mark(p[0], start.split()[0]); SEENF.add(start.split()[0])
            res.append(dict(id=p[0], fen=start, sol=sol, rating=p[3], themes=p[4]))
            if len(res) >= n: break
        if len(res) >= n: break
    assert len(res) >= n, (key, theme, len(res))
    _save(key, res); return res

# ---------- text helpers ----------
def evs(s):
    if s.is_mate(): return ("mate in %d" % s.mate()) if s.mate() > 0 else ("mated in %d" % -s.mate())
    return "%+.1f" % (s.score() / 100)
def after(fen, sol):
    b = chess.Board(fen)
    for m in sol: b.push_san(m)
    return b
def outcome_text(x):
    fen, sol = x["fen"], x["sol"]; me = chess.Board(fen).turn; who = "White" if me else "Black"
    b = after(fen, sol)
    if b.is_checkmate(): return "It is checkmate."
    w0, k0 = material(fen); w1, k1 = material(b.fen())
    g = ((w1 - k1) - (w0 - k0)) * (1 if me else -1)
    if g >= 1: return f"{who} wins about {g} point{'s' if g != 1 else ''} of material."
    r = an(b.fen(), 16, 1)[0][1]; v = r if b.turn == me else -r if not r.is_mate() else None
    if v is None: return f"{who} has a decisive position."
    if v.is_mate(): return f"{who} has a decisive attack."
    sc = v.score()
    if sc > 900: return f"{who} is winning."
    return f"{who} is {'winning' if sc > 300 else 'clearly better'} (evaluation about {(sc if me else -sc)/100:+.1f})." if sc > 100 else f"{who} keeps the advantage."
def pz_text(x, intro):
    s = S(x["fen"])
    return rf"{s} to move. {intro}\par Solution: \textbf{{{line_text(x['fen'], x['sol'])}}}.\par {outcome_text(x)}"
def q_item(x, q, lines=2):
    return dict(fen=x["fen"], q=q.format(s=S(x["fen"])), a=rf"\textbf{{{X(x['sol'][0])}}}. {line_text(x['fen'], x['sol'])}.", lines=lines)
def k_item(kind, x, q):
    if kind == "thr": return thr_item(x, q)
    if kind == "cmp2": return cmp_item(x, 2)
    if kind == "cmp3": return cmp_item(x, 3)
    if kind == "count":
        d = q_item(x, q); t = outcome_text(x)
        if "point" in t or "checkmate" in t: d["a"] += " " + t
        return d
    if kind == "res":
        d = q_item(x, q); d["a"] += " " + outcome_text(x); return d
    return q_item(x, q)

DEFQ = {"item": "{s} to move. Find the best move.", "thr": "{s} to move. First find your opponent's threat, then the best move.",
        "count": "{s} to move. Find the combination and count the material at the end.", "res": "{s} to move. Find the best line and judge the final position."}
def build(course, spec):
    lo, hi = BANDS[course]; n = spec["n"]; T = spec["title"]; pre = PREF[course]
    fname = f"{pre}_S{n:02d}_" + "".join(ch if ch.isalnum() else "_" for ch in T.replace("'", "")).strip("_")
    while "__" in fname: fname = fname.replace("__", "_")
    short = spec.get("short", T)
    t = ABook(course, n, T, "theory", short=short)
    t.learn(spec["learn"]); t.keywords(spec["kw"])
    if spec.get("intro"): t.box(spec["intro"][0], spec["intro"][1])
    t.newpage()
    ex = 0
    for i, sec in enumerate(spec["secs"]):
        t.section(f"{i+1}. {sec[0]}")
        for blk in sec[1:]:
            kind = blk[0]
            if kind == "p": t.para(blk[1])
            elif kind == "items": t.items(blk[1], enum=blk[2] if len(blk) > 2 else False)
            elif kind == "box": t.box(blk[1], blk[2])
            elif kind == "fen":
                kw = blk[3] if len(blk) > 3 else {}
                t.diag(blk[1], blk[2], kings=kw.pop("kings", True), **kw)
            elif kind == "moves":
                kw = blk[3] if len(blk) > 3 else {}
                t.diag(pos(blk[1]), blk[2], **kw)
            elif kind == "pz":
                _, theme, intro = blk[:3]; opt = blk[3] if len(blk) > 3 else {}
                ex += 1
                x = pick2(f"{pre}s{n:02d}-th{ex}", theme, 1, opt.get("lo", lo - 100), opt.get("hi", lo + 250), opt.get("maxlen", 7), opt.get("need"))[0]
                b = chess.Board(x["fen"]); first = b.parse_san(x["sol"][0])
                t.diag(x["fen"], pz_text(x, intro), arrows=[(chess.square_name(first.from_square), chess.square_name(first.to_square))] if opt.get("arrow", False) else ())
            elif kind == "np": t.newpage()
            elif kind == "table": t.table(blk[1], blk[2], blk[3])
    extra = [b for sec in spec["secs"] for b in sec[1:] if b[0] == "pz"]
    if extra and not spec.get("noextra"):
        b0 = extra[-1]; opt = b0[3] if len(b0) > 3 else {}
        t.section(f"{len(spec['secs'])+1}. One More Example")
        x = pick2(f"{pre}s{n:02d}-thx", b0[1], 1, lo, lo + 350, opt.get("maxlen", 7), opt.get("need"))[0]
        t.diag(x["fen"], pz_text(x, "Use the ideas from this session. Write your solution before you read on."))
    t.newpage()
    t.summary(spec["summary"], [q for q, a in spec["qs"]], [a for q, a in spec["qs"]])
    t.build(fname + "_Theory")
    p = (EBook if course == "Elite" and not spec.get("six") else ABook)(course, n, T, "practice", short=short)
    p.practice_cover([d[0] for d in spec["days"]])
    for di, (title, intro, groups) in enumerate(spec["days"]):
        C = []
        for gi, g in enumerate(groups):
            theme, cnt, kind = g[0], g[1], g[2]
            q = g[3] if len(g) > 3 and g[3] else DEFQ.get(kind, DEFQ["item"])
            opt = g[4] if len(g) > 4 else {}
            dlo = lo + opt.get("up", 0) + di * 40; dhi = hi + opt.get("up", 0)
            xs = pick2(f"{pre}s{n:02d}-d{di+1}g{gi}", theme, cnt, opt.get("lo", dlo), opt.get("hi", dhi), opt.get("maxlen", 9), opt.get("need"))
            C += [k_item(kind, x, q) for x in xs]
        p.day(di + 1, title, intro, C)
    p.answer_key("Next session: " + spec["next"] if spec.get("next") else "Well done! You have finished this course.")
    p.build(fname + "_Practice")
    return fname

def run(course, specs, only=None):
    out = []
    for s in specs:
        if only and s["n"] not in only: continue
        try:
            out.append(build(course, s)); print("OK", course, s["n"], flush=True)
        except Exception as e:
            print("FAIL", course, s["n"], repr(e)[:600], flush=True)
    return out
import atexit
@atexit.register
def _q():
    global _ENG
    try:
        if _ENG: _ENG.quit()
    except Exception: pass
def done(code=0):
    global _ENG
    try:
        if _ENG: _ENG.quit()
    except Exception: pass
    sys.stdout.flush(); os._exit(code)
