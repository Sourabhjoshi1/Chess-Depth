import sys, json, glob, chess
sys.path.insert(0, "/home/claude/b2/gen")
from cdb2 import analyse
files = sorted(glob.glob("/home/claude/jtc/pools/*.json"))
part = int(sys.argv[1]); n = int(sys.argv[2])
bad = []; cnt = 0
for f in files[part::n]:
    for x in json.load(open(f)):
        cnt += 1
        r = analyse(x["fen"], 20, 2)
        best, s1 = r[0][0], r[0][1]
        ok = best == x["sol"][0]
        if not ok and s1.is_mate() and s1.mate() > 0:
            # another move mates equally fast? accept if solution also mates in same number
            b = chess.Board(x["fen"]); b.push_san(x["sol"][0])
            ok = b.is_checkmate()
        if ok and len(r) > 1 and not (s1.is_mate() and s1.mate() > 0):
            s2 = r[1][1]; v1 = s1.score(); v2 = s2.score(mate_score=10000)
            if v1 - v2 < 100: ok = False
        if not ok: bad.append((f.split("/")[-1], x["id"], x["fen"], x["sol"], [(m, str(s)) for m, s, _ in r]))
print(cnt, "checked", len(bad), "flagged")
json.dump(bad, open(f"/home/claude/jtc/verify{part}.json", "w"), indent=1)
