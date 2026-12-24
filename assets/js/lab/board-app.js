// ChessDepth Chess Lab - Analysis board: an editable board (set up any position or paste a FEN), then analyse it
// move by move, or continue against the computer from that exact position. Free for everyone.
// Opens straight into analysis with /lab/board/?fen=<FEN> (used by the "Continue from here" links on Lab boards).
import { startLabPage } from "./shell.js";
import { Chess } from "./board.js";
import { initAnalysis } from "../ai/analysis.js";

const $ = (id) => document.getElementById(id);
const track = (n, p) => { try { if (typeof window.gtag === "function") window.gtag("event", n, p || {}); } catch (e) { /* ignore */ } };

startLabPage({ publicPage: () => {} });   // just the Lab bar and sign-in status; the board needs no account

const ui = {
  board: $("ai-board"), fen: $("ab-fen"), fenMsg: $("ab-fen-msg"), load: $("ab-load"), issue: $("ai-issue"),
  turnW: $("ai-turn-w"), turnB: $("ai-turn-b"), analyse: $("ab-analyse"), play: $("ab-play"),
  copy: $("ab-copy"), link: $("ab-link"), flip: $("ab-flip"), castle: [...document.querySelectorAll(".ab-castle input")],
};
let turn = "w", quiet = false;

// Castling is only possible when the king and rook are still on their squares; untick the box when they are not.
const CASTLE_NEED = { K: ["e1", "wK", "h1", "wR"], Q: ["e1", "wK", "a1", "wR"], k: ["e8", "bK", "h8", "bR"], q: ["e8", "bK", "a8", "bR"] };
function castling(pos) {
  let s = "";
  ui.castle.forEach((cb) => {
    const [ks, k, rs, r] = CASTLE_NEED[cb.dataset.c]; const possible = pos[ks] === k && pos[rs] === r;
    cb.disabled = !possible; if (!possible) cb.checked = false;
    if (cb.checked) s += cb.dataset.c;
  });
  return s || "-";
}
function currentFen() {
  const pos = ui.board.position || {};
  return `${ui.board.fen ? ui.board.fen() : "8/8/8/8/8/8/8/8"} ${turn} ${castling(pos)} - 0 1`;
}
function issueWith(fen, pos) {
  const n = (p) => Object.values(pos).filter((x) => x === p).length;
  if (n("wK") !== 1 || n("bK") !== 1) return "A legal position needs exactly one white king and one black king.";
  if (Object.entries(pos).some(([sq, p]) => p[1] === "P" && (sq[1] === "1" || sq[1] === "8"))) return "Pawns can't stand on the first or last rank.";
  try {
    const other = new Chess(fen.replace(/ [wb] /, turn === "w" ? " b " : " w ").replace(/ [KQkq-]+ /, " - "));
    if (other.isCheck()) return `${turn === "w" ? "Black" : "White"}'s king is in check, so it must be ${turn === "w" ? "Black" : "White"} to move. Switch the "to move" button.`;
    new Chess(fen);
  } catch (e) { return "This position isn't legal yet. Check the kings and pawns."; }
  return "";
}
function update() {
  const pos = ui.board.position || {};
  const fen = currentFen(); const problem = issueWith(fen, pos); const ok = !problem;
  if (document.activeElement !== ui.fen) ui.fen.value = fen;
  ui.issue.textContent = problem; ui.issue.classList.toggle("hidden", ok);
  ui.analyse.disabled = !ok;
  ui.play.href = "/lab/play/?fen=" + encodeURIComponent(fen);
  ui.play.classList.toggle("is-disabled", !ok); ui.play.setAttribute("aria-disabled", String(!ok));
  ui.turnW.setAttribute("aria-pressed", String(turn === "w")); ui.turnB.setAttribute("aria-pressed", String(turn === "b"));
}
// Put a FEN on the set-up board. Returns an error message, or "" when it worked.
function loadFen(raw) {
  const f = (raw || "").trim().replace(/_/g, " ");
  const parts = f.split(/\s+/);
  if (!/^([pnbrqkPNBRQK1-8]{1,8}\/){7}[pnbrqkPNBRQK1-8]{1,8}$/.test(parts[0] || "")) return "That doesn't look like a position code. A FEN starts like rnbqkbnr/pppppppp/8/…";
  turn = parts[1] === "b" ? "b" : "w";
  const cr = parts[2] || "KQkq";
  if (parts[0].split("/").some((r) => [...r].reduce((n, ch) => n + (Number(ch) || 1), 0) !== 8)) return "One row of that position code doesn't add up to 8 squares. Please check it.";
  quiet = true; ui.board.setPosition(parts[0], false);
  setTimeout(() => {
    ui.castle.forEach((cb) => { cb.checked = cr.includes(cb.dataset.c); });
    quiet = false; update();
  }, 0);
  return "";
}

const AN = initAnalysis({ getFen: () => currentFen(), setTurn: (t) => { turn = t; }, onSetup: () => update() });

(async () => {
  await customElements.whenDefined("chess-board");
  ui.board.addEventListener("change", () => { if (!quiet) setTimeout(update, 0); });
  ui.turnW.addEventListener("click", () => { turn = "w"; update(); });
  ui.turnB.addEventListener("click", () => { turn = "b"; update(); });
  ui.castle.forEach((cb) => cb.addEventListener("change", update));
  ui.flip.addEventListener("click", () => { ui.board.orientation = ui.board.orientation === "black" ? "white" : "black"; });
  const doLoad = () => {
    const err = loadFen(ui.fen.value); ui.fenMsg.textContent = err; ui.fenMsg.classList.toggle("is-err", !!err);
    if (!err) { ui.fenMsg.textContent = "Position loaded."; track("lab_board_fen", {}); setTimeout(() => { ui.fenMsg.textContent = ""; }, 1800); }
  };
  ui.load.addEventListener("click", doLoad);
  ui.fen.addEventListener("keydown", (e) => { if (e.key === "Enter") { e.preventDefault(); doLoad(); } });
  ui.fen.addEventListener("paste", () => setTimeout(doLoad, 0));
  ui.fen.addEventListener("blur", () => setTimeout(update, 150));
  ui.analyse.addEventListener("click", () => { if (AN.setMode("play")) track("lab_board_analyse", {}); });
  ui.play.addEventListener("click", (e) => { if (ui.play.classList.contains("is-disabled")) { e.preventDefault(); return; } track("lab_board_play", { from: "setup" }); });
  const cont = $("ai-continue");
  if (cont) cont.addEventListener("click", () => track("lab_board_play", { from: "analysis" }));
  ui.copy.addEventListener("click", async () => {
    try { await navigator.clipboard.writeText(AN.fen); ui.copy.innerHTML = '<i class="fas fa-check"></i> Copied'; } catch (e) { ui.fen.select(); return; }
    setTimeout(() => { ui.copy.innerHTML = '<i class="far fa-copy"></i> Copy FEN'; }, 1500);
  });
  ui.link.addEventListener("click", async () => {
    const url = location.origin + "/lab/board/?fen=" + encodeURIComponent(AN.fen);
    try { await navigator.clipboard.writeText(url); ui.link.innerHTML = '<i class="fas fa-check"></i> Link copied'; } catch (e) { ui.fen.value = url; ui.fen.select(); return; }
    setTimeout(() => { ui.link.innerHTML = '<i class="fas fa-link"></i> Copy link'; }, 1500); track("lab_board_link", {});
  });

  // Arriving from "Continue from here": load the position and go straight to analysis.
  const f = new URLSearchParams(location.search).get("fen");
  if (f && !loadFen(f)) {
    if (f.split(" ")[1] === "b") ui.board.orientation = "black";
    setTimeout(() => { if (ui.issue.classList.contains("hidden")) AN.setMode("play"); }, 60);
  } else { setTimeout(update, 0); }
})();
