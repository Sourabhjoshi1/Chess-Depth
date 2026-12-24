// ChessDepth - board helper used by every board on the site (Daily Puzzle, Chess Lab tactics, Depth Dive, Openings):
// chessboard-element (display, drag & drop) + chess.js (rules) + tap-to-move, move hints and last-move highlights.
import { Chess } from "https://cdn.jsdelivr.net/npm/chess.js@1.0.0/dist/esm/chess.js";
export { Chess };
import { enableDrawing } from "../board-draw.js";

const FILES = "abcdefgh";

// Wrap a <chess-board> element. onUserMove({from,to,promotion,san,uci}) must return true to accept the move.
// continueHere(): optional; when it returns true a "Continue from here" bar under the board opens the current
// position in the Analysis board or against the computer (new tab, so the current exercise is not lost).
export async function makeBoard(el, { onUserMove, canDrag, continueHere }) {
  await customElements.whenDefined("chess-board");
  const game = new Chess();
  let selected = null, lastMove = null;

  // ---- Overlay for highlights (selected square, legal targets, last move). Never blocks clicks.
  const host = el.parentElement;
  if (host && getComputedStyle(host).position === "static") host.style.position = "relative";
  const overlay = document.createElement("div");
  overlay.className = "cd-board-overlay";
  overlay.setAttribute("aria-hidden", "true");
  overlay.style.cssText = "position:absolute;pointer-events:none;z-index:2;";
  el.insertAdjacentElement("afterend", overlay);
  // Arrows and circles (right-click, or the pencil button on phones). Cleared after every move.
  const draw = enableDrawing(el);

  const flipped = () => el.orientation === "black";
  // The board library cannot slide in a piece that was not on the board before (a promoted queen, or a captured piece
  // coming back after a take-back): it stops with an error and leaves the old picture. Those positions are set at once.
  function setPos(animate) {
    const next = game.fen().split(" ")[0], count = {};
    if (animate) {
      Object.values(el.position || {}).forEach((p) => (count[p] = (count[p] || 0) + 1));
      for (const p of game.board().flat()) if (p) { const k = p.color + p.type.toUpperCase(); if (!count[k]) { animate = false; break; } count[k]--; }
    }
    el.setPosition(next, animate);
  }
  function boardRect() { return el.getBoundingClientRect(); }
  function squareAt(clientX, clientY) {
    const r = boardRect(), s = r.width / 8;
    let col = Math.floor((clientX - r.left) / s), row = Math.floor((clientY - r.top) / s);
    if (col < 0 || col > 7 || row < 0 || row > 7) return null;
    if (flipped()) { col = 7 - col; row = 7 - row; }
    return FILES[col] + (8 - row);
  }
  function placeOverlay() {
    overlay.style.left = el.offsetLeft + "px"; overlay.style.top = el.offsetTop + "px";
    overlay.style.width = el.offsetWidth + "px"; overlay.style.height = el.offsetWidth + "px";
  }
  function cell(sq, cls) {
    const f = FILES.indexOf(sq[0]), r = 8 - Number(sq[1]);
    const col = flipped() ? 7 - f : f, row = flipped() ? 7 - r : r;
    const d = document.createElement("div");
    d.className = "cd-sq " + cls;
    d.style.cssText = `position:absolute;left:${col * 12.5}%;top:${row * 12.5}%;width:12.5%;height:12.5%;`;
    return d;
  }
  let cont = null;
  if (continueHere) {
    cont = document.createElement("div");
    cont.className = "cd-continue hidden";
    cont.innerHTML = '<span class="cd-continue-l">Continue from here:</span>'
      + '<a data-c="board" target="_blank" rel="noopener"><i class="fas fa-microscope" aria-hidden="true"></i> Analyse on the board</a>'
      + '<a data-c="play" target="_blank" rel="noopener"><i class="fas fa-robot" aria-hidden="true"></i> Play the computer</a>';
    overlay.insertAdjacentElement("afterend", cont);
    cont.addEventListener("click", (e) => {
      const a = e.target.closest("a[data-c]"); if (!a) return;
      const f = encodeURIComponent(game.fen());
      a.href = a.dataset.c === "board" ? `/lab/board/?fen=${f}` : `/lab/play/?fen=${f}`;
    });
  }
  if (continueHere) setInterval(() => updateContinue(), 700);   // state such as "puzzle solved" changes outside render()
  function updateContinue() {
    if (!cont) return;
    let ok = false; try { ok = !!continueHere() && !game.isGameOver(); } catch (e) { ok = false; }
    cont.classList.toggle("hidden", !ok);
  }
  function render() {
    updateContinue();
    placeOverlay(); [...overlay.children].forEach((c) => { if (c !== picker) c.remove(); });
    if (lastMove) { overlay.append(cell(lastMove.from, "cd-sq-last"), cell(lastMove.to, "cd-sq-last")); }
    if (selected) {
      overlay.append(cell(selected, "cd-sq-sel"));
      game.moves({ square: selected, verbose: true }).forEach((m) => overlay.append(cell(m.to, game.get(m.to) ? "cd-sq-cap" : "cd-sq-dot")));
    }
  }
  window.addEventListener("resize", render);
  if ("ResizeObserver" in window) new ResizeObserver(render).observe(el);

  function ownPiece(sq) { const p = sq && game.get(sq); return p && p.color === game.turn(); }
  // Try a move from either input method. Returns true if accepted.
  // Pawn on the last rank: ask which piece it becomes (a knight, rook or bishop is sometimes the only right answer).
  let picker = null;
  function closePicker() { if (picker) { picker.remove(); picker = null; document.removeEventListener("pointerdown", outside, true); } }
  function outside(e) { if (picker && !picker.contains(e.target)) { closePicker(); render(); } }
  function askPromotion(source, target) {
    closePicker(); placeOverlay();
    const col = FILES.indexOf(target[0]), left = Math.min(4, Math.max(0, (flipped() ? 7 - col : col) - 1)), top = (target[1] === "8") !== flipped();
    picker = document.createElement("div"); picker.className = "cd-promo"; picker.setAttribute("role", "group"); picker.setAttribute("aria-label", "Promote the pawn to");
    picker.style.cssText = `position:absolute;z-index:6;display:grid;grid-template-columns:repeat(4,1fr);width:50%;left:${left * 12.5}%;${top ? "top:0" : "bottom:0"};background:#fff;border:2px solid #4f46e5;border-radius:8px;box-shadow:0 6px 24px rgba(0,0,0,.35);overflow:hidden;pointer-events:auto;`;
    [["q", "\u265B", "Queen"], ["r", "\u265C", "Rook"], ["b", "\u265D", "Bishop"], ["n", "\u265E", "Knight"]].forEach(([p, ch, name]) => {
      const b = document.createElement("button"); b.type = "button"; b.dataset.p = p; b.title = name; b.setAttribute("aria-label", name); b.textContent = ch;
      b.style.cssText = "aspect-ratio:1;border:0;background:none;cursor:pointer;color:#111827;font-size:min(9vw,2.6rem);line-height:1;padding:0;";
      b.addEventListener("click", () => {
        closePicker(); if (!canDrag()) { render(); return; }
        if (attempt(source, target, p)) setPos(true);
        render();
      });
      picker.append(b);
    });
    const wrap = overlay; wrap.append(picker); picker.querySelector("button").focus({ preventScroll: true });
    setTimeout(() => document.addEventListener("pointerdown", outside, true), 0);
  }
  function attempt(source, target, promo) {
    const options = game.moves({ square: source, verbose: true }).filter((m) => m.to === target);
    if (!options.length) return false;
    if (options[0].promotion && !promo) { askPromotion(source, target); return false; }   // the piece waits on its square until a choice is made
    const legal = options.find((m) => (m.promotion || undefined) === promo); if (!legal) return false;
    const ok = onUserMove({ from: source, to: target, promotion: legal.promotion, san: legal.san, uci: source + target + (legal.promotion || "") });
    if (ok) { lastMove = { from: source, to: target }; draw.clear(); }
    return ok;
  }

  // ---- Drag and drop
  el.addEventListener("drag-start", (e) => {
    const { piece } = e.detail;
    if (!canDrag() || game.isGameOver() || piece[0] !== game.turn()) e.preventDefault();
  });
  el.addEventListener("drop", (e) => {
    const { source, target, setAction } = e.detail;
    if (source === target || target === "offboard") { setAction("snapback"); return; } // a tap: handled below
    selected = null;
    if (!attempt(source, target)) { setAction("snapback"); render(); return; }
    render();
  });
  el.addEventListener("snap-end", () => setPos(false));

  // ---- Tap / click to move: tap a piece, then tap a square
  let down = null;
  el.addEventListener("pointerdown", (e) => { down = { x: e.clientX, y: e.clientY }; });
  el.addEventListener("pointerup", (e) => {
    if (!down) return;
    const moved = Math.hypot(e.clientX - down.x, e.clientY - down.y); down = null;
    if (moved > 8) return;                         // that was a drag, not a tap
    if (!canDrag() || game.isGameOver()) { selected = null; render(); return; }
    const sq = squareAt(e.clientX, e.clientY);
    if (!sq) return;
    if (selected && sq !== selected && !ownPiece(sq)) {
      const from = selected; selected = null;
      if (attempt(from, sq)) setPos(true);
      render(); return;
    }
    selected = ownPiece(sq) && sq !== selected ? sq : null;
    render();
  });

  return {
    game,
    load(fen) { closePicker(); game.load(fen); selected = null; lastMove = null; draw.clear(); setPos(false); render(); },
    orient(color) { el.orientation = color === "b" ? "black" : "white"; render(); draw.render(); },
    play(uciOrSan) {
      closePicker();
      const mv = /^[a-h][1-8][a-h][1-8][qrbn]?$/.test(uciOrSan) ? { from: uciOrSan.slice(0, 2), to: uciOrSan.slice(2, 4), promotion: uciOrSan[4] } : uciOrSan;
      const m = game.move(mv); selected = null; if (m) lastMove = { from: m.from, to: m.to };
      draw.render();
      setPos(true); render(); return m;
    },
    // On phones the buttons are below the board: bring the board back into view when a new position appears.
    reveal() {
      const r = el.getBoundingClientRect(), top = stickyHeight();
      if (r.top < top || r.top > innerHeight * 0.5) scrollTo({ top: Math.max(0, scrollY + r.top - top - 10), behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
    },
    sync() { closePicker(); selected = null; setPos(false); render(); },
    draw,
    undo() { game.undo(); selected = null; lastMove = null; draw.clear(); setPos(true); render(); },
  };
}

// Height of the site header when it stays at the top of the screen.
export function stickyHeight() {
  const h = document.querySelector("header"); if (!h) return 0;
  const p = getComputedStyle(h).position; return p === "sticky" || p === "fixed" ? h.offsetHeight : 0;
}

// Convert a UCI move to SAN in the given position (without changing it).
export function uciToSan(fen, uci) {
  const g = new Chess(fen);
  const m = g.move({ from: uci.slice(0, 2), to: uci.slice(2, 4), promotion: uci[4] });
  return m ? m.san : uci;
}
export const PIECE_NAMES = { p: "pawn", n: "knight", b: "bishop", r: "rook", q: "queen", k: "king" };
