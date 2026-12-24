// ChessDepth Chess Lab - Stockfish 18 lite (WebAssembly) in a worker, loaded only when needed.
let worker = null, ready = null, queue = Promise.resolve();
const BOUND = /(lower|upper)bound/;   // unfinished lines: a rough score and only one move
// If Stockfish stops answering (a phone short of memory can kill it), start a new one instead of waiting for ever.
function guard(ms, search) {
  return new Promise((resolve, reject) => {
    const t = setTimeout(() => { try { worker.terminate(); } catch (e) { /* already gone */ } worker = null; ready = null; analysing = false; reject(new Error("Stockfish stopped answering")); }, ms + 15000);
    search((v) => { clearTimeout(t); resolve(v); });
  });
}
export function loadEngine() {
  if (ready) return ready;
  ready = new Promise((resolve, reject) => {
    try { worker = new Worker("/assets/vendor/stockfish/stockfish-18-lite-single.js"); } catch (e) { reject(e); return; }
    const t = setTimeout(() => reject(new Error("Stockfish took too long to start")), 20000);
    worker.onmessage = (e) => { const l = String(e.data); if (l === "uciok") worker.postMessage("isready"); else if (l === "readyok") { clearTimeout(t); resolve(worker); } };
    worker.onerror = (e) => { clearTimeout(t); reject(e); };
    worker.postMessage("uci");
  }).catch((e) => { ready = null; throw e; });
  return ready;
}
// Best move at full strength. Score is from the side to move: { cp } or { mate } (positive = good for the mover).
export function bestMove(fen, movetime = 500) {
  const job = queue.then(() => loadEngine()).then((w) => guard(movetime, (resolve) => {
    let score = null, pv = [];
    w.onmessage = (e) => {
      const l = String(e.data);
      const m = l.match(/ score (cp|mate) (-?\d+)/); if (m && / pv /.test(l) && !BOUND.test(l)) { score = m[1] === "cp" ? { cp: Number(m[2]) } : { mate: Number(m[2]) }; pv = l.split(" pv ")[1].trim().split(/\s+/); }
      if (l.startsWith("bestmove")) resolve({ move: l.split(" ")[1], score, pv });
    };
    w.postMessage("setoption name UCI_LimitStrength value false"); w.postMessage("setoption name Skill Level value 20");
    w.postMessage(`position fen ${fen}`); w.postMessage(`go movetime ${movetime}`);
  }));
  queue = job.catch(() => {});
  return job;
}
// Top lines at full strength (MultiPV). Returns [{ move, score, pv, depth }] best first; score is from the side to move.
let analysing = false, latest = 0;   // latest: only the newest position is worth searching
export function topLines(fen, movetime = 1000, lines = 3) {
  const my = ++latest;
  if (analysing && worker) worker.postMessage("stop");   // the position has changed: finish the old search now
  const job = queue.then(() => loadEngine()).then((w) => my !== latest ? [] : guard(movetime, (resolve) => {
    const got = {}; analysing = true;
    w.onmessage = (e) => {
      const l = String(e.data);
      if (l.startsWith("info") && / pv /.test(l) && !BOUND.test(l)) {
        const k = Number((l.match(/ multipv (\d+)/) || [0, 1])[1]), m = l.match(/ score (cp|mate) (-?\d+)/), d = Number((l.match(/ depth (\d+)/) || [0, 0])[1]);
        if (m) { const pv = l.split(" pv ")[1].trim().split(/\s+/); got[k] = { move: pv[0], pv, depth: d, score: m[1] === "cp" ? { cp: Number(m[2]) } : { mate: Number(m[2]) } }; }
      }
      if (l.startsWith("bestmove")) { analysing = false; w.postMessage("setoption name MultiPV value 1"); resolve(Object.keys(got).sort((a, b) => a - b).map((k) => got[k])); }
    };
    w.postMessage("setoption name UCI_LimitStrength value false"); w.postMessage("setoption name Skill Level value 20");
    w.postMessage(`setoption name MultiPV value ${lines}`);
    w.postMessage(`position fen ${fen}`); w.postMessage(`go movetime ${movetime}`);
  }));
  queue = job.catch(() => {});
  return job;
}
export function newGame() { if (worker) worker.postMessage("ucinewgame"); }

// Play at a chosen strength. opts: { skill (0-20), elo (1320-3190), depth, movetime }. Returns { move, score }.
export function engineMove(fen, opts = {}) {
  const job = queue.then(() => loadEngine()).then((w) => guard(opts.movetime || 5000, (resolve) => {
    let score = null;
    w.onmessage = (e) => {
      const l = String(e.data);
      const m = l.match(/ score (cp|mate) (-?\d+)/); if (m) score = m[1] === "cp" ? { cp: Number(m[2]) } : { mate: Number(m[2]) };
      if (l.startsWith("bestmove")) resolve({ move: l.split(" ")[1], score });
    };
    if (opts.elo) { w.postMessage("setoption name Skill Level value 20"); w.postMessage("setoption name UCI_LimitStrength value true"); w.postMessage(`setoption name UCI_Elo value ${opts.elo}`); }
    else { w.postMessage("setoption name UCI_LimitStrength value false"); w.postMessage(`setoption name Skill Level value ${opts.skill == null ? 20 : opts.skill}`); }
    w.postMessage(`position fen ${fen}`);
    w.postMessage(opts.depth ? `go depth ${opts.depth}` : `go movetime ${opts.movetime || 300}`);
  }));
  queue = job.catch(() => {});
  return job;
}
