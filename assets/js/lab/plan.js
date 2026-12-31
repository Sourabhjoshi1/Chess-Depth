// ChessDepth Chess Lab - Find the plan (free, on /lab/positional/): a quiet position and three candidate moves;
// pick the best one and read why. Data: /assets/lab/plans.json (every answer checked by a strong engine).
// The page shell (sign-in bar, courses) is started by positional.js; this module only adds the trainer.
import { makeBoard, Chess } from "./board.js";
import { state } from "./lab-core.js";
import { esc } from "./shell.js";
import { getLocal, setLocal, memberPoints, track, shuffle, markFree } from "./free.js";

const $ = (id) => document.getElementById(id);
const SET = 5;   // a short set, then a summary
function setStatus(t, sub, kind) { $("fp-status").textContent = t; $("fp-sub").innerHTML = sub || ""; $("fp-status-box").className = "tt-status " + (kind || ""); }

(async function run() {
  if (!$("fp-board")) return;
  let data;
  try { data = await fetch("/assets/lab/plans.json").then((r) => r.json()); }
  catch (e) { setStatus("The positions couldn't load", "Please refresh the page.", "bad"); return; }
  const stats = getLocal("plan", { right: 0, tried: 0, seen: [] });
  const board = await makeBoard($("fp-board"), { onUserMove: () => false, canDrag: () => false });
  let queue = [], cur = null, inSet = 0, setRight = 0;

  function fill() {
    const seen = new Set(stats.seen || []);
    let fresh = data.positions.filter((p) => !seen.has(p.id));
    if (fresh.length < SET) { stats.seen = []; fresh = data.positions.slice(); }
    queue = shuffle(fresh);
  }
  function score() { $("fp-score").textContent = stats.tried ? `All time: ${stats.right} of ${stats.tried} right. ${data.positions.length} positions in the collection.` : `${data.positions.length} positions, each checked with a strong engine.`; }
  function show() {
    if (!queue.length) fill();
    cur = queue.shift(); inSet++;
    stats.seen = (stats.seen || []).concat(cur.id).slice(-200); setLocal("plan", stats);
    board.load(cur.fen); const me = board.game.turn(); board.orient(me); board.draw.clear();
    setStatus(`Position ${inSet} of ${SET}: ${me === "w" ? "White" : "Black"} to move`, "Which move would you play?", "");
    $("fp-why").classList.add("hidden"); $("fp-why").innerHTML = ""; $("fp-next").classList.add("hidden");
    $("fp-opts").innerHTML = shuffle(cur.options.slice()).map((o) => `<button type="button" class="fp-opt" data-u="${esc(o.uci)}"><b>${esc(o.san)}</b></button>`).join("");
  }
  function lineText(fen, ucis) {
    const g = new Chess(fen), out = [];
    for (const u of ucis) {
      const n = g.moveNumber(), w = g.turn() === "w";
      const m = g.move({ from: u.slice(0, 2), to: u.slice(2, 4), promotion: u[4] }); if (!m) break;
      out.push((w ? n + "." : out.length ? "" : n + "...") + m.san);
    }
    return out.join(" ");
  }
  function answer(uci) {
    const pick = cur.options.find((o) => o.uci === uci), best = cur.options.find((o) => o.best);
    if (!pick || $("fp-opts").dataset.done === cur.id) return;
    $("fp-opts").dataset.done = cur.id;
    const ok = pick.best; stats.tried++; if (ok) { stats.right++; setRight++; } setLocal("plan", stats);
    $("fp-opts").querySelectorAll("button").forEach((b) => {
      const o = cur.options.find((x) => x.uci === b.dataset.u); b.disabled = true;
      b.classList.add(o.best ? "is-best" : b.dataset.u === uci ? "is-wrong" : "is-other");
    });
    board.draw.show([{ from: best.uci.slice(0, 2), to: best.uci.slice(2, 4), c: "g" }].concat(ok ? [] : [{ from: uci.slice(0, 2), to: uci.slice(2, 4), c: "r" }]));
    setStatus(ok ? `Yes, ${best.san} is the best move.` : `${best.san} is better.`, ok ? "" : `You chose ${esc(pick.san)}. Here is why it is weaker.`, ok ? "ok" : "bad");
    const others = cur.options.filter((o) => !o.best);
    $("fp-why").innerHTML = `<p class="fp-idea"><span class="fp-tag">${esc(cur.theme)}</span> ${esc(best.why)}</p>
      ${others.map((o) => `<p class="fp-not"><b>${esc(o.san)}?</b> ${esc(o.why)}</p>`).join("")}
      ${cur.line && cur.line.length ? `<p class="fp-line"><b>A good continuation:</b> ${esc(lineText(cur.fen, cur.line))}</p>` : ""}
      <p class="fp-links"><a href="/lab/board/?fen=${encodeURIComponent(cur.fen)}" target="_blank" rel="noopener"><i class="fas fa-microscope"></i> Analyse this position</a></p>`;
    $("fp-why").classList.remove("hidden");
    const last = inSet >= SET;
    $("fp-next").innerHTML = last ? `See your result <i class="fas fa-arrow-right"></i>` : `Next position <i class="fas fa-arrow-right"></i>`;
    $("fp-next").classList.remove("hidden"); score();
    track("lab_plan_answer", { id: cur.id, correct: ok });
  }
  function summary() {
    const r = memberPoints(state(), true, setRight * 3, `Find the plan: ${setRight} of ${SET}`);
    markFree("plan");
    setStatus(`Set complete: ${setRight} of ${SET}`, (setRight >= 4 ? "Strong positional sense." : setRight >= 2 ? "Good. The courses below explain each idea step by step." : "Positional chess takes practice. Start with Stage 1 of the courses below.") + (r && r.added ? ` +${r.added} Lab points.` : ""), setRight >= 3 ? "ok" : "");
    $("fp-opts").innerHTML = ""; $("fp-why").classList.add("hidden"); board.draw.clear();
    $("fp-next").innerHTML = `<i class="fas fa-redo"></i>Five more`; $("fp-next").classList.remove("hidden");
    track("lab_plan_set", { right: setRight });
    inSet = 0; setRight = 0; cur = null;
  }
  $("fp-opts").addEventListener("click", (e) => { const b = e.target.closest("button[data-u]"); if (b && cur) answer(b.dataset.u); });
  $("fp-next").addEventListener("click", () => { if (cur && inSet >= SET) summary(); else show(); });
  fill(); score(); show();
})();
