// ChessDepth Chess Lab - Tactics trainer.
import { startLabPage, toast, esc } from "./shell.js";
import { award, saveProgress, track } from "./lab-core.js";
import { makeBoard, uciToSan, PIECE_NAMES } from "./board.js";
import { puzzlesNear } from "./puzzles.js";
import * as T from "./trainer.js";
import { COLLECTIONS, loadOriginals, inCollection } from "./originals-data.js";

const BANDS = [["beginner", 0, 800], ["intermediate", 800, 1400], ["advanced", 1400, 2000], ["expert", 2000, 9999]];
const THEME_LABELS = { advantage: "Winning advantage", fork: "Fork", pin: "Pin", skewer: "Skewer", discoveredAttack: "Discovered attack", doubleCheck: "Double check", deflection: "Deflection", attraction: "Decoy", hangingPiece: "Hanging piece", trappedPiece: "Trapped piece", backRankMate: "Back-rank mate", smotheredMate: "Smothered mate", mateIn1: "Mate in 1", mateIn2: "Mate in 2", mateIn3: "Mate in 3", sacrifice: "Sacrifice", intermezzo: "Zwischenzug", xRayAttack: "X-ray", clearance: "Clearance", interference: "Interference", quietMove: "Quiet move", defensiveMove: "Defensive move", promotion: "Promotion", advancedPawn: "Advanced pawn", endgame: "Endgame", rookEndgame: "Rook endgame", pawnEndgame: "Pawn endgame", opening: "Opening", middlegame: "Middlegame", kingsideAttack: "Kingside attack", capturingDefender: "Capture the defender", exposedKing: "Exposed king" };
const FILTER_THEMES = ["fork", "pin", "skewer", "discoveredAttack", "deflection", "attraction", "hangingPiece", "sacrifice", "mateIn1", "mateIn2", "mateIn3", "backRankMate", "promotion", "rookEndgame", "pawnEndgame", "defensiveMove", "quietMove", "intermezzo"];
export const themeLabel = (t) => THEME_LABELS[t] || t;

startLabPage({ toolName: "the Tactics trainer", ready: run });

async function run(st, prog) {
  const P = prog.puzzle;
  const el = document.getElementById("tt-board");
  const ui = {
    status: document.getElementById("tt-status"), sub: document.getElementById("tt-sub"),
    rating: document.getElementById("tt-rating"), solved: document.getElementById("tt-solved"), run: document.getElementById("tt-run"),
    info: document.getElementById("tt-info"), hint: document.getElementById("tt-hint"), show: document.getElementById("tt-show"), next: document.getElementById("tt-next"),
    set: document.getElementById("tt-set"), theme: document.getElementById("tt-theme"), level: document.getElementById("tt-level"), col: document.getElementById("tt-col"),
  };
  ui.theme.innerHTML = `<option value="">All themes</option>` + FILTER_THEMES.map((t) => `<option value="${t}">${themeLabel(t)}</option>`).join("");
  ui.col.innerHTML = `<option value="">All Originals</option>` + Object.entries(COLLECTIONS).map(([k, c]) => `<option value="${k}">${c[0]}</option>`).join("");
  P.missed = Array.isArray(P.missed) ? P.missed : [];
  let focus = "";   // "Train my weaknesses": one area only, or "" for the mix
  T.memory(P);   // the trainer learns from every puzzle, whichever set is chosen
  const params = new URLSearchParams(location.search);
  if (params.get("set") === "trainer") ui.set.value = "trainer";
  if (T.GROUPS[params.get("area")]) { ui.set.value = "trainer"; focus = params.get("area"); }
  if (params.get("set") === "missed" && P.missed.length) {   // the option has to exist before it can be chosen
    ui.set.insertAdjacentHTML("beforeend", '<option value="missed"></option>'); ui.set.value = "missed";
  }
  if (params.get("set") === "originals") { ui.set.value = "originals"; if (COLLECTIONS[params.get("col")]) ui.col.value = params.get("col"); }
  { const t = params.get("theme");   // the Progress page also links to themes that are not in the short list
    if (THEME_LABELS[t] && !FILTER_THEMES.includes(t)) ui.theme.insertAdjacentHTML("beforeend", `<option value="${t}">${themeLabel(t)}</option>`);
    if (THEME_LABELS[t]) ui.theme.value = t; }
  function renderTrainer() {
    const box = document.getElementById("tt-trainer"), on = ui.set.value === "trainer";
    box.classList.toggle("hidden", !on); if (!on) return;
    const s = T.summary(P);
    box.innerHTML = `<h2 class="tt-tr-h"><i class="fas fa-crosshairs" aria-hidden="true"></i> Your areas <small>${s.known} of ${s.total} measured</small></h2>
      ${s.today.n ? `<p class="tt-tr-today"><b>Today:</b> ${s.today.clean} of ${s.today.n} solved cleanly</p>` : ""}
      <p class="tt-tr-p">Picks puzzles for your weaker areas, at a level you should solve about 7 times in 10. Missed puzzles come back after 1, 3, 7 and 21 days${s.due ? ` (${s.due} due now)` : ""}.</p>
      ${focus ? `<p class="tt-tr-focus">Training only <b>${esc(T.GROUPS[focus][0].toLowerCase())}</b>. <button type="button" class="lab-link-btn" data-focus="">Back to mixed</button></p>` : `<p class="tt-tr-p">Tap an area to train only that.</p>`}
      <ul class="tt-tr-list">${s.rows.map((r) => `<li class="${r.known ? "" : "is-new"}${focus === r.g ? " is-on" : ""}"><button type="button" data-focus="${r.g}" aria-pressed="${focus === r.g}">${esc(r.name)}</button>${r.known ? `<b>${r.rating}</b><small>${r.s}/${r.a} clean</small>` : `<small>${r.a ? `${r.a} of 5 puzzles` : "not measured yet"}</small>`}</li>`).join("")}</ul>`;
  }
  function renderSetOptions() {
    let o = ui.set.querySelector('option[value="missed"]');
    if (!o) { o = document.createElement("option"); o.value = "missed"; ui.set.appendChild(o); }
    o.textContent = `Retry my missed puzzles (${P.missed.length})`; o.disabled = !P.missed.length;
    if (!P.missed.length && ui.set.value === "missed") ui.set.value = "lichess";
    document.getElementById("tt-filters-lichess").classList.toggle("hidden", ui.set.value === "missed" || ui.set.value === "trainer" || (ui.set.value === "originals" && !!ui.col.value));
    document.getElementById("tt-col-box").classList.toggle("hidden", ui.set.value !== "originals");
    renderTrainer();
  }
  renderSetOptions();

  let runNo = 0, cur = null, step = 0, mistakes = 0, hinted = 0, done = false, busy = false, startFen = "";
  const board = await makeBoard(el, { onUserMove, canDrag: () => cur && !done && !busy, continueHere: () => cur && done && !busy });

  function updateStats() {
    ui.rating.textContent = Math.round(P.rating); ui.solved.textContent = P.solved; ui.run.textContent = P.cleanRun || 0;
  }
  function setStatus(text, sub, kind) {
    ui.status.textContent = text; ui.sub.textContent = sub || "";
    ui.status.parentElement.className = "tt-status " + (kind || "");
  }

  // Train my weaknesses: trainer.js chooses the area and level, this finds a fresh puzzle for it.
  async function pickTrainer() {
    const c = focus ? { kind: "focus", order: [focus] } : T.choose(P);
    if (c.kind === "review") { const m = c.puzzle; return { ...m, moves: m.moves.slice(), themes: m.themes.slice(), retry: true, kind: "review", group: "" }; }
    const seen = new Set(P.seen);
    for (const g of c.order) {
      const target = T.targetRating(P, g); let cand = [];
      for (const n of [2, 4]) {
        cand = (await puzzlesNear(target, n)).filter((p) => !seen.has(p.id) && Math.abs(p.rating - target) <= 200 && T.groupsOf(p.themes).includes(g));
        if (cand.length >= 12) break;
      }
      if (cand.length < 3) continue;
      cand.sort((a, b) => Math.abs(a.rating - target) - Math.abs(b.rating - target));
      return { ...cand[Math.floor(Math.random() * Math.min(12, cand.length))], kind: c.kind, group: g };
    }
    return null;   // nothing fresh at this level: the caller falls back to the ordinary picker
  }

  async function pickPuzzle() {
    if (ui.set.value === "trainer") { const p = await pickTrainer(); if (p) return p; }
    if (ui.set.value === "missed" && P.missed.length) {
      // Puzzles that are due come first, and the same one never twice in a row.
      const due = T.dueMissed(P), other = (l) => (l.length > 1 && cur ? l.filter((x) => x.id !== cur.id) : l), l = other(due.length ? due : P.missed);
      const m = l[Math.floor(Math.random() * Math.min(l.length, 10))];
      return { ...m, moves: m.moves.slice(), themes: m.themes.slice(), retry: true };
    }
    if (ui.set.value === "originals") {
      // Originals respect the theme and difficulty filters too; if a filter leaves nothing, it is relaxed.
      // A collection runs from easy to hard, fresh puzzles first.
      if (ui.col.value) {
        const l = inCollection(await loadOriginals(), ui.col.value), fresh = l.filter((p) => !P.seen.includes(p.id));
        document.getElementById("tt-col-note").textContent = `${l.length - fresh.length} of ${l.length} tried in this collection.`;
        return fresh[0] || { ...l[Math.floor(Math.random() * l.length)], retry: true, again: true };   // seen before: practice only, the rating stays
      }
      document.getElementById("tt-col-note").textContent = "";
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
    const my = ++runNo; busy = true; done = false; mistakes = 0; hinted = 0; step = 0;
    ui.info.innerHTML = ""; ui.next.classList.add("hidden"); ui.hint.classList.remove("hidden"); ui.show.classList.remove("hidden"); ui.hint.disabled = false; ui.show.disabled = false;
    ui.hint.innerHTML = `<i class="far fa-lightbulb"></i>Hint`;
    let picked = null;
    try { picked = await pickPuzzle(); } catch (e) { if (my !== runNo) return; cur = null; busy = false; setStatus("Couldn't load a puzzle", "Check your internet connection, then press Next puzzle.", "bad"); ui.next.classList.remove("hidden"); ui.hint.disabled = ui.show.disabled = true; return; }
    if (my !== runNo) return;   // the set or filter changed while this was loading
    cur = picked;
    if (!cur) { setStatus("No puzzles match these filters", "Try another theme."); busy = false; return; }
    board.load(cur.fen);
    const solverColor = cur.opponentFirst ? (board.game.turn() === "w" ? "b" : "w") : board.game.turn();
    board.orient(solverColor);
    const side = solverColor === "w" ? "White" : "Black";
    setStatus(`${side} to move`, (cur.kind === "review" ? "Review: " : cur.retry && !cur.again ? "Retry: " : "") + (cur.title || "Find the best move."), "");
    if (cur.opponentFirst) {
      await wait(500); if (my !== runNo) return; board.play(cur.moves[0]); step = 1;
    }
    startFen = board.game.fen();
    busy = false;
  }

  function onUserMove(mv) {
    if (!cur || done || busy) return false;
    const expected = cur.moves[step];
    const g = board.game;
    const isExpected = mv.uci === expected;
    let alsoMate = false;
    if (!isExpected && step === cur.moves.length - 1) {
      const t = g.move({ from: mv.from, to: mv.to, promotion: mv.promotion }); alsoMate = t && g.isCheckmate(); g.undo();
    }
    if (isExpected || alsoMate) {
      g.move({ from: mv.from, to: mv.to, promotion: mv.promotion }); step++;
      if (step >= cur.moves.length) { finish(true); return true; }
      setStatus("Correct! Keep going", "Your opponent replies…", "ok");
      busy = true; const my = runNo;
      setTimeout(() => { if (my !== runNo) return; board.play(cur.moves[step]); step++; busy = false; setStatus("Your move", "Find the follow-up.", "ok"); }, 450);
      return true;
    }
    mistakes++;
    setStatus("Not the best move", mistakes === 1 ? "Try again, or use a hint." : "Keep looking, or show the solution.", "bad");
    return false;
  }

  function finish(solved) {
    done = true; ui.hint.disabled = true; ui.show.disabled = true; ui.next.classList.remove("hidden");
    ui.hint.classList.add("hidden"); ui.show.classList.add("hidden");   // only "Next puzzle" is useful now
    board.draw.clear();
    const clean = solved && mistakes === 0 && !hinted;
    const isReview = cur.kind === "review", why = cur.kind ? T.reason(P, cur.kind, cur.group) : "";   // the reason names the theme, so it is only shown after the puzzle
    const score = clean ? 1 : 0;
    const exp = 1 / (1 + Math.pow(10, (cur.rating - P.rating) / 400));
    const k = P.attempted < 20 ? 40 : 24;
    const before = P.rating;
    if (!cur.retry) T.learn(P, cur, clean, before);
    if (cur.kind) T.note(P, cur.kind, cur.group, cur, clean);
    if (!cur.retry) P.rating = Math.max(400, Math.min(3000, P.rating + k * (score - exp)));   // a puzzle you have seen before says nothing new about your strength
    if (!cur.retry) P.attempted++; if (solved) P.solved++;
    P.cleanRun = clean ? (P.cleanRun || 0) + 1 : 0; P.bestRun = Math.max(P.bestRun || 0, P.cleanRun);
    if (!cur.retry) for (const t of cur.themes) { const r = (P.byTheme[t] = P.byTheme[t] || { s: 0, a: 0 }); r.a++; if (clean) r.s++; }
    if (!cur.retry) P.history.push([Date.now(), Math.round(P.rating)]); P.history = P.history.slice(-120);
    { const dk = new Date(), k = dk.getFullYear() + "-" + String(dk.getMonth() + 1).padStart(2, "0") + "-" + String(dk.getDate()).padStart(2, "0"); P.daily = P.daily || {}; const r = (P.daily[k] = P.daily[k] || { a: 0, s: 0 }); r.a++; if (clean) r.s++; const ks = Object.keys(P.daily).sort(); if (ks.length > 120) ks.slice(0, ks.length - 120).forEach((x) => delete P.daily[x]); }
    P.seen.push(cur.id); P.seen = P.seen.slice(-3000);
    let pts = 0;
    if (clean) pts = 5 + Math.round(cur.rating / 200);
    else if (solved && hinted === 1 && mistakes === 0) pts = Math.round((5 + cur.rating / 200) / 2);
    else if (solved) pts = 2;
    if (clean && P.cleanRun > 0 && P.cleanRun % 5 === 0) pts += 10;
    // Missed puzzles go on a retry list; solving one cleanly takes it off.
    const mi = P.missed.findIndex((m) => m.id === cur.id);
    const rev = isReview ? T.review(P, cur.id, clean) : "";
    if (!isReview && clean && mi >= 0) P.missed.splice(mi, 1);
    if (!clean && mi < 0) T.addMissed(P, cur);
    renderSetOptions();
    const res = pts ? award(pts, `Puzzle ${clean ? "solved" : "completed"} (${cur.rating})`) : (saveProgress(), { added: 0 });
    const diff = Math.round(P.rating - before);
    setStatus(clean ? "Solved!" : solved ? "Completed" : "Solution shown", clean ? `+${res.added} points` + (P.cleanRun % 5 === 0 ? " (5 in a row bonus!)" : "") : solved ? `+${res.added} points. Solve it without mistakes for full points.` : "No points this time. You'll get the next one!", clean ? "ok" : solved ? "" : "bad");
    ui.info.innerHTML = `${why ? `<p class="tt-why"><b>Why this puzzle:</b> ${esc(why)}</p>` : ""}${isReview ? `<p>${rev === "learned" ? "Learned! It leaves your review list." : rev === "later" ? "Good. It comes back after a longer gap." : "It comes back tomorrow."}</p>` : ""}<p><b>Puzzle rating:</b> ${cur.rating}</p><p><b>Themes:</b> ${cur.themes.map(themeLabel).map(esc).join(", ")}</p><p><b>Your rating:</b> ${Math.round(P.rating)} ${cur.retry ? "<small>(no change: you have seen this puzzle before)</small>" : `<span class="${diff >= 0 ? "tt-up" : "tt-down"}">(${diff >= 0 ? "+" : ""}${diff})</span>`}</p>${isReview ? "" : !clean ? `<p class="tt-retry"><i class="fas fa-redo"></i> ${cur.kind ? "Added to your review list. It comes back tomorrow." : 'Added to your missed puzzles. Choose "Retry my missed puzzles" to try it again later.'}</p>` : cur.retry && mi >= 0 ? `<p class="tt-retry ok"><i class="fas fa-check"></i> Taken off your missed list.</p>` : ""}
      <p class="tt-links"><a href="/lab/play/?fen=${encodeURIComponent(board.game.fen())}"><i class="fas fa-chess"></i> Play on from here</a> · <a href="/lab/board/?fen=${encodeURIComponent(startFen)}" target="_blank" rel="noopener"><i class="fas fa-microscope"></i> Analyse this puzzle</a>${cur.opponentFirst ? ` · <a href="https://lichess.org/training/${esc(cur.id)}" target="_blank" rel="noopener">Puzzle on Lichess</a>` : ""}</p>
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
    if (!cur || done || busy) return; busy = true; mistakes++; const my = runNo;
    ui.hint.disabled = ui.show.disabled = true;
    const line = [];
    while (step < cur.moves.length) { line.push(uciToSan(board.game.fen(), cur.moves[step])); board.play(cur.moves[step]); step++; await wait(550); if (my !== runNo) return; }
    busy = false; finish(false);
    ui.info.insertAdjacentHTML("afterbegin", `<p><b>Solution:</b> ${esc(line.join(" "))}</p>`);
  });
  ui.next.addEventListener("click", () => { next(); board.reveal(); });
  document.getElementById("tt-trainer").addEventListener("click", (e) => {
    const b = e.target.closest("[data-focus]"); if (!b) return;
    focus = b.dataset.focus === focus ? "" : b.dataset.focus; track("lab_trainer_focus", { area: focus || "mixed" }); renderTrainer(); next();
  });
  [ui.set, ui.theme, ui.level, ui.col].forEach((s) => s.addEventListener("change", () => { renderSetOptions(); next(); }));
  // Keyboard: N or Enter = next puzzle, H = hint.
  document.addEventListener("keydown", (e) => {
    if (e.target.closest("input, select, textarea") || e.ctrlKey || e.metaKey || e.altKey) return;
    if ((e.key === "n" || (e.key === "Enter" && !e.target.closest("a, button"))) && (done || (!cur && !busy))) { e.preventDefault(); next(); }
    if (e.key === "h" && !done) { e.preventDefault(); ui.hint.click(); }
  });
  updateStats();
  next();
}
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
