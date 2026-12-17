// ChessDepth Chess Lab - a small editable board for setting up a position (used in Studies dialogs).
// Drag pieces from the trays onto the board, drag them around or off the board to remove them.
// mountEditor(container, fen, onChange) -> { fen(), problem() }
import { Chess } from "./board.js";

const START = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1";
const CASTLE = { K: ["e1", "wK", "h1", "wR"], Q: ["e1", "wK", "a1", "wR"], k: ["e8", "bK", "h8", "bR"], q: ["e8", "bK", "a8", "bR"] };

export async function mountEditor(box, fen, onChange) {
  box.innerHTML = `
    <div class="pe-wrap"><chess-board class="pe-board" draggable-pieces spare-pieces drop-off-board="trash"></chess-board></div>
    <div class="pe-row">
      <div class="pe-turn" role="group" aria-label="Side to move"><button type="button" data-t="w">White to move</button><button type="button" data-t="b">Black to move</button></div>
      <div class="pe-acts">
        <button type="button" data-a="start" title="Starting position"><i class="fas fa-chess"></i> Start</button>
        <button type="button" data-a="clear" title="Clear the board"><i class="fas fa-trash-alt"></i> Clear</button>
        <button type="button" data-a="flip" title="Flip the board"><i class="fas fa-sync-alt"></i></button>
      </div>
    </div>
    <p class="pe-tip">Drag pieces from above and below the board. Drag a piece off the board to remove it.</p>
    <p class="pe-issue" role="status"></p>`;
  const el = box.querySelector("chess-board"), issue = box.querySelector(".pe-issue");
  await customElements.whenDefined("chess-board");
  let turn = "w", castleWanted = "KQkq";

  function current() {
    const pos = el.position || {};
    let c = "";
    for (const k of "KQkq") { const [ks, kp, rs, rp] = CASTLE[k]; if (castleWanted.includes(k) && pos[ks] === kp && pos[rs] === rp) c += k; }
    return `${el.fen ? el.fen() : "8/8/8/8/8/8/8/8"} ${turn} ${c || "-"} - 0 1`;
  }
  function problem() {
    const pos = el.position || {}, f = current();
    const n = (p) => Object.values(pos).filter((x) => x === p).length;
    if (n("wK") !== 1 || n("bK") !== 1) return "The position needs exactly one white king and one black king.";
    if (Object.entries(pos).some(([sq, p]) => p[1] === "P" && (sq[1] === "1" || sq[1] === "8"))) return "Pawns can't stand on the first or last rank.";
    try {
      const other = new Chess(f.replace(/ [wb] /, turn === "w" ? " b " : " w ").replace(/ [KQkq-]+ /, " - "));
      if (other.isCheck()) return `${turn === "w" ? "Black" : "White"}'s king is in check, so it must be ${turn === "w" ? "Black" : "White"} to move.`;
      new Chess(f);
    } catch (e) { return "This position isn't legal yet. Check the kings and pawns."; }
    return "";
  }
  function update() {
    box.querySelectorAll("[data-t]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.t === turn)));
    const p = problem(); issue.textContent = p; issue.classList.toggle("is-err", !!p);
    if (onChange) onChange(current(), p);
  }
  function load(f) {
    const parts = (f || START).trim().split(/\s+/);
    turn = parts[1] === "b" ? "b" : "w"; castleWanted = parts[2] && parts[2] !== "-" ? parts[2] : (parts[2] === "-" ? "" : "KQkq");
    el.setPosition(parts[0], false); setTimeout(update, 0);
  }
  el.addEventListener("change", () => setTimeout(update, 0));
  box.addEventListener("click", (e) => {
    const t = e.target.closest("[data-t]"), a = e.target.closest("[data-a]");
    if (t) { turn = t.dataset.t; update(); }
    if (a && a.dataset.a === "start") load(START);
    if (a && a.dataset.a === "clear") { castleWanted = ""; el.setPosition({}, false); setTimeout(update, 0); }
    if (a && a.dataset.a === "flip") el.orientation = el.orientation === "black" ? "white" : "black";
  });
  load(fen);
  return { fen: current, problem, load, setOrientation: (c) => { el.orientation = c === "b" ? "black" : "white"; } };
}
