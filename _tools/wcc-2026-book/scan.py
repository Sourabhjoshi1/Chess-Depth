"""Scan every position of the 13 games: top-2 engine moves (depth 18) and the eval after the played move. Cached in scan.json."""
import chess, chess.pgn, chess.engine, glob, re, json, os, sys
REPO = "/home/claude/site/repo"
F = "/home/claude/wcc/scan.json"
D = json.load(open(F)) if os.path.exists(F) else {}
eng = chess.engine.SimpleEngine.popen_uci("/usr/games/stockfish"); eng.configure({"Threads": int(sys.argv[1]) if len(sys.argv) > 1 else 1, "Hash": 256})
files = sorted(glob.glob(REPO + "/downloads/wcc-2026-game-*.pgn"), key=lambda x: int(re.search(r"game-(\d+)", x).group(1)))
for f in files:
    n = re.search(r"game-(\d+)", f).group(1)
    g = chess.pgn.read_game(open(f)); node = g; ply = 0
    while node.variations:
        b = node.board(); key = f"{n}:{ply}"
        if key not in D and not b.is_game_over():
            r = eng.analyse(b, chess.engine.Limit(depth=16), multipv=2)
            D[key] = dict(fen=b.fen(), played=node.variations[0].san(),
                          top=[(b.san(i["pv"][0]), i["score"].white().score(mate_score=10000), " ".join(chess.Board(b.fen()).variation_san(i["pv"][:8]).split())) for i in r])
            if ply % 20 == 0: json.dump(D, open(F, "w"))
        node = node.variations[0]; ply += 1
    json.dump(D, open(F, "w")); print("game", n, flush=True)
eng.quit()
