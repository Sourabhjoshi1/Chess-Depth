// ChessDepth Chess Lab - Endgame trainer: win or hold the key endgames.
// With 7 pieces or fewer, the Lichess endgame tablebase plays the other side perfectly and judges every move;
// otherwise Stockfish plays. "Endless practice" serves random positions that the tablebase has checked.
import { startLabPage, toast, esc } from "./shell.js";
import { award, saveProgress, track } from "./lab-core.js";
import { makeBoard, uciToSan, Chess } from "./board.js";
import { bestMove, loadEngine, newGame } from "./engine.js";

startLabPage({ toolName: "the Endgame trainer", ready: run });

const GOALS = {
  mate: (l) => `Goal: checkmate within ${l.limit} of your moves.`,
  promote: (l) => `Goal: promote your pawn and keep the new queen, within ${l.limit} moves.`,
  capture: (l) => `Goal: win all the enemy pieces and pawns, keeping yours, within ${l.limit} moves.`,
  draw: (l) => `Goal: hold the draw. Stop the pawn, or survive ${l.limit} moves.`,
  hold: (l) => `Goal: hold the draw for ${l.limit} moves without letting the pawn through.`,
};
const WINNING = (g) => g === "mate" || g === "promote" || g === "capture";

// ---------- Lichess tablebase (positions with up to 7 pieces) ----------
const TB = new Map();
const pieceCount = (fen) => (fen.split(" ")[0].match(/[a-z]/gi) || []).length;
async function probe(fen) {
  if (pieceCount(fen) > 7) return null;
  const key = fen.split(" ").slice(0, 4).join(" ");
  if (TB.has(key)) return TB.get(key);
  try {
    const ctl = new AbortController(); const t = setTimeout(() => ctl.abort(), 3500);
    const r = await fetch("https://tablebase.lichess.ovh/standard?fen=" + encodeURIComponent(fen), { signal: ctl.signal });
    clearTimeout(t); if (!r.ok) return null;
    const txt = await r.text(); if (txt[0] !== "{") { TB.set(key, { illegal: true }); return { illegal: true }; }
    const j = JSON.parse(txt); TB.set(key, j); return j;
  } catch (e) { return null; }
}
const isWin = (c) => c === "win" || c === "maybe-win";
const isLoss = (c) => c === "loss" || c === "maybe-loss";

// ---------- random positions for Endless practice ----------
const SQ = [...Array(64).keys()].map((i) => "abcdefgh"[i % 8] + (8 - Math.floor(i / 8)));
const light = (sq) => ("abcdefgh".indexOf(sq[0]) + Number(sq[1])) % 2 === 1;
function randomFen(gen) {
  for (let tries = 0; tries < 400; tries++) {
    const used = new Set(), place = {};
    const pick = (ok) => { for (let k = 0; k < 60; k++) { const s = SQ[Math.floor(Math.random() * 64)]; if (!used.has(s) && (!ok || ok(s))) { used.add(s); return s; } } return null; };
    const wk = pick(), bk = pick((s) => Math.abs(s.charCodeAt(0) - wk.charCodeAt(0)) > 1 || Math.abs(s[1] - wk[1]) > 1);
    if (!bk) continue; place[wk] = "K"; place[bk] = "k";
    let ok = true, bishopColor = null;
    const add = (pieces, white) => {
      for (const p of pieces) {
        let s;
        if (p === "P") {
          const ranks = white ? (gen.advanced ? [5, 6, 7] : [2, 3, 4, 5, 6]) : (gen.advanced ? [2, 3, 4] : [2, 3, 4, 5, 6, 7]);
          s = pick((q) => ranks.includes(Number(q[1])));
        } else if (p === "B") { s = pick((q) => bishopColor === null || light(q) !== bishopColor); if (s) bishopColor = light(s); }
        else s = pick();
        if (!s) { ok = false; return; }
        place[s] = white ? p : p.toLowerCase();
      }
    };
    add(gen.w || "", true); add(gen.b || "", false); if (!ok) continue;
    const rows = []; for (let r = 8; r >= 1; r--) { let row = "", e = 0; for (const f of "abcdefgh") { const p = place[f + r]; if (p) { if (e) row += e; e = 0; row += p; } else e++; } if (e) row += e; rows.push(row); }
    const fen = `${rows.join("/")} ${gen.stm || "w"} - - 0 1`;
    try { const g = new Chess(fen); if (g.isGameOver() || g.isCheck()) continue; return fen; } catch (e) { continue; }
  }
  return null;
}
async function practiceFen(l) {
  const gen = l.gen, user = gen.user || "w", want = gen.want || "win";
  for (let i = 0; i < 25; i++) {
    const fen = randomFen(gen); if (!fen) continue;
    const t = await probe(fen); if (!t) return { fen, checked: false };
    if (t.illegal) continue;
    const userToMove = fen.split(" ")[1] === user;
    const cat = userToMove ? t.category : ({ win: "loss", loss: "win", "maybe-win": "maybe-loss", "maybe-loss": "maybe-win" }[t.category] || t.category);
    if (want === "win" ? !isWin(cat) : !(cat === "draw")) continue;
    if (want === "win" && gen.min && Math.abs(t.dtm || 0) < gen.min) continue;
    if (gen.tricky && !(t.moves || []).some((m) => isWin(m.category))) continue;     // only positions where a wrong move loses
    return { fen, checked: true, tb: t };
  }
  return null;
}

async function run(st, prog) {
  const $ = (id) => document.getElementById(id);
  const data = await fetch("/assets/lab/endgames.json" + (new URL(import.meta.url).search || "?v=2")).then((r) => r.json());
  const lessons = data.lessons, E = prog.endgames;
  prog.egPractice = prog.egPractice || {}; const P = prog.egPractice;
  const ui = { list: $("eg-list"), title: $("eg-title"), intro: $("eg-intro"), positions: $("eg-positions"), goal: $("eg-goal"), status: $("eg-status"), hint: $("eg-hint"), back: $("eg-back"), restart: $("eg-restart"), next: $("eg-next"), tips: $("eg-tips"), judge: $("eg-judge"), sum: $("eg-summary") };
  let L = null, pi = 0, me = "w", moves = 0, helps = 0, over = false, busy = false, badEvals = 0, token = 0, practice = false, par = null, startFen = null;
  const board = await makeBoard($("eg-board"), { onUserMove, canDrag: () => L && !over && !busy && board.game.turn() === me, continueHere: () => !!L && over });
  loadEngine().catch(() => {});

  const rec = (id) => (E[id] = E[id] || { stars: {} });
  const starsOf = (l) => { const r = E[l.id]; return r && r.stars ? l.pos.map((_, i) => r.stars[i] || 0) : l.pos.map(() => 0); };
  const starStr = (n) => "★".repeat(n) + "☆".repeat(3 - n);
  function summary() {
    const all = lessons.flatMap((l) => starsOf(l)), done = all.filter(Boolean).length, stars = all.reduce((a, b) => a + b, 0);
    const prac = Object.values(P).reduce((a, b) => a + b, 0);
    ui.sum.innerHTML = `<b>${done}</b> of ${all.length} positions · <b>${stars}</b> of ${all.length * 3} stars${prac ? ` · <b>${prac}</b> practice wins` : ""}<span class="eg-bar"><span style="width:${Math.round(100 * done / all.length)}%"></span></span>`;
  }
  function renderList() {
    const chapters = data.chapters || [""];
    ui.list.innerHTML = chapters.map((ch) => {
      const ls = lessons.filter((l) => (l.chapter || "") === ch); if (!ls.length) return "";
      return (ch ? `<p class="eg-chapter">${esc(ch)}</p>` : "") + ls.map((l) => {
        const s = starsOf(l), done = s.filter(Boolean).length, all3 = s.every((x) => x === 3);
        return `<button type="button" class="op-item${L && L.id === l.id ? " is-active" : ""}" data-id="${l.id}"><span class="op-item-name">${esc(l.name)}</span><span class="op-item-meta">${esc(l.level)} · ${done ? `<span class="op-badge op-learned">${all3 ? "★ " : ""}${done}/${l.pos.length} done</span>` : `<span class="op-badge">New</span>`}${l.gen ? ` · <i class="fas fa-infinity" title="Endless practice"></i>` : ""}</span></button>`;
      }).join("");
    }).join("");
    summary();
  }
  function renderPositions() {
    const s = starsOf(L);
    ui.positions.innerHTML = L.pos.map((_, i) => `<button type="button" class="op-mode${!practice && i === pi ? " is-active" : ""}" data-pi="${i}">Position ${i + 1} <span class="eg-stars" aria-label="${s[i]} stars">${starStr(s[i])}</span></button>`).join("") +
      (L.gen ? `<button type="button" class="op-mode eg-practice${practice ? " is-active" : ""}" data-practice="1"><i class="fas fa-infinity"></i> Endless practice${P[L.id] ? ` <span class="eg-stars">${P[L.id]} won</span>` : ""}</button>` : "");
  }
  function setStatus(html, kind) { ui.status.className = "op-status " + (kind || ""); ui.status.innerHTML = html; }
  function counter() { return `Your moves: <b>${moves}</b> / ${L.limit}${par ? ` · perfect play: ${par}` : ""}`; }
  function sideFor(l, fen) {
    if (practice && l.gen) return l.gen.user || "w";
    if (l.side) return l.side;
    const g = new Chess(fen), pieces = (c) => g.board().flat().filter((p) => p && p.color === c).length;
    return WINNING(l.goal) ? (pieces("w") >= pieces("b") ? "w" : "b") : (pieces("w") <= pieces("b") ? "w" : "b");
  }

  async function open(l, i = 0, prac = false) {
    L = l; pi = i; practice = prac; token++; const t = token;
    over = false; busy = false; moves = 0; helps = 0; badEvals = 0; par = null;
    ui.title.textContent = l.name; ui.intro.textContent = l.intro; ui.goal.textContent = GOALS[l.goal](l);
    ui.tips.innerHTML = l.tips.map((x) => `<li>${esc(x)}</li>`).join("");
    ui.next.classList.add("hidden"); ui.hint.disabled = false; ui.back.disabled = false;
    renderList(); renderPositions();
    let fen = l.pos[i];
    if (prac) {
      busy = true; setStatus(`<i class="fas fa-circle-notch fa-spin"></i> Finding a new position…`);
      const p = await practiceFen(l); if (t !== token) return;
      if (!p) { busy = false; setStatus("Couldn't find a checked position right now. Try again in a moment, or play the numbered positions.", "bad"); return; }
      fen = p.fen; busy = false;
    }
    startFen = fen; board.load(fen);
    const startTurn = board.game.turn(); me = sideFor(l, fen);
    board.orient(me); newGame();
    setStatus(`${me === "w" ? "White" : "Black"} is you. ${startTurn === me ? "Your move." : "The computer moves first…"} · ${counter()}`);
    const tb = await probe(fen); if (t !== token) return;
    ui.judge.innerHTML = tb && !tb.illegal ? `<i class="fas fa-check-circle"></i> Perfect referee: the Lichess endgame tablebase plays the other side and checks every move.` : `<i class="fas fa-microchip"></i> Stockfish plays the other side.`;
    if (tb && !tb.illegal && l.goal === "mate" && tb.dtm) { const plies = Math.abs(tb.dtm); par = startTurn === me ? Math.ceil(plies / 2) : Math.floor(plies / 2); }
    setStatus(`${me === "w" ? "White" : "Black"} is you. ${startTurn === me ? "Your move." : "The computer moves first…"} · ${counter()}`);
    if (startTurn !== me) await engineMove(t);
  }

  function onUserMove(mv) {
    if (!L || over || busy || board.game.turn() !== me) return false;
    board.game.move({ from: mv.from, to: mv.to, promotion: mv.promotion }); moves++;
    board.draw.clear();
    if (check(true)) return true;
    busy = true; const t = token;
    setTimeout(() => afterMine(t), 60);
    return true;
  }
  // After the player's move: ask the tablebase whether the result has changed, then let the other side reply.
  async function afterMine(t) {
    const tb = await probe(board.game.fen()); if (t !== token || over) return;
    if (tb && !tb.illegal && tb.category) {
      const engineCat = tb.category;                       // from the computer's side (it is to move)
      if (WINNING(L.goal) && !isLoss(engineCat)) { busy = false; lose("That move lets the win slip: with best play the position is now a draw. Take back and find a better move."); return; }
      if (!WINNING(L.goal) && isWin(engineCat)) { busy = false; lose("That move loses: with best play the computer now wins. Take back and look for a safer move."); return; }
    }
    await engineMove(t, tb);
  }
  async function engineMove(t, known) {
    busy = true; setStatus(`Thinking… · ${counter()}`);
    let move = null, forEngine = null;
    const tb = known || await probe(board.game.fen()); if (t !== token || over) return;
    if (tb && !tb.illegal && tb.moves && tb.moves.length) { move = tb.moves[0].uci; await new Promise((r) => setTimeout(r, 350)); }
    else {
      let res; try { res = await bestMove(board.game.fen(), 450); } catch (e) { setStatus("The computer couldn't start on this device. Try another browser.", "bad"); busy = false; return; }
      if (t !== token || over) return;
      move = res.move && res.move !== "(none)" ? res.move : null;
      const sc = res.score || {}; forEngine = sc.mate != null ? (sc.mate > 0 ? 10000 : -10000) : (sc.cp || 0);
    }
    if (t !== token || over) return;
    if (!move) { busy = false; check(false); return; }
    board.play(move);
    busy = false;
    if (check(false, forEngine)) return;
    setStatus(`Your move · ${counter()}`);
  }
  const has = (color, type) => board.game.board().flat().some((p) => p && p.color === color && p.type === type);
  const onlyKing = (color) => board.game.board().flat().filter((p) => p && p.color === color).length === 1;
  // Returns true when the exercise is over.
  function check(afterMy, engineScore) {
    const g = board.game, opp = me === "w" ? "b" : "w";
    if (g.isCheckmate()) return g.turn() === opp ? win("Checkmate!") : lose("You were checkmated.");
    const drawn = g.isStalemate() ? "Stalemate" : g.isInsufficientMaterial() ? "Not enough material to mate" : g.isThreefoldRepetition() ? "Draw by repetition" : g.isDraw() ? "Draw" : null;
    if (WINNING(L.goal)) {
      if (drawn) return lose(`${drawn}: the win has slipped away.`);
      if (L.goal === "promote" && !afterMy && has(me, "q")) return win("Your pawn has become a queen, and it's safe.");
      if (L.goal === "promote" && !has(me, "p") && !has(me, "q")) return lose("Your pawn is gone.");
      if (L.goal === "capture" && !afterMy && onlyKing(opp) && !onlyKing(me)) return win("You've won everything, and kept your piece.");
      if (L.goal === "capture" && onlyKing(me)) return lose("You've lost your piece.");
      if (engineScore != null && L.goal === "promote") { badEvals = engineScore > -150 ? badEvals + 1 : 0; if (badEvals >= 2) return lose("The position is no longer winning."); }
      if (moves >= L.limit && afterMy) return lose(`You used all ${L.limit} moves.`);
    } else {
      if (drawn) return win(`${drawn}. Well defended!`);
      if (afterMy && has(opp, "q") && !has(me, "q")) return lose("The pawn promoted and the queen is safe.");
      if (engineScore != null) { badEvals = engineScore >= 700 ? badEvals + 1 : 0; if (badEvals >= 2) return lose("The computer has found a winning plan: the draw is gone."); }
      if (moves >= L.limit && afterMy) return win(`You held for ${L.limit} moves.`);
    }
    return false;
  }
  function finishCommon() { over = true; ui.hint.disabled = true; ui.back.disabled = false; }
  function win(why) {
    finishCommon(); ui.back.disabled = true;
    const slow = par && moves > Math.max(par + 4, Math.ceil(par * 1.5));
    const stars = helps === 0 && !slow ? 3 : helps <= 2 ? 2 : 1;
    const parTxt = par ? ` Perfect play needed ${par} move${par === 1 ? "" : "s"}; you took ${moves}.` : "";
    if (practice) {
      P[L.id] = (P[L.id] || 0) + 1;
      const res = award(helps ? 3 : 6, `Endgame practice: ${L.name}`);
      setStatus(`<b>${esc(why)}</b>${parTxt} · +${res.added} points`, "ok");
      ui.next.classList.remove("hidden"); ui.next.innerHTML = `New random position <i class="fas fa-random"></i>`;
      renderList(); renderPositions(); track("lab_endgame", { lesson: L.id, pos: "practice", result: "win" });
      return true;
    }
    const r = rec(L.id), before = r.stars[pi] || 0;
    let pts = before ? 5 : 25; if (stars === 3 && before < 3) pts += 15;
    r.stars[pi] = Math.max(before, stars); r.last = Date.now();
    const res = award(pts, `Endgame: ${L.name} (${pi + 1})`);
    setStatus(`<b>${esc(why)}</b> ${starStr(stars)}${parTxt}${slow && helps === 0 ? " Mate a little faster for three stars." : ""} · +${res.added} points`, "ok");
    toast(`<b>${starStr(stars)}</b> ${esc(L.name)}, position ${pi + 1}`);
    if (pi + 1 < L.pos.length) { ui.next.classList.remove("hidden"); ui.next.innerHTML = `Next position <i class="fas fa-arrow-right"></i>`; }
    else if (L.gen) { ui.next.classList.remove("hidden"); ui.next.innerHTML = `Endless practice <i class="fas fa-infinity"></i>`; }
    else { const nl = lessons[lessons.indexOf(L) + 1]; if (nl) { ui.next.classList.remove("hidden"); ui.next.innerHTML = `Next: ${esc(nl.name)} <i class="fas fa-arrow-right"></i>`; } }
    renderList(); renderPositions(); track("lab_endgame", { lesson: L.id, pos: pi, result: "win", stars });
    return true;
  }
  function lose(why) {
    finishCommon(); saveProgress();
    setStatus(`<b>${esc(why)}</b> ${/Take back/.test(why) ? "" : "Take back a move or restart and try again."}`, "bad");
    track("lab_endgame", { lesson: L.id, pos: practice ? "practice" : pi, result: "fail" });
    return true;
  }
  ui.hint.addEventListener("click", async () => {
    if (!L || over || busy || board.game.turn() !== me) return;
    helps++; busy = true; const t = token; ui.hint.disabled = true;
    try {
      const tb = await probe(board.game.fen());
      let mv = tb && !tb.illegal && tb.moves && tb.moves.length ? tb.moves[0].uci : null;
      if (!mv) { const r = await bestMove(board.game.fen(), 900); mv = r.move; }
      if (t !== token) return;
      board.draw.show([{ from: mv.slice(0, 2), to: mv.slice(2, 4), c: "g" }]);
      setStatus(`Hint: <b>${esc(uciToSan(board.game.fen(), mv))}</b> · ${counter()}`);
    } catch (e) { setStatus("The hint couldn't load.", "bad"); }
    busy = false; ui.hint.disabled = false;
  });
  ui.back.addEventListener("click", () => {
    if (!L || busy) return;
    const g = board.game; if (!g.history().length) return;
    // Undo to the last position where it was your move.
    g.undo(); if (g.turn() !== me && g.history().length) g.undo();
    if (g.turn() !== me) { if (practice) { board.load(startFen); over = false; moves = 0; helps++; ui.hint.disabled = false; return; } open(L, pi); return; }
    helps++; moves = Math.max(0, moves - 1); over = false; badEvals = 0; ui.hint.disabled = false; ui.next.classList.add("hidden");
    board.sync(); setStatus(`Taken back. Your move · ${counter()}`);
  });
  ui.restart.addEventListener("click", () => {
    if (!L) return;
    if (practice) { token++; over = false; busy = false; moves = 0; helps = 0; board.load(startFen); ui.hint.disabled = false; ui.next.classList.add("hidden"); setStatus(`Restarted. ${board.game.turn() === me ? "Your move." : ""} · ${counter()}`); if (board.game.turn() !== me) engineMove(token); return; }
    open(L, pi);
  });
  ui.next.addEventListener("click", () => {
    board.reveal();
    if (practice) { open(L, 0, true); return; }
    if (pi + 1 < L.pos.length) open(L, pi + 1);
    else if (L.gen) open(L, 0, true);
    else { const nl = lessons[lessons.indexOf(L) + 1]; if (nl) open(nl, 0); }
  });
  ui.positions.addEventListener("click", (e) => {
    const b = e.target.closest("[data-pi],[data-practice]"); if (!b) return;
    if (b.dataset.practice) open(L, 0, true); else open(L, Number(b.dataset.pi));
  });
  ui.list.addEventListener("click", (e) => { const b = e.target.closest("[data-id]"); if (b) { open(lessons.find((l) => l.id === b.dataset.id), 0); if (matchMedia("(max-width: 759px)").matches) ui.title.scrollIntoView({ behavior: "smooth", block: "start" }); history.replaceState(null, "", "#" + b.dataset.id); } });
  renderList();
  const fromHash = lessons.find((l) => l.id === decodeURIComponent(location.hash.slice(1)));
  const firstNew = lessons.find((l) => starsOf(l).some((s) => !s));
  open(fromHash || firstNew || lessons[0], fromHash ? 0 : Math.max(0, starsOf(firstNew || lessons[0]).findIndex((s) => !s)));
}
