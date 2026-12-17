// ChessDepth Chess Lab - Tactics trainer.
import { startLabPage, toast, esc } from "./shell.js";
import { award, saveProgress, track } from "./lab-core.js";
import { makeBoard, uciToSan, PIECE_NAMES } from "./board.js";
import { puzzlesNear } from "./puzzles.js";

const BANDS = [["beginner", 0, 800], ["intermediate", 800, 1400], ["advanced", 1400, 2000], ["expert", 2000, 9999]];
const THEME_LABELS = { fork: "Fork", pin: "Pin", skewer: "Skewer", discoveredAttack: "Discovered attack", doubleCheck: "Double check", deflection: "Deflection", attraction: "Decoy", hangingPiece: "Hanging piece", trappedPiece: "Trapped piece", backRankMate: "Back-rank mate", smotheredMate: "Smothered mate", mateIn1: "Mate in 1", mateIn2: "Mate in 2", mateIn3: "Mate in 3", sacrifice: "Sacrifice", intermezzo: "Zwischenzug", xRayAttack: "X-ray", clearance: "Clearance", interference: "Interference", quietMove: "Quiet move", defensiveMove: "Defensive move", promotion: "Promotion", advancedPawn: "Advanced pawn", endgame: "Endgame", rookEndgame: "Rook endgame", pawnEndgame: "Pawn endgame", opening: "Opening", middlegame: "Middlegame", kingsideAttack: "Kingside attack", capturingDefender: "Capture the defender", exposedKing: "Exposed king" };
const FILTER_THEMES = ["fork", "pin", "skewer", "discoveredAttack", "deflection", "attraction", "hangingPiece", "sacrifice", "mateIn1", "mateIn2", "mateIn3", "backRankMate", "promotion", "rookEndgame", "pawnEndgame", "defensiveMove", "quietMove", "intermezzo"];
export const themeLabel = (t) => THEME_LABELS[t] || t;

const cache = {};
async function loadOriginals() {
  if (!cache.originals) cache.originals = fetch("/assets/lab/originals.json").then((r) => r.json()).then((d) => d.puzzles.map(([id, fen, moves, rating, themes, title]) => ({ id, fen, moves: moves.split(" "), rating, themes: themes.split(" "), title, opponentFirst: false })));
  return cache.originals;
}

startLabPage({ toolName: "the Tactics trainer", ready: run });

async function run(st, prog) {
  const P = prog.puzzle;
  const el = document.getElementById("tt-board");
  const ui = {
    status: document.getElementById("tt-status"), sub: document.getElementById("tt-sub"),
    rating: document.getElementById("tt-rating"), solved: document.getElementById("tt-solved"), run: document.getElementById("tt-run"),
    info: document.getElementById("tt-info"), hint: document.getElementById("tt-hint"), show: document.getElementById("tt-show"), next: document.getElementById("tt-next"),
    set: document.getElementById("tt-set"), theme: document.getElementById("tt-theme"), level: document.getElementById("tt-level"),
  };
  ui.theme.innerHTML = `<option value="">All themes</option>` + FILTER_THEMES.map((t) => `<option value="${t}">${themeLabel(t)}</option>`).join("");
  P.missed = Array.isArray(P.missed) ? P.missed : [];
  const params = new URLSearchParams(location.search);
  if (params.get("set") === "missed" && P.missed.length) ui.set.value = "missed";
  if (params.get("set") === "originals") ui.set.value = "originals";
  if (params.get("theme") && FILTER_THEMES.includes(params.get("theme"))) ui.theme.value = params.get("theme");
  function renderSetOptions() {
    let o = ui.set.querySelector('option[value="missed"]');
    if (!o) { o = document.createElement("option"); o.value = "missed"; ui.set.appendChild(o); }
    o.textContent = `Retry my missed puzzles (${P.missed.length})`; o.disabled = !P.missed.length;
    if (!P.missed.length && ui.set.value === "missed") ui.set.value = "lichess";
    document.getElementById("tt-filters-lichess").classList.toggle("hidden", ui.set.value === "missed");
  }
  renderSetOptions();

  let cur = null, step = 0, mistakes = 0, hinted = 0, done = false, busy = false, startFen = "";
  const board = await makeBoard(el, { onUserMove, canDrag: () => cur && !done && !busy, continueHere: () => cur && done && !busy });

  function updateStats() {
    ui.rating.textContent = Math.round(P.rating); ui.solved.textContent = P.solved; ui.run.textContent = P.cleanRun || 0;
  }
  function setStatus(text, sub, kind) {
    ui.status.textContent = text; ui.sub.textContent = sub || "";
    ui.status.parentElement.className = "tt-status " + (kind || "");
  }

  async function pickPuzzle() {
    if (ui.set.value === "missed" && P.missed.length) {
      const m = P.missed[Math.floor(Math.random() * Math.min(P.missed.length, 10))];
      return { ...m, moves: m.moves.slice(), themes: m.themes.slice(), retry: true };
    }
    if (ui.set.value === "originals") {
      // Originals respect the theme and difficulty filters too; if a filter leaves nothing, it is relaxed.
      const all = await loadOriginals(), theme = ui.theme.value, band = BANDS.find((x) => x[0] === ui.level.value);
      let pool = all.filter((p) => (!theme || p.themes.includes(theme)) && (!band || (p.rating >= band[1] && p.rating < band[2])));
      if (!pool.length) pool = all.filter((p) => !theme || p.themes.includes(theme));
      if (!pool.length) pool = all;
      if (!band) pool = pool.slice().sort((x, y) => Math.abs(x.rating - P.rating) - Math.abs(y.rating - P.rating)).slice(0, Math.max(25, Math.ceil(pool.length / 3)));
      const unseen = pool.filter((p) => !P.seen.includes(p.id));
      const from = unseen.length ? unseen : pool;
      return from[Math.floor(Math.random() * from.length)];
    }
    let target = P.rating;
    if (ui.level.value) { const b = BANDS.find((x) => x[0] === ui.level.value), lo = Math.max(b[1], 450), hi = Math.min(b[2], 2750); target = lo + Math.random() * (hi - lo); }
    const theme = ui.theme.value, seen = new Set(P.seen);
    const fits = (p) => !theme || p.themes.includes(theme);
    // Look in the nearest rating shards first; widen if a theme filter leaves too few fresh puzzles.
    let pool = [], cand = [];
    for (const n of [2, 4, 7]) {
      pool = await puzzlesNear(target, n);
      cand = pool.filter((p) => !seen.has(p.id) && fits(p));
      if (cand.length >= 25) break;
    }
    if (!cand.length) cand = pool.filter(fits);
    const sample = []; for (let k = 0; k < 40 && cand.length; k++) sample.push(cand[Math.floor(Math.random() * cand.length)]);
    sample.sort((a, b) => Math.abs(a.rating - target) - Math.abs(b.rating - target));
    return sample[0];
  }

  async function next() {
    busy = true; done = false; mistakes = 0; hinted = 0; step = 0;
    ui.info.innerHTML = ""; ui.next.classList.add("hidden"); ui.hint.disabled = false; ui.show.disabled = false;
    ui.hint.innerHTML = `<i class="far fa-lightbulb"></i>Hint`;
    cur = await pickPuzzle();
    if (!cur) { setStatus("No puzzles match these filters", "Try another theme."); busy = false; return; }
    board.load(cur.fen);
    const solverColor = cur.opponentFirst ? (board.game.turn() === "w" ? "b" : "w") : board.game.turn();
    board.orient(solverColor);
    const side = solverColor === "w" ? "White" : "Black";
    setStatus(`${side} to move`, (cur.retry ? "Retry: " : "") + (cur.title || "Find the best move."), "");
    if (cur.opponentFirst) {
      await wait(500); board.play(cur.moves[0]); step = 1;
    }
    startFen = board.game.fen();
    busy = false;
  }

  function onUserMove(mv) {
    if (!cur || done || busy) return false;
    const expected = cur.moves[step];
    const g = board.game;
    const isExpected = mv.uci === expected || (expected.length === 5 && mv.uci === expected.slice(0, 4) + "q" && expected[4] === "q");
    let alsoMate = false;
    if (!isExpected && step === cur.moves.length - 1) {
      const t = g.move({ from: mv.from, to: mv.to, promotion: mv.promotion }); alsoMate = t && g.isCheckmate(); g.undo();
    }
    if (isExpected || alsoMate) {
      g.move({ from: mv.from, to: mv.to, promotion: mv.promotion }); step++;
      if (step >= cur.moves.length) { finish(true); return true; }
      setStatus("Correct! Keep going", "Your opponent replies…", "ok");
      busy = true;
      setTimeout(() => { board.play(cur.moves[step]); step++; busy = false; setStatus("Your move", "Find the follow-up.", "ok"); }, 450);
      return true;
    }
    mistakes++;
    setStatus("Not the best move", mistakes === 1 ? "Try again, or use a hint." : "Keep looking, or show the solution.", "bad");
    return false;
  }

  function finish(solved) {
    done = true; ui.hint.disabled = true; ui.show.disabled = true; ui.next.classList.remove("hidden");
    board.draw.clear();
    const clean = solved && mistakes === 0 && !hinted;
    const score = clean ? 1 : 0;
    const exp = 1 / (1 + Math.pow(10, (cur.rating - P.rating) / 400));
    const k = P.attempted < 20 ? 40 : 24;
    const before = P.rating;
    P.rating = Math.max(400, Math.min(3000, P.rating + k * (score - exp)));
    P.attempted++; if (solved) P.solved++;
    P.cleanRun = clean ? (P.cleanRun || 0) + 1 : 0; P.bestRun = Math.max(P.bestRun || 0, P.cleanRun);
    for (const t of cur.themes) { const r = (P.byTheme[t] = P.byTheme[t] || { s: 0, a: 0 }); r.a++; if (clean) r.s++; }
    P.history.push([Date.now(), Math.round(P.rating)]); P.history = P.history.slice(-120);
    { const dk = new Date(), k = dk.getFullYear() + "-" + String(dk.getMonth() + 1).padStart(2, "0") + "-" + String(dk.getDate()).padStart(2, "0"); P.daily = P.daily || {}; const r = (P.daily[k] = P.daily[k] || { a: 0, s: 0 }); r.a++; if (clean) r.s++; const ks = Object.keys(P.daily).sort(); if (ks.length > 120) ks.slice(0, ks.length - 120).forEach((x) => delete P.daily[x]); }
    P.seen.push(cur.id); P.seen = P.seen.slice(-3000);
    let pts = 0;
    if (clean) pts = 5 + Math.round(cur.rating / 200);
    else if (solved && hinted === 1 && mistakes === 0) pts = Math.round((5 + cur.rating / 200) / 2);
    else if (solved) pts = 2;
    if (clean && P.cleanRun > 0 && P.cleanRun % 5 === 0) pts += 10;
    // Missed puzzles go on a retry list; solving one cleanly takes it off.
    const mi = P.missed.findIndex((m) => m.id === cur.id);
    if (clean && mi >= 0) P.missed.splice(mi, 1);
    if (!clean && mi < 0) { P.missed.unshift({ id: cur.id, fen: cur.fen, moves: cur.moves, rating: cur.rating, themes: cur.themes, title: cur.title || "", opponentFirst: !!cur.opponentFirst }); P.missed = P.missed.slice(0, 60); }
    renderSetOptions();
    const res = pts ? award(pts, `Puzzle ${clean ? "solved" : "completed"} (${cur.rating})`) : (saveProgress(), { added: 0 });
    const diff = Math.round(P.rating - before);
    setStatus(clean ? "Solved!" : solved ? "Completed" : "Solution shown", clean ? `+${res.added} points` + (P.cleanRun % 5 === 0 ? " (5 in a row bonus!)" : "") : solved ? `+${res.added} points. Solve it without mistakes for full points.` : "No points this time. You'll get the next one!", clean ? "ok" : solved ? "" : "bad");
    ui.info.innerHTML = `<p><b>Puzzle rating:</b> ${cur.rating}</p><p><b>Themes:</b> ${cur.themes.map(themeLabel).map(esc).join(", ")}</p><p><b>Your rating:</b> ${Math.round(P.rating)} <span class="${diff >= 0 ? "tt-up" : "tt-down"}">(${diff >= 0 ? "+" : ""}${diff})</span></p>${!clean ? `<p class="tt-retry"><i class="fas fa-redo"></i> Added to your missed puzzles. Choose "Retry my missed puzzles" to try it again later.</p>` : cur.retry ? `<p class="tt-retry ok"><i class="fas fa-check"></i> Taken off your missed list.</p>` : ""}
      <p class="tt-links"><a href="/lab/play/?fen=${encodeURIComponent(board.game.fen())}"><i class="fas fa-chess"></i> Play on from here</a> · <a href="https://lichess.org/analysis/standard/${encodeURIComponent(startFen).replace(/%20/g, "_")}" target="_blank" rel="noopener"><i class="fas fa-search"></i> Analyse on Lichess</a>${cur.opponentFirst ? ` · <a href="https://lichess.org/training/${esc(cur.id)}" target="_blank" rel="noopener">Puzzle on Lichess</a>` : ""}</p>
      ${cur.opponentFirst ? `<p class="tt-credit">Puzzle from the Lichess database (CC0)</p>` : `<p class="tt-credit">ChessDepth Original</p>`}`;
    updateStats();
    track("lab_puzzle", { result: clean ? "clean" : solved ? "completed" : "shown", rating: cur.rating });
  }

  // Hint 1 circles the piece to move (half points); hint 2 draws the move.
  ui.hint.addEventListener("click", () => {
    if (!cur || done || busy) return;
    const u = cur.moves[step]; const piece = board.game.get(u.slice(0, 2));
    hinted = Math.min(2, hinted + 1);
    if (hinted === 1) {
      board.draw.show([{ from: u.slice(0, 2), to: u.slice(0, 2), c: "g" }]);
      setStatus("Hint", `Move your ${PIECE_NAMES[piece.type]} on ${u.slice(0, 2)}.`, "");
      ui.hint.innerHTML = `<i class="fas fa-lightbulb"></i>Show the move`;
    } else {
      board.draw.show([{ from: u.slice(0, 2), to: u.slice(2, 4), c: "g" }]);
      setStatus("Hint", `Play ${uciToSan(board.game.fen(), u)}.`, "");
      ui.hint.disabled = true;
    }
  });
  ui.show.addEventListener("click", async () => {
    if (!cur || done || busy) return; busy = true; mistakes++;
    const line = [];
    while (step < cur.moves.length) { line.push(uciToSan(board.game.fen(), cur.moves[step])); board.play(cur.moves[step]); step++; await wait(550); }
    busy = false; finish(false);
    ui.info.insertAdjacentHTML("afterbegin", `<p><b>Solution:</b> ${esc(line.join(" "))}</p>`);
  });
  ui.next.addEventListener("click", next);
  [ui.set, ui.theme, ui.level].forEach((s) => s.addEventListener("change", () => { renderSetOptions(); next(); }));
  // Keyboard: N or Enter = next puzzle, H = hint.
  document.addEventListener("keydown", (e) => {
    if (e.target.closest("input, select, textarea") || e.ctrlKey || e.metaKey || e.altKey) return;
    if ((e.key === "n" || e.key === "Enter") && done) { e.preventDefault(); next(); }
    if (e.key === "h" && !done) { e.preventDefault(); ui.hint.click(); }
  });
  updateStats();
  next();
}
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
