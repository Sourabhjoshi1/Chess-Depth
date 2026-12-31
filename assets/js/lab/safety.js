// ChessDepth Chess Lab - Blunder check (free): a real player's losing move is shown; find the opponent's best reply,
// then choose a safe move instead. Data: /assets/lab/blunders.json (Lichess puzzles, safe moves checked by engine).
import { startLabPage, esc } from "./shell.js";
import { makeBoard, uciToSan, Chess } from "./board.js";
import { getLocal, setLocal, memberPoints, track, BANDS, bandFor, shuffle, wait, markFree } from "./free.js";

const ROUND = 10;
let started = false, ST = null, PROG = null;
startLabPage({ publicPage: (st, prog) => { ST = st; PROG = prog; if (!started) { started = true; run().catch((e) => { console.error(e); setStatus("The positions couldn't load", "Check your internet connection, then refresh the page.", "bad"); }); } } });

const $ = (id) => document.getElementById(id);
function setStatus(t, sub, kind) { $("bc-status").textContent = t; $("bc-sub").innerHTML = sub || ""; $("bc-status-box").className = "tt-status " + (kind || ""); }

async function run() {
  const data = await fetch("/assets/lab/blunders.json").then((r) => r.json());
  const stats = getLocal("blunder", { found: 0, safe: 0, seen: [], band: "" });
  let band = stats.band || (PROG && PROG.puzzle ? bandFor(PROG.puzzle.rating) : "beginner");
  let queue = [], cur = null, stage = 0, busy = false, round = { n: 0, pts: 0, max: 0 }, gotReply = false;
  const board = await makeBoard($("bc-board"), { onUserMove, canDrag: () => !busy && cur && (stage === 1 || stage === 2) });

  $("bc-levels").innerHTML = BANDS.map((b) => `<button type="button" class="op-mode${b.id === band ? " is-active" : ""}" data-b="${b.id}">${esc(b.name)}<small>${esc(b.note)}</small></button>`).join("");
  $("bc-levels").addEventListener("click", (e) => {
    const b = e.target.closest("button[data-b]"); if (!b || busy) return;
    band = b.dataset.b; stats.band = band; setLocal("blunder", stats);
    $("bc-levels").querySelectorAll("button").forEach((x) => x.classList.toggle("is-active", x === b));
    newRound();
  });
  function pool() {
    const B = BANDS.find((b) => b.id === band), seen = new Set(stats.seen || []);
    let list = data.positions.filter((p) => p.rating >= B.min && p.rating <= B.max);
    const fresh = list.filter((p) => !seen.has(p.id));
    if (fresh.length < ROUND) { stats.seen = (stats.seen || []).filter((id) => !list.some((p) => p.id === id)); return shuffle(list.slice()); }
    return shuffle(fresh);
  }
  function renderScore() { $("bc-round").textContent = `${round.pts}/${round.max}`; $("bc-total").textContent = stats.found; }
  function step(n) { $("bc-s1").className = n === 1 ? "is-now" : n > 1 ? "is-done" : ""; $("bc-s2").className = n === 2 ? "is-now" : n > 2 ? "is-done" : ""; }
  function newRound() { queue = pool().slice(0, ROUND); round = { n: 0, pts: 0, max: 0 }; renderScore(); next(); }

  async function next() {
    $("bc-next").classList.add("hidden"); $("bc-show").classList.remove("hidden");
    if (!queue.length) return endRound();
    cur = queue.shift(); round.n++; round.max += 2; gotReply = false; renderScore();
    stats.seen = (stats.seen || []).concat(cur.id).slice(-400); setLocal("blunder", stats);
    busy = true; board.load(cur.fen); const me = board.game.turn(); board.orient(me); board.reveal();
    const san = uciToSan(cur.fen, cur.cand);
    setStatus(`Position ${round.n} of ${ROUND}: you want to play ${san}`, `You are ${me === "w" ? "White" : "Black"}. Before you play it, check: what would your opponent reply?`, "");
    step(1);
    board.draw.show([{ from: cur.cand.slice(0, 2), to: cur.cand.slice(2, 4), c: "y" }]);
    const mine = cur; await wait(1100); if (cur !== mine) return;
    board.draw.clear(); board.play(cur.cand); stage = 1; busy = false;
    setStatus(`You played ${san}. Now be your opponent.`, "Play the reply that hurts you most.", "");
    track("lab_blunder_start", { band, rating: cur.rating });
  }
  function isMate(fen, mv) { const g = new Chess(fen); const m = g.move({ from: mv.from, to: mv.to, promotion: mv.promotion }); return !!(m && g.isCheckmate()); }

  function onUserMove(mv) {
    if (busy || !cur) return false;
    if (stage === 1) {
      const fen = board.game.fen(), ok = mv.uci === cur.punish || (cur.line.length === 1 && isMate(fen, mv));
      if (ok) {
        board.game.move({ from: mv.from, to: mv.to, promotion: mv.promotion });
        gotReply = true; round.pts++; stats.found++; setLocal("blunder", stats); renderScore();
        setStatus("Yes, that's the reply.", `${esc(mv.san)} is why ${esc(uciToSan(cur.fen, cur.cand))} was a mistake.${follow(fen)}`, "ok");
        busy = true; { const p = cur; setTimeout(() => { if (cur === p) toStage2(); }, 2200); }
        return true;
      }
      busy = true;
      setStatus("Not the strongest reply.", `Your opponent would play <b>${esc(uciToSan(fen, cur.punish))}</b>.${follow(fen)}`, "bad");
      { const p = cur; setTimeout(() => { if (cur !== p) return; board.play(p.punish); setTimeout(() => { if (cur === p) toStage2(); }, 2200); }, 600); }
      return false;
    }
    if (stage === 2) {
      const ok = cur.safe.includes(mv.uci) || isMate(cur.fen, mv);
      busy = true; stage = 3; step(3);
      const best = uciToSan(cur.fen, cur.best);
      if (ok) { board.game.move({ from: mv.from, to: mv.to, promotion: mv.promotion }); round.pts++; stats.safe++; setLocal("blunder", stats); renderScore(); setStatus(`${esc(mv.san)} is safe.`, mv.uci === cur.best ? "That is also the computer's first choice." : `The computer's first choice here was ${esc(best)}.`, "ok"); }
      else if (mv.uci === cur.cand) setStatus(`That's the move that loses.`, `${esc(mv.san)} is the move from before. A safe move here is <b>${esc(best)}</b>.`, "bad");
      else setStatus(`${esc(mv.san)} isn't safe either.`, `It also loses something. A safe move here is <b>${esc(best)}</b>.`, "bad");
      if (!ok) { const p = cur; setTimeout(() => { if (cur !== p) return; board.load(p.fen); board.play(p.best); }, 700); }
      done(); return ok;
    }
    return false;
  }
  function follow(fen) {
    if (cur.line.length < 2) return "";
    const g = new Chess(fen), sans = [];
    for (const u of cur.line) { const m = g.move({ from: u.slice(0, 2), to: u.slice(2, 4), promotion: u[4] }); if (!m) break; sans.push(m.san); }
    return sans.length > 1 ? ` The line goes ${esc(sans.join(" "))}.` : "";
  }
  function toStage2() {
    if (!cur) return;
    board.load(cur.fen); board.orient(board.game.turn()); stage = 2; busy = false; step(2);
    setStatus("Now choose a safe move.", `Not ${esc(uciToSan(cur.fen, cur.cand))}. Find a move that keeps your pieces protected.`, "");
  }
  function done() {
    $("bc-show").classList.add("hidden"); $("bc-next").classList.remove("hidden"); $("bc-next").focus({ preventScroll: true });
    busy = false; if (round.n >= ROUND && !queue.length) $("bc-next").innerHTML = `See your result <i class="fas fa-arrow-right"></i>`;
  }
  function endRound() {
    cur = null; stage = 0; step(0);
    const pts = round.pts, r = memberPoints(ST, PROG, pts, `Blunder check: ${pts} of ${round.max}`);
    markFree("blunder"); track("lab_blunder_round", { band, score: pts });
    const msg = pts >= 18 ? "Excellent. You think like a careful player." : pts >= 12 ? "Good. Keep doing the check before every move in your games." : "Every miss here is a game saved later. Try another round.";
    setStatus(`Round complete: ${pts} of ${round.max}`, `${msg}${r && r.added ? ` +${r.added} Lab points.` : ""}`, pts >= 12 ? "ok" : "");
    $("bc-show").classList.add("hidden"); $("bc-next").classList.remove("hidden"); $("bc-next").innerHTML = `<i class="fas fa-redo"></i>New round`;
  }
  $("bc-next").addEventListener("click", () => { if (!cur && stage === 0) newRound(); else next(); });
  $("bc-show").addEventListener("click", () => {
    if (busy || !cur) return;
    if (stage === 1) { busy = true; const fen = board.game.fen(); setStatus("Here is the reply.", `<b>${esc(uciToSan(fen, cur.punish))}</b>.${follow(fen)}`, "bad"); board.play(cur.punish); const p = cur; setTimeout(() => { if (cur === p) toStage2(); }, 2400); }
    else if (stage === 2) { stage = 3; step(3); board.play(cur.best); setStatus(`A safe move: ${esc(uciToSan(cur.fen, cur.best))}`, "Keep the check in mind for your next move.", ""); done(); }
  });
  document.addEventListener("keydown", (e) => { if (e.key.toLowerCase() === "n" && !/INPUT|SELECT|TEXTAREA/.test(document.activeElement.tagName) && !$("bc-next").classList.contains("hidden")) $("bc-next").click(); });
  newRound();
}
