// ChessDepth Chess Lab - Play vs computer: eight levels, hints, take-backs, play from any position, post-game review.
import { startLabPage, toast, esc } from "./shell.js";
import { award, saveProgress, track, firstName } from "./lab-core.js";
import { makeBoard, uciToSan, Chess } from "./board.js";
import { bestMove, engineMove, loadEngine, newGame } from "./engine.js";

startLabPage({ toolName: "Play vs computer", ready: run });

const START = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1";
// approx = rough playing strength, so families know what to pick.
const LEVELS = [
  { n: 1, name: "Beginner", approx: "~400", note: "Makes lots of mistakes. Perfect for your first games.", opts: { skill: 0, depth: 1 }, random: 0.35 },
  { n: 2, name: "Novice", approx: "~700", note: "Knows the rules well, but often misses threats.", opts: { skill: 2, depth: 2 }, random: 0.15 },
  { n: 3, name: "Casual", approx: "~1000", note: "Plays sensible moves but still blunders pieces.", opts: { skill: 5, depth: 4 }, random: 0.05 },
  { n: 4, name: "Club", approx: "~1350", note: "A solid club player. Punishes hanging pieces.", opts: { elo: 1350, movetime: 400 } },
  { n: 5, name: "Strong club", approx: "~1600", note: "Good tactics. You'll need a plan.", opts: { elo: 1600, movetime: 500 } },
  { n: 6, name: "Expert", approx: "~1900", note: "Tournament strength. Very few gifts.", opts: { elo: 1900, movetime: 600 } },
  { n: 7, name: "Master", approx: "~2200", note: "Master level. Every mistake is punished.", opts: { elo: 2200, movetime: 800 } },
  { n: 8, name: "Stockfish", approx: "full", note: "Stockfish at full strength. Good luck!", opts: { skill: 20, movetime: 1000 } },
];
const LS_KEY = "cd-lab-play-game";
const ls = { get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }, set(k, v) { try { localStorage.setItem(k, v); } catch (e) { /* storage blocked */ } }, del(k) { try { localStorage.removeItem(k); } catch (e) { /* storage blocked */ } } };

async function run(st, prog) {
  const $ = (id) => document.getElementById(id);
  const ui = { setup: $("pl-setup"), levels: $("pl-levels"), levelNote: $("pl-level-note"), fenNote: $("pl-fen-note"), start: $("pl-start"), game: $("pl-game"), status: $("pl-status"), hint: $("pl-hint"), back: $("pl-back"), flip: $("pl-flip"), resign: $("pl-resign"), moves: $("pl-moves"), after: $("pl-after"), review: $("pl-review"), again: $("pl-again"), lichess: $("pl-lichess"), rv: $("pl-rv"), record: $("pl-record"), top: $("pl-top"), bottom: $("pl-bottom") };
  const P = prog.play;
  // A game: { fen0, ucis: [], level, me, hints, over, result }
  let G = null, busy = false, token = 0, view = null, asking = false;
  const params = new URLSearchParams(location.search);
  let customFen = null;
  if (params.get("fen")) { try { const g = new Chess(params.get("fen")); if (!g.isGameOver()) customFen = g.fen(); } catch (e) { customFen = null; } }
  let level = Number(ls.get("cd-lab-play-level")) || suggestLevel(), color = customFen ? new Chess(customFen).turn() : "w";

  const board = await makeBoard($("pl-board"), { onUserMove, canDrag: () => G && !G.over && !busy && view == null && board.game.turn() === G.me, continueHere: () => !!G && G.over && !busy });
  loadEngine().catch(() => {});

  // Suggest a level from the member's puzzle rating (puzzle ratings run higher than playing strength).
  function suggestLevel() { const r = prog.puzzle.rating || 1200; return r < 900 ? 1 : r < 1150 ? 2 : r < 1400 ? 3 : r < 1650 ? 4 : r < 1900 ? 5 : r < 2150 ? 6 : 7; }

  function renderLevels() {
    ui.levels.innerHTML = LEVELS.map((l) => { const r = (P.byLevel || {})[l.n]; return `<button type="button" class="pl-lv${l.n === level ? " is-active" : ""}" data-lv="${l.n}" role="radio" aria-checked="${l.n === level}"><b>${l.n}</b><small>${esc(l.name)}</small>${r && r.w ? '<i class="fas fa-trophy" aria-label="beaten"></i>' : ""}</button>`; }).join("");
    const L = LEVELS[level - 1];
    ui.levelNote.innerHTML = `<b>${esc(L.name)}</b>${L.approx === "full" ? "" : ` (rated ${L.approx})`}: ${esc(L.note)}${level === suggestLevel() ? ' <span class="pl-tag">Suggested for you</span>' : ""}`;
  }
  function renderRecord() {
    if (!P.games) { ui.record.innerHTML = ""; return; }
    const best = Math.max(0, ...Object.entries(P.byLevel || {}).filter(([, r]) => r.w).map(([k]) => Number(k)));
    ui.record.innerHTML = `<h2 class="pl-h2">Your record</h2><div class="pl-rec"><span><b>${P.games}</b> games</span><span class="ok"><b>${P.w}</b> won</span><span><b>${P.d}</b> drawn</span><span class="bad"><b>${P.l}</b> lost</span>${best ? `<span><i class="fas fa-trophy"></i> Best win: <b>level ${best}</b></span>` : ""}</div>
      ${(P.history || []).length ? `<ul class="pl-hist">${P.history.slice(-5).reverse().map((h) => `<li><span class="pl-res pl-res-${h[2]}">${h[2] === "w" ? "Won" : h[2] === "d" ? "Draw" : "Lost"}</span> as ${h[3] === "w" ? "White" : "Black"} vs level ${h[1]}<small>${new Date(h[0]).toLocaleDateString(undefined, { day: "numeric", month: "short" })}</small></li>`).join("")}</ul>` : ""}`;
  }
  function renderColors() { document.querySelectorAll("[data-color]").forEach((b) => { const on = b.dataset.color === color; b.classList.toggle("is-active", on); b.setAttribute("aria-checked", on); }); }
  function setStatus(html, kind) { ui.status.className = "op-status " + (kind || ""); ui.status.innerHTML = html; }
  function players() {
    const L = LEVELS[G ? G.level - 1 : level - 1], me = G ? G.me : "w", flipped = board && $("pl-board").orientation === "black";
    const you = `<span class="pl-dot pl-dot-${me}"></span><b>${esc(firstName(st.user))}</b>`, cpu = `<span class="pl-dot pl-dot-${me === "w" ? "b" : "w"}"></span><b>Computer</b> <small>Level ${L.n} · ${esc(L.name)}</small>`;
    const bottomIsMe = (me === "w") !== flipped;
    ui.bottom.innerHTML = bottomIsMe ? you : cpu; ui.top.innerHTML = bottomIsMe ? cpu : you;
  }

  // ---- game state
  function save() { if (G && !G.over) ls.set(LS_KEY, JSON.stringify(G)); else ls.del(LS_KEY); }
  function rebuild() { const g = new Chess(G.fen0); for (const u of G.ucis) g.move({ from: u.slice(0, 2), to: u.slice(2, 4), promotion: u[4] }); return g; }
  function sync() { board.game.load(rebuild().fen()); board.sync(); }
  function renderMoves() {
    const g = new Chess(G.fen0), sans = G.ucis.map((u) => g.move({ from: u.slice(0, 2), to: u.slice(2, 4), promotion: u[4] }).san);
    const black0 = new Chess(G.fen0).turn() === "b", n0 = Number(G.fen0.split(" ")[5]) || 1;
    const items = []; let i = 0, num = n0;
    if (black0 && sans.length) { items.push(`<li><span class="pl-n">${num}.</span><span class="pl-gap">…</span><button type="button" class="pl-mv" data-ply="1"${view === 1 ? ' aria-current="true"' : ""}>${esc(sans[0])}</button></li>`); i = 1; num++; }
    for (; i < sans.length; i += 2, num++) items.push(`<li><span class="pl-n">${num}.</span><button type="button" class="pl-mv${view === i + 1 ? " is-cur" : ""}" data-ply="${i + 1}">${esc(sans[i])}</button>${sans[i + 1] ? `<button type="button" class="pl-mv${view === i + 2 ? " is-cur" : ""}" data-ply="${i + 2}">${esc(sans[i + 1])}</button>` : ""}</li>`);
    ui.moves.innerHTML = items.join("");
    const at = ui.moves.querySelector(".is-cur"); ui.moves.scrollTop = at ? Math.max(0, at.offsetTop - ui.moves.offsetTop - ui.moves.clientHeight / 2) : ui.moves.scrollHeight;
  }
  function showSetup() {
    G = null; view = null; token++; busy = false;
    ui.setup.classList.remove("hidden"); ui.game.classList.add("hidden");
    board.load(customFen || START); board.orient(color === "b" ? "b" : "w");
    ui.fenNote.classList.toggle("hidden", !customFen);
    if (customFen) ui.fenNote.innerHTML = `<i class="fas fa-chess-board"></i> Starting from the position you chose (${new Chess(customFen).turn() === "w" ? "White" : "Black"} to move). <button type="button" class="lab-link" id="pl-clear-fen">Use the normal start</button>`;
    renderLevels(); renderColors(); renderRecord(); players();
  }
  async function startGame(saved) {
    token++; view = null;
    ui.review.disabled = false; stopAsking();
    if (saved) G = saved;
    else { const me = color === "r" ? (Math.random() < .5 ? "w" : "b") : color; G = { fen0: customFen || START, ucis: [], level, me, hints: 0, backs: 0, over: false, result: null, t: Date.now() }; }
    ui.setup.classList.add("hidden"); ui.game.classList.remove("hidden"); ui.after.classList.add("hidden"); ui.rv.classList.add("hidden"); ui.rv.innerHTML = "";
    [ui.hint, ui.back, ui.resign].forEach((b) => (b.disabled = false));
    board.orient(G.me); sync(); newGame(); renderMoves(); players(); save();
    track("lab_play_start", { level: G.level, color: G.me, custom: G.fen0 !== START });
    if (!saved) toast(`<b>Game on!</b> You're ${G.me === "w" ? "White" : "Black"} against level ${G.level}.`);
    if (board.game.turn() !== G.me) await computerMove(token);
    else setStatus("Your move.");
  }

  function onUserMove(mv) {
    if (!G || G.over || busy || view != null || board.game.turn() !== G.me) return false;
    const m = board.game.move({ from: mv.from, to: mv.to, promotion: mv.promotion }); if (!m) return false;
    G.ucis.push(m.from + m.to + (m.promotion || "")); board.draw.clear(); renderMoves(); save();
    if (checkEnd()) return true;
    busy = true; const t = token; setTimeout(() => computerMove(t), 150);
    return true;
  }
  async function computerMove(t) {
    busy = true; setStatus('<i class="fas fa-circle-notch fa-spin"></i> The computer is thinking…');
    const L = LEVELS[G.level - 1], fen = board.game.fen();
    let uci = null;
    try {
      const legal = board.game.moves({ verbose: true });
      if (L.random && Math.random() < L.random) { const m = legal[Math.floor(Math.random() * legal.length)]; uci = m.from + m.to + (m.promotion || ""); await new Promise((r) => setTimeout(r, 400)); }
      else { const r = await engineMove(fen, L.opts); uci = r.move; }
    } catch (e) { if (t !== token) return; busy = false; setStatus('The computer didn\'t answer. <button type="button" class="lab-link" id="pl-retry">Try again</button>', "bad"); return; }
    if (t !== token || !G || G.over) return;
    if (!uci || uci === "(none)") { busy = false; checkEnd(); return; }
    if (view != null) { view = null; sync(); }   // looking at an earlier move when the reply came: return to the game first
    board.play(uci); G.ucis.push(uci); renderMoves(); save(); busy = false;
    if (!checkEnd()) setStatus(board.game.inCheck() ? "<b>Check!</b> Your move." : "Your move.");
  }
  function checkEnd() {
    const g = rebuild(); let res = null, why = "";   // the full game, so repetitions count after a take-back or a reload
    if (g.isCheckmate()) { res = g.turn() === G.me ? "l" : "w"; why = "Checkmate"; }
    else if (g.isStalemate()) { res = "d"; why = "Stalemate"; }
    else if (g.isInsufficientMaterial()) { res = "d"; why = "Not enough material to checkmate"; }
    else if (g.isThreefoldRepetition()) { res = "d"; why = "Draw by repetition"; }
    else if (g.isDraw()) { res = "d"; why = "Draw by the 50-move rule"; }
    if (!res) return false;
    finish(res, why); return true;
  }
  function finish(res, why) {
    G.over = true; G.result = res; busy = false; save();
    [ui.hint, ui.back, ui.resign].forEach((b) => (b.disabled = true));
    const myMoves = G.ucis.filter((_, i) => (new Chess(G.fen0).turn() === G.me ? i % 2 === 0 : i % 2 === 1)).length;
    P.games++; P[res]++; const r = (P.byLevel[G.level] = P.byLevel[G.level] || { w: 0, d: 0, l: 0 }); r[res]++;
    P.history = (P.history || []).concat([[Date.now(), G.level, res, G.me]]).slice(-50);
    let pts = 0;
    if (myMoves >= 8 || (res === "w" && why === "Checkmate")) pts = res === "w" ? 10 + 5 * G.level : res === "d" ? 5 + 2 * G.level : 3;
    if (res === "w" && G.hints) pts = Math.round(pts / 2);
    const out = pts ? award(pts, `Game vs level ${G.level}: ${res === "w" ? "won" : res === "d" ? "drawn" : "lost"}`) : (saveProgress(), { added: 0 });
    const head = res === "w" ? `<b>${esc(why)}. You won!</b>` : res === "d" ? `<b>${esc(why)}.</b> It's a draw.` : `<b>${esc(why)}.</b> The computer won this time.`;
    setStatus(`${head}${out.added ? ` +${out.added} points.` : myMoves < 8 ? " (Games under 8 moves don't earn points.)" : ""}`, res === "w" ? "ok" : res === "l" ? "bad" : "");
    if (res === "w") toast(`<b><i class="fas fa-trophy"></i> You beat level ${G.level}!</b>${G.level < 8 ? " Ready for the next level?" : ""}`);
    ui.after.classList.remove("hidden");
    ui.lichess.href = G.fen0 === START ? `https://lichess.org/analysis/pgn/${encodeURIComponent(pgnMoves())}` : `https://lichess.org/analysis/standard/${G.fen0.replace(/ /g, "_")}`;
    renderRecord(); renderLevels();
    track("lab_play_end", { level: G.level, result: res, moves: myMoves });
  }
  function pgnMoves() { const g = new Chess(G.fen0); G.ucis.forEach((u) => g.move({ from: u.slice(0, 2), to: u.slice(2, 4), promotion: u[4] })); return g.pgn(); }

  // ---- post-game review: Stockfish checks every position and marks the moves that lost the most.
  const toCp = (s) => (!s ? 0 : s.mate != null ? (s.mate > 0 ? 1 : -1) * (1000 - Math.min(Math.abs(s.mate), 20) * 10) : Math.max(-1000, Math.min(1000, s.cp)));
  async function review() {
    try { await runReview(); }
    catch (e) { console.error(e); ui.rv.innerHTML = `<p class="pl-rv-tip">The review couldn't finish on this device. Press "Review my game" to try again.</p>`; ui.review.disabled = false; }
  }
  async function runReview() {
    const t = token; ui.review.disabled = true; ui.rv.classList.remove("hidden");
    const g = new Chess(G.fen0), fens = [g.fen()], sans = [];
    for (const u of G.ucis) { sans.push(g.move({ from: u.slice(0, 2), to: u.slice(2, 4), promotion: u[4] }).san); fens.push(g.fen()); }
    const evals = [], bests = [];   // eval from White's side, best move in each position
    for (let i = 0; i < fens.length; i++) {
      ui.rv.innerHTML = `<p class="pl-rv-wait"><i class="fas fa-circle-notch fa-spin"></i> Stockfish is checking your game… ${Math.round((i / fens.length) * 100)}%</p><div class="pl-rv-bar"><span style="width:${(i / fens.length) * 100}%"></span></div>`;
      const c = new Chess(fens[i]);
      if (c.isGameOver()) { evals.push(c.isCheckmate() ? (c.turn() === "w" ? -1000 : 1000) : 0); bests.push(null); continue; }
      const r = await bestMove(fens[i], 220); if (t !== token) return;
      const v = toCp(r.score); evals.push(c.turn() === "w" ? v : -v); bests.push(r.move);
    }
    const sign = G.me === "w" ? 1 : -1, marks = [];
    let lossSum = 0, mine = 0;
    for (let i = 0; i < G.ucis.length; i++) {
      if (new Chess(fens[i]).turn() !== G.me) continue;
      mine++;
      const before = evals[i] * sign, after = evals[i + 1] * sign;
      // Losing ground matters less once the game is already decided either way.
      const loss = Math.max(0, before - after), capped = Math.min(loss, 600);
      lossSum += Math.abs(before) > 700 && Math.abs(after) > 700 && Math.sign(before) === Math.sign(after) ? 0 : capped;
      const kind = loss >= 300 ? "blunder" : loss >= 150 ? "mistake" : loss >= 70 ? "inaccuracy" : null;
      if (kind && bests[i] !== G.ucis[i] && !(before > 700 && after > 400) && !(before < -700)) marks.push({ ply: i + 1, i, kind, loss, san: sans[i], best: bests[i] ? uciToSan(fens[i], bests[i]) : null, bestUci: bests[i], before, after });
    }
    const acpl = mine ? lossSum / mine : 0, accuracy = Math.max(0, Math.min(100, Math.round(103 * Math.exp(-0.0045 * acpl) - 3)));
    const count = (k) => marks.filter((m) => m.kind === k).length;
    const moveNo = (i) => { const n0 = Number(G.fen0.split(" ")[5]) || 1, black0 = new Chess(G.fen0).turn() === "b"; const ply = i + (black0 ? 1 : 0); return `${n0 + Math.floor(ply / 2)}${ply % 2 ? "…" : "."}`; };
    const fmt = (v) => (Math.abs(v) >= 900 ? (v > 0 ? "winning" : "losing") : (v > 0 ? "+" : "") + (v / 100).toFixed(1));
    const worst = marks.slice().sort((a, b) => b.loss - a.loss)[0];
    ui.rv.innerHTML = `<h2 class="pl-h2">Game review</h2>
      <div class="pl-rv-sum"><div class="pl-acc"><b>${accuracy}%</b><small>accuracy</small></div>
        <span class="pl-k pl-k-blunder"><b>${count("blunder")}</b> blunders</span><span class="pl-k pl-k-mistake"><b>${count("mistake")}</b> mistakes</span><span class="pl-k pl-k-inaccuracy"><b>${count("inaccuracy")}</b> inaccuracies</span></div>
      ${evalGraph(evals, sign)}
      ${marks.length ? `<p class="pl-rv-tip">${worst ? `Your biggest turning point was <b>${moveNo(worst.i)} ${esc(worst.san)}</b>${worst.best ? `. Stockfish preferred <b>${esc(worst.best)}</b>` : ""}. Tap a move to see the position.` : ""}</p>
      <ul class="pl-rv-list">${marks.map((m) => `<li><button type="button" class="pl-rv-item pl-rv-${m.kind}" data-i="${m.i}" data-best="${m.bestUci || ""}"><span class="pl-k-dot"></span><span><b>${moveNo(m.i)} ${esc(m.san)}</b> ${m.kind}<small>${fmt(m.before)} → ${fmt(m.after)}${m.best ? ` · best was ${esc(m.best)}` : ""}</small></span></button></li>`).join("")}</ul>`
        : `<p class="pl-rv-tip"><i class="fas fa-star"></i> No mistakes found. A very clean game!</p>`}
      <p class="pl-rv-note">Quick review: Stockfish spends a fifth of a second on each position, so treat small differences as a guide.</p>`;
    ui.review.disabled = false;
    track("lab_play_review", { accuracy, blunders: count("blunder") });
  }
  function evalGraph(evals, sign) {
    const W = 320, H = 70, n = Math.max(1, evals.length - 1), y = (v) => H / 2 - (Math.max(-600, Math.min(600, v * sign)) / 600) * (H / 2 - 3);
    const pts = evals.map((v, i) => `${((i / n) * W).toFixed(1)},${y(v).toFixed(1)}`).join(" ");
    return `<svg class="pl-graph" viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" role="img" aria-label="How the evaluation changed during the game, from your side"><rect width="${W}" height="${H / 2}" fill="#eef2ff"/><rect y="${H / 2}" width="${W}" height="${H / 2}" fill="#f3f4f6"/><line x1="0" x2="${W}" y1="${H / 2}" y2="${H / 2}" stroke="#d1d5db"/><polyline points="${pts}" fill="none" stroke="#4f46e5" stroke-width="2" vector-effect="non-scaling-stroke"/></svg><p class="pl-graph-k"><span>Better for you ↑</span><span>↓ Better for the computer</span></p>`;
  }
  function showPly(ply, bestUci) {
    view = ply >= G.ucis.length ? null : ply;
    const g = new Chess(G.fen0); for (const u of G.ucis.slice(0, ply)) g.move({ from: u.slice(0, 2), to: u.slice(2, 4), promotion: u[4] });
    board.game.load(g.fen()); board.sync();
    if (bestUci) board.draw.show([{ from: bestUci.slice(0, 2), to: bestUci.slice(2, 4), c: "g" }, { from: G.ucis[ply].slice(0, 2), to: G.ucis[ply].slice(2, 4), c: "r" }]);
    renderMoves();
    if (view != null) setStatus(`Looking at move ${ply}. ${bestUci ? "Green: Stockfish's move. Red: the move played. " : ""}<button type="button" class="lab-link" id="pl-live">Back to the ${G.over ? "final" : "current"} position</button>`);
  }

  // ---- controls
  ui.levels.addEventListener("click", (e) => { const b = e.target.closest("[data-lv]"); if (!b) return; level = Number(b.dataset.lv); ls.set("cd-lab-play-level", level); renderLevels(); players(); });
  document.querySelector(".pl-colors").addEventListener("click", (e) => { const b = e.target.closest("[data-color]"); if (!b) return; color = b.dataset.color; renderColors(); board.orient(color === "b" ? "b" : "w"); players(); });
  ui.start.addEventListener("click", () => { startGame(null); board.reveal(); });
  ui.again.addEventListener("click", () => { ls.del(LS_KEY); showSetup(); });
  ui.review.addEventListener("click", review);
  ui.flip.addEventListener("click", () => { board.orient($("pl-board").orientation === "black" ? "w" : "b"); players(); });
  // Resigning takes two taps, so a slip of the finger cannot lose the game. It also works while the computer is thinking.
  function stopAsking() { asking = false; clearTimeout(ui.resign._t); ui.resign.innerHTML = '<i class="far fa-flag"></i>Resign'; ui.resign.classList.remove("is-asking"); }
  ui.resign.addEventListener("click", () => {
    if (!G || G.over) return;
    if (G.ucis.length < 2) { ls.del(LS_KEY); showSetup(); return; }
    if (!asking) { asking = true; ui.resign.innerHTML = '<i class="fas fa-flag"></i>Tap again to resign'; ui.resign.classList.add("is-asking"); ui.resign._t = setTimeout(stopAsking, 4000); return; }
    stopAsking(); token++; if (view != null) { view = null; sync(); renderMoves(); } finish("l", "You resigned");
  });
  ui.hint.addEventListener("click", async () => {
    if (!G || G.over || busy || view != null || board.game.turn() !== G.me) return;
    busy = true; ui.hint.disabled = true; G.hints++; save(); const t = token;
    try { const r = await bestMove(board.game.fen(), 900); if (t !== token) return; board.draw.show([{ from: r.move.slice(0, 2), to: r.move.slice(2, 4), c: "g" }]); setStatus(`Hint: try <b>${esc(uciToSan(board.game.fen(), r.move))}</b>. (A win with hints earns half points.)`); }
    catch (e) { setStatus("The hint couldn't load.", "bad"); }
    busy = false; ui.hint.disabled = false;
  });
  ui.back.addEventListener("click", () => {
    if (!G || G.over || busy || !G.ucis.length) return;
    token++; view = null;
    const startTurn = new Chess(G.fen0).turn();
    const turnAfter = (n) => (n % 2 === 0 ? startTurn : startTurn === "w" ? "b" : "w");
    G.ucis.pop(); while (G.ucis.length && turnAfter(G.ucis.length) !== G.me) G.ucis.pop();
    G.backs++; sync(); renderMoves(); save();
    if (board.game.turn() !== G.me) { const t = token; computerMove(t); } else setStatus("Move taken back. Your move.");
  });
  ui.moves.addEventListener("click", (e) => { const b = e.target.closest("button[data-ply]"); if (b && G) showPly(Number(b.dataset.ply)); });
  ui.rv.addEventListener("click", (e) => { const b = e.target.closest("[data-i]"); if (b) showPly(Number(b.dataset.i), b.dataset.best || null); });
  document.addEventListener("click", (e) => {
    if (e.target.id === "pl-live" && G) { view = null; sync(); renderMoves(); setStatus(G.over ? "Final position." : "Your move."); }
    if (e.target.id === "pl-retry" && G && !G.over && !busy) computerMove(token);
    if (e.target.id === "pl-clear-fen") { customFen = null; history.replaceState(null, "", location.pathname); color = "w"; showSetup(); }
  });
  document.addEventListener("keydown", (e) => {
    if (!G || /input|textarea|select/i.test(e.target.tagName)) return;
    const cur = view == null ? G.ucis.length : view;
    if (e.key === "ArrowLeft" && cur > 0) { e.preventDefault(); showPly(cur - 1); }
    if (e.key === "ArrowRight" && view != null) { e.preventDefault(); if (cur + 1 >= G.ucis.length) document.getElementById("pl-live")?.click(); else showPly(cur + 1); }
  });

  // Resume a saved game (unless this visit asks for a new position).
  let saved = null; try { saved = JSON.parse(ls.get(LS_KEY) || "null"); if (saved) { G = saved; rebuild(); G = null; } } catch (e) { saved = G = null; ls.del(LS_KEY); }   // a damaged saved game is dropped
  if (saved && !saved.over && !customFen && saved.ucis) { showSetup(); await startGame(saved); if (board.game.turn() === G.me) setStatus("Welcome back! Your game is where you left it. Your move."); }
  else showSetup();
}
