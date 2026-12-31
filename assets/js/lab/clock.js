// ChessDepth Chess Lab - Time scramble (free): 10 short puzzles, 60 seconds on the clock, +5 s per solve, -10 s per mistake.
import { startLabPage, esc } from "./shell.js";
import { makeBoard, uciToSan, Chess, stickyHeight } from "./board.js";
import { puzzlesNear } from "./puzzles.js";
import { getLocal, setLocal, memberPoints, track, BANDS, bandFor, shuffle, wait, markFree } from "./free.js";

const GOAL = 10, START_MS = 60000, BONUS = 5000, PENALTY = 10000;
// A little easier than the level: in time trouble the skill is seeing simple things fast.
const RANGE = { beginner: [450, 800], club: [800, 1150], strong: [1150, 1550] };
let started = false, ST = null, PROG = null;
startLabPage({ publicPage: (st, prog) => { ST = st; PROG = prog; if (!started) { started = true; run().catch((e) => console.error(e)); } } });
const $ = (id) => document.getElementById(id);
function setStatus(t, sub, kind) { $("tc-status").textContent = t; $("tc-sub").innerHTML = sub || ""; $("tc-status-box").className = "tt-status " + (kind || ""); }
const fmt = (ms) => { const s = Math.max(0, ms) / 1000; return s < 10 ? s.toFixed(1) : Math.floor(s / 60) + ":" + String(Math.floor(s % 60)).padStart(2, "0"); };

async function run() {
  const stats = getLocal("clock", { band: "", best: {}, runs: 0, wins: 0 });
  let band = stats.band || (PROG && PROG.puzzle ? bandFor(PROG.puzzle.rating) : "beginner");
  let running = false, runNo = 0, left = START_MS, last = 0, tick = null, cur = null, step = 0, busy = false, solved = 0, mistakes = 0, queue = [], log = [], t0 = 0;
  const board = await makeBoard($("tc-board"), { onUserMove, canDrag: () => running && cur && !busy });
  board.load("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1");

  $("tc-levels").innerHTML = BANDS.map((b) => `<button type="button" class="op-mode${b.id === band ? " is-active" : ""}" data-b="${b.id}">${esc(b.name)}<small>${esc(b.note)}</small></button>`).join("");
  $("tc-levels").addEventListener("click", (e) => {
    const b = e.target.closest("button[data-b]"); if (!b || running) return;
    band = b.dataset.b; stats.band = band; setLocal("clock", stats);
    $("tc-levels").querySelectorAll("button").forEach((x) => x.classList.toggle("is-active", x === b)); renderTop();
  });
  function renderTop() {
    $("tc-time").textContent = fmt(left); $("tc-solved").textContent = `${solved}/${GOAL}`;
    $("tc-best").textContent = stats.best[band] != null ? fmt(stats.best[band]) : "–";
    $("tc-clock").classList.toggle("is-low", running && left < 15000); $("tc-clock").classList.toggle("is-on", running);
  }
  function bump(ms, cls) { left += ms; const c = $("tc-clock"); c.classList.remove("is-plus", "is-minus"); void c.offsetWidth; c.classList.add(cls); renderTop(); }

  async function start() {
    if (running) return;
    $("tc-start").disabled = true; setStatus("Get ready…", "Loading puzzles.", "");
    const [lo, hi] = RANGE[band];
    let all;
    try { all = (await puzzlesNear((lo + hi) / 2, 4)).filter((p) => p.rating >= lo && p.rating <= hi && p.moves.length <= 4); }
    catch (e) { $("tc-start").disabled = false; setStatus("Couldn't load the puzzles", "Check your internet connection, then press Start again.", "bad"); return; }
    $("tc-start").disabled = false;
    queue = shuffle(all).slice(0, 40);
    running = true; runNo++; left = START_MS; solved = 0; mistakes = 0; log = [];
    $("tc-start").classList.add("hidden"); $("tc-stop").classList.remove("hidden"); $("tc-recap").innerHTML = "";
    $("tc-levels").querySelectorAll("button").forEach((b) => (b.disabled = true));
    { const r = $("tc-clock").getBoundingClientRect(), top = stickyHeight(); if (r.top < top || r.top > innerHeight * 0.4) scrollTo({ top: Math.max(0, scrollY + r.top - top - 8), behavior: "auto" }); }
    track("lab_clock_start", { band });
    last = performance.now(); clearInterval(tick);
    tick = setInterval(() => { const now = performance.now(); left -= now - last; last = now; renderTop(); if (left <= 0) end(false, "Your flag fell"); }, 100);
    nextPuzzle();
  }
  async function nextPuzzle() {
    if (!running) return;
    const my = runNo; cur = queue.shift(); if (!cur) { end(false, "Out of puzzles"); return; }
    step = 0; busy = true; board.load(cur.fen);
    const solver = board.game.turn() === "w" ? "b" : "w"; board.orient(solver);
    setStatus(`Puzzle ${solved + 1} of ${GOAL}`, `${solver === "w" ? "White" : "Black"} to move. Quick!`, "");
    await wait(250); if (!running || my !== runNo) return;
    board.play(cur.moves[0]); step = 1; busy = false; t0 = performance.now();
  }
  function onUserMove(mv) {
    if (!running || !cur || busy) return false;
    const g = board.game, exp = cur.moves[step];
    let ok = mv.uci === exp;
    if (!ok && step === cur.moves.length - 1) { const t = new Chess(g.fen()); const m = t.move({ from: mv.from, to: mv.to, promotion: mv.promotion }); ok = !!(m && t.isCheckmate()); }
    const my = runNo;
    if (ok) {
      g.move({ from: mv.from, to: mv.to, promotion: mv.promotion }); step++;
      if (step >= cur.moves.length) {
        solved++; log.push({ p: cur, ok: true, ms: performance.now() - t0 }); bump(BONUS, "is-plus");
        setStatus("Solved! +5 seconds", "", "ok"); busy = true;
        if (solved >= GOAL) { setTimeout(() => { if (my === runNo) end(true, "You made it"); }, 150); return true; }
        setTimeout(() => { if (my === runNo) nextPuzzle(); }, 220); return true;
      }
      busy = true; setTimeout(() => { if (!running || my !== runNo) return; board.play(cur.moves[step]); step++; busy = false; }, 200);
      return true;
    }
    mistakes++; log.push({ p: cur, ok: false, fen: g.fen(), answer: uciToSan(g.fen(), exp) }); bump(-PENALTY, "is-minus");
    setStatus("Not that one. −10 seconds", `The move was ${esc(uciToSan(g.fen(), exp))}.`, "bad");
    busy = true; setTimeout(() => { if (my === runNo && running) nextPuzzle(); }, 900);
    if (left <= 0) end(false, "Your flag fell");
    return false;
  }
  function end(won, reason) {
    if (!running) return; running = false; busy = true; clearInterval(tick); cur = null;
    left = Math.max(0, left);
    $("tc-stop").classList.add("hidden"); $("tc-start").classList.remove("hidden"); $("tc-start").innerHTML = `<i class="fas fa-redo"></i>Play again`;
    $("tc-levels").querySelectorAll("button").forEach((b) => (b.disabled = false));
    stats.runs++; let newBest = false;
    if (won) { stats.wins++; if (stats.best[band] == null || left > stats.best[band]) { stats.best[band] = Math.round(left); newBest = true; } }
    setLocal("clock", stats); markFree("clock");
    const pts = solved * 2 + (won ? 10 : 0) + (won && mistakes === 0 ? 5 : 0);
    const r = memberPoints(ST, PROG, pts, `Time scramble: ${solved} of ${GOAL}${won ? ", beat the clock" : ""}`);
    renderTop();
    setStatus(won ? `${reason}! ${fmt(left)} left on the clock` : `${reason}. ${solved} of ${GOAL} solved`, won ? (newBest ? "New personal best for this level!" : mistakes ? `${mistakes} mistake${mistakes > 1 ? "s" : ""}. Try for a clean run.` : "A clean run. Try the next level up.") : "Every second counts: try the simple checks and captures first.", won ? "ok" : "bad");
    const fast = log.filter((x) => x.ok), avg = fast.length ? fast.reduce((s, x) => s + x.ms, 0) / fast.length / 1000 : 0, miss = log.filter((x) => !x.ok);
    $("tc-recap").innerHTML = `${fast.length ? `<p><b>Average time per solve:</b> ${avg.toFixed(1)} seconds</p>` : ""}${r && r.added ? `<p><b>Lab points:</b> +${r.added}</p>` : ""}
      ${miss.length ? `<p><b>Missed:</b></p><ul class="pr-missed">${miss.map((x) => `<li>Answer <b>${esc(x.answer)}</b> · <a href="/lab/board/?fen=${encodeURIComponent(x.fen)}" target="_blank" rel="noopener">look at it on the board</a></li>`).join("")}</ul>` : ""}`;
    track("lab_clock_end", { band, solved, won, mistakes });
    busy = false;
  }
  $("tc-start").addEventListener("click", start);
  $("tc-stop").addEventListener("click", () => end(false, "Stopped"));
  renderTop();
}
