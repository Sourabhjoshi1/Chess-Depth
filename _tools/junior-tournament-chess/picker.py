"""Pick and engine-check every puzzle for the bundle. Writes pools/wNN.json (and tests).
usage: python3 picker.py 1 3 5 ...   (weeks)   or   python3 picker.py tests
"""
import sys, json, os, chess
sys.path.insert(0, "/home/claude/b2/gen"); sys.path.insert(0, "/home/claude/jtc")
from cdb2 import pick, mover, VAL
os.makedirs("/home/claude/jtc/pools", exist_ok=True)

def nmen(st, so, p=None): return len(chess.Board(st).piece_map())
def few(n): return lambda st, so, p=None: nmen(st, so) <= n
def no_queens(st, so, p=None): return not chess.Board(st).pieces(chess.QUEEN, True) and not chess.Board(st).pieces(chess.QUEEN, False)
def kp_only(st, so, p=None):
    b = chess.Board(st); return all(pc.piece_type in (chess.KING, chess.PAWN) for pc in b.piece_map().values())
def rooks_only(st, so, p=None):
    b = chess.Board(st); return all(pc.piece_type in (chess.KING, chess.PAWN, chess.ROOK) for pc in b.piece_map().values())
def no_mate(st, so, p=None): return not any(m.endswith("#") for m in so)
def is_mate(st, so, p=None): return so[-1].endswith("#")

# week: list of (theme, count, kwargs, label) -- label is the day/topic name used in the workbook
W = {
 1: [("hangingPiece", 14, dict(rmin=650, rmax=1150, maxlen=3), "Free pieces"),
     ("mateIn1", 10, dict(rmin=650, rmax=1150, maxlen=1), "Checks first"),
     ("trappedPiece", 6, dict(rmin=700, rmax=1300, maxlen=3), "Captures and traps"),
     ("middlegame", 11, dict(rmin=700, rmax=1150, maxlen=3, need=no_mate), "Mixed safety")],
 2: [("fork", 41, dict(rmin=750, rmax=1350, maxlen=3), "Forks")],
 3: [("pin", 24, dict(rmin=750, rmax=1350, maxlen=3), "Pins"),
     ("skewer", 17, dict(rmin=750, rmax=1450, maxlen=3), "Skewers")],
 4: [("discoveredAttack", 27, dict(rmin=800, rmax=1400, maxlen=3), "Discovered attacks"),
     ("doubleCheck", 14, dict(rmin=800, rmax=1600, maxlen=5), "Double check")],
 5: [("capturingDefender", 14, dict(rmin=800, rmax=1500, maxlen=3), "Remove the defender"),
     ("deflection", 15, dict(rmin=850, rmax=1450, maxlen=3), "Deflection"),
     ("attraction", 12, dict(rmin=850, rmax=1500, maxlen=5), "Attraction")],
 6: [("backRankMate", 14, dict(rmin=800, rmax=1400, maxlen=3), "Back-rank mates"),
     ("smotheredMate", 8, dict(rmin=800, rmax=1700, maxlen=5), "Smothered mates"),
     ("mateIn2", 19, dict(rmin=850, rmax=1450, maxlen=3), "Mate in two")],
 7: [("opening", 41, dict(rmin=800, rmax=1450, maxlen=3), "Opening traps")],
 8: [("kingsideAttack", 22, dict(rmin=900, rmax=1500, maxlen=5), "Attack the king"),
     ("sacrifice", 19, dict(rmin=950, rmax=1550, maxlen=5), "Sacrifices")],
 9: [("advancedPawn", 22, dict(rmin=900, rmax=1500, maxlen=5), "Passed pawns"),
     ("promotion", 19, dict(rmin=900, rmax=1550, maxlen=5), "Promotion")],
 10: [("endgame", 41, dict(rmin=900, rmax=1550, maxlen=5, need=few(9)), "Endgame technique")],
 11: [("rookEndgame", 30, dict(rmin=900, rmax=1600, maxlen=5), "Rook endgames"),
      ("endgame", 11, dict(rmin=950, rmax=1550, maxlen=5, need=is_mate), "Endgame mates")],
 12: [("intermezzo", 14, dict(rmin=950, rmax=1600, maxlen=5), "In-between moves"),
      ("defensiveMove", 13, dict(rmin=950, rmax=1600, maxlen=3), "Defence"),
      ("middlegame", 14, dict(rmin=1100, rmax=1600, maxlen=5), "Tournament mix")],
}
# tests: after weeks 3, 6, 9, 12 -> 20 items each, mixed from those weeks' themes (different puzzles)
T = {
 1: [("hangingPiece", 4, dict(rmin=800, rmax=1250, maxlen=3)), ("fork", 6, dict(rmin=850, rmax=1350, maxlen=3)),
     ("pin", 4, dict(rmin=850, rmax=1350, maxlen=3)), ("skewer", 3, dict(rmin=850, rmax=1450, maxlen=3)), ("mateIn1", 3, dict(rmin=800, rmax=1250, maxlen=1))],
 2: [("discoveredAttack", 5, dict(rmin=900, rmax=1450, maxlen=3)), ("capturingDefender", 3, dict(rmin=900, rmax=1500, maxlen=3)),
     ("deflection", 4, dict(rmin=900, rmax=1500, maxlen=3)), ("backRankMate", 4, dict(rmin=900, rmax=1450, maxlen=3)), ("mateIn2", 4, dict(rmin=950, rmax=1500, maxlen=3))],
 3: [("opening", 5, dict(rmin=950, rmax=1500, maxlen=3)), ("kingsideAttack", 5, dict(rmin=1000, rmax=1550, maxlen=5)),
     ("sacrifice", 4, dict(rmin=1000, rmax=1550, maxlen=5)), ("advancedPawn", 3, dict(rmin=1000, rmax=1550, maxlen=5)), ("promotion", 3, dict(rmin=1000, rmax=1550, maxlen=5))],
 4: [("endgame", 5, dict(rmin=1000, rmax=1600, maxlen=5, need=few(9))), ("rookEndgame", 4, dict(rmin=1000, rmax=1600, maxlen=5)),
     ("intermezzo", 3, dict(rmin=1000, rmax=1650, maxlen=5)), ("defensiveMove", 3, dict(rmin=1000, rmax=1650, maxlen=3)),
     ("fork", 2, dict(rmin=1200, rmax=1650, maxlen=3)), ("mateIn2", 3, dict(rmin=1100, rmax=1650, maxlen=3))],
}
def run(spec, path):
    if os.path.exists(path): print("skip", path); return
    out = []
    for theme, n, kw, *lab in spec:
        got = pick(theme, n, **kw)
        print(path, theme, len(got), flush=True)
        for x in got: x["topic"] = lab[0] if lab else theme; out.append(x)
    json.dump(out, open(path, "w"), indent=0)

if sys.argv[1] == "tests":
    for t, spec in T.items(): run(spec, f"/home/claude/jtc/pools/test{t}.json")
else:
    for w in map(int, sys.argv[1:]): run(W[w], f"/home/claude/jtc/pools/w{w:02d}.json")
