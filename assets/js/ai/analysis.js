// ChessDepth AI - "Set up" tools (hand, piece palette, eraser, clear, start) and the interactive "Analyse" board:
// play legal moves, step through them, live evaluation and the engine's top three lines.
import { makeBoard, Chess } from "../lab/board.js";

const $ = (id) => document.getElementById(id);
const track = (n, p) => { try { if (typeof window.gtag === "function") window.gtag("event", n, p || {}); } catch (e) { /* ignore */ } };
const FILES = "abcdefgh";

export function initAnalysis({ getFen, setTurn, onSetup }) {
  const ui = {
    board: $("ai-board"), aboard: $("ai-aboard"), setupUi: $("ai-setup-ui"), playUi: $("ai-play-ui"),
    modeSetup: $("ai-mode-setup"), modePlay: $("ai-mode-play"), palette: $("ai-palette"), bm: $("ai-bm"), panel: $("ai-apanel"),
    lines: $("ai-lines"), moves: $("ai-moves"), evalTxt: $("ai-aeval"), evalFill: $("ai-aeval-fill"), verdict: $("ai-averdict"),
    first: $("ai-nav-first"), prev: $("ai-nav-prev"), next: $("ai-nav-next"), last: $("ai-nav-last"), reset: $("ai-nav-reset"),
    deeper: $("ai-adeeper"), aflip: $("ai-aflip"), issue: $("ai-issue"), lichess: $("ai-alichess"),
    cont: $("ai-continue"), editHere: $("ai-edit-here"),
  };
  let mode = "setup", tool = "hand", ab = null, startFen = "", hist = [], ply = 0, runId = 0, timer = null;

  // ---------- Set up: hand / pieces / eraser ----------
  async function buildPalette() {
    await customElements.whenDefined("chess-board");
    await new Promise((r) => setTimeout(r, 50));
    const sr = ui.board.shadowRoot;
    ui.palette.querySelectorAll("[data-tool]").forEach((b) => {
      const t = b.dataset.tool; if (t.length !== 2) return;
      const svg = sr && sr.querySelector(`#spare-piece-${t} svg`);
      if (svg) b.innerHTML = svg.outerHTML + `<span class="sr-only">${b.title}</span>`;
    });
  }
  function setTool(t) {
    tool = t;
    ui.palette.querySelectorAll("[data-tool]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.tool === t)));
    ui.board.draggablePieces = t === "hand";
    ui.board.classList.toggle("ai-placing", t !== "hand");
    ui.board.dataset.tool = t;
  }
  function squareAt(x, y) {
    const bd = ui.board.shadowRoot && ui.board.shadowRoot.querySelector('[part~="board"]'); if (!bd) return null;
    const r = bd.getBoundingClientRect(), s = r.width / 8;
    let c = Math.floor((x - r.left) / s), w = Math.floor((y - r.top) / s);
    if (c < 0 || c > 7 || w < 0 || w > 7) return null;
    if (ui.board.orientation === "black") { c = 7 - c; w = 7 - w; }
    return FILES[c] + (8 - w);
  }
  ui.palette.addEventListener("click", (e) => {
    const b = e.target.closest("button"); if (!b) return;
    if (b.dataset.tool) { setTool(b.dataset.tool === tool && tool !== "hand" ? "hand" : b.dataset.tool); return; }
    if (b.dataset.act === "clear") { ui.board.setPosition({}, false); track("ai_setup", { act: "clear" }); }
    if (b.dataset.act === "start") { setTurn("w"); ui.board.orientation = "white"; ui.board.setPosition("start", false); track("ai_setup", { act: "start" }); }
  });
  let down = null;
  ui.board.addEventListener("pointerdown", (e) => { if (tool !== "hand" && e.button === 0) down = { x: e.clientX, y: e.clientY }; });
  ui.board.addEventListener("pointerup", (e) => {
    if (tool === "hand" || !down) return;
    const far = Math.hypot(e.clientX - down.x, e.clientY - down.y) > 10; down = null; if (far) return;
    const sq = squareAt(e.clientX, e.clientY); if (!sq) return;
    const pos = Object.assign({}, ui.board.position || {});
    if (tool === "erase" || pos[sq] === tool) delete pos[sq];
    else {
      if (tool[1] === "K") Object.keys(pos).forEach((k) => { if (pos[k] === tool) delete pos[k]; }); // one king per side
      if (tool[1] === "P" && (sq[1] === "1" || sq[1] === "8")) return;                                   // no pawns on the edge ranks
      pos[sq] = tool;
    }
    ui.board.setPosition(pos, false);
  });
  document.addEventListener("keydown", (e) => { if (e.key === "Escape" && mode === "setup" && tool !== "hand") setTool("hand"); });

  // ---------- Modes ----------
  function setMode(m) {
    if (m === "play") {
      if (!ui.issue.classList.contains("hidden")) { ui.issue.classList.add("ai-shake"); setTimeout(() => ui.issue.classList.remove("ai-shake"), 500); return false; }
      startFen = getFen();
    }
    const was = mode; mode = m;
    ui.modeSetup.setAttribute("aria-pressed", String(m === "setup")); ui.modePlay.setAttribute("aria-pressed", String(m === "play"));
    ui.setupUi.classList.toggle("hidden", m !== "setup"); ui.playUi.classList.toggle("hidden", m !== "play");
    ui.bm.classList.toggle("hidden", m !== "setup"); ui.panel.classList.toggle("hidden", m !== "play");
    document.querySelectorAll(".ai-setup-only").forEach((el) => el.classList.toggle("hidden", m !== "setup"));
    if (m === "play") startPlay(); else { runId++; clearTimeout(timer); if (was === "play" && onSetup) setTimeout(onSetup, 50); }
    return true;
  }
  ui.modeSetup.addEventListener("click", () => setMode("setup"));
  ui.modePlay.addEventListener("click", () => { if (setMode("play")) track("ai_analyse_mode", {}); });

  // ---------- Analyse ----------
  async function startPlay() {
    if (!ab) {
      ab = await makeBoard(ui.aboard, {
        canDrag: () => mode === "play",
        onUserMove: (m) => { const r = ab.game.move({ from: m.from, to: m.to, promotion: m.promotion }); if (!r) return false; addMove(m.uci); return true; },
      });
    }
    ui.aboard.orientation = ui.board.orientation === "black" ? "black" : "white";
    hist = []; ply = 0; ab.load(startFen); refresh();
  }
  function fenAt(n) { const g = new Chess(startFen); for (let i = 0; i < n; i++) g.move(hist[i].mv); return g; }
  function addMove(uci) {
    const g = fenAt(ply), mv = g.move({ from: uci.slice(0, 2), to: uci.slice(2, 4), promotion: uci[4] || "q" });
    if (!mv) return;
    if (hist[ply] && hist[ply].uci === uci) { ply++; } else { hist = hist.slice(0, ply); hist.push({ uci, san: mv.san, mv: { from: mv.from, to: mv.to, promotion: mv.promotion } }); ply = hist.length; }
    refresh(true);
  }
  function go(n) { ply = Math.max(0, Math.min(hist.length, n)); refresh(); }
  function refresh(played) {
    const g = fenAt(ply);
    if (!played) ab.load(g.fen()); else ab.draw.clear();
    // keep the last-move highlight when stepping
    renderMoves(); ui.prev.disabled = ui.first.disabled = ply === 0; ui.next.disabled = ui.last.disabled = ply === hist.length;
    if (ui.lichess) ui.lichess.href = "https://lichess.org/analysis/standard/" + g.fen().replace(/ /g, "_");
    if (ui.cont) { ui.cont.href = "/lab/play/?fen=" + encodeURIComponent(g.fen()); ui.cont.classList.toggle("is-disabled", g.isGameOver()); }
    evaluate(g);
  }
  function renderMoves() {
    const g = new Chess(startFen); let n = Number(startFen.split(" ")[5]) || 1, white = g.turn() === "w", html = "";
    if (!hist.length) { ui.moves.innerHTML = '<p class="ai-moves-empty">Play a move on the board: drag a piece, or tap a piece and then a square.</p>'; return; }
    hist.forEach((h, i) => {
      if (white) html += `<span class="ai-mn">${n}.</span>`; else if (i === 0) html += `<span class="ai-mn">${n}...</span>`;
      html += `<button type="button" data-ply="${i + 1}" class="${i + 1 === ply ? "is-cur" : ""}">${h.san}</button>`;
      if (!white) n++; white = !white;
    });
    ui.moves.innerHTML = html;
    const cur = ui.moves.querySelector(".is-cur"); if (cur) cur.scrollIntoView({ block: "nearest", inline: "nearest" });
  }
  ui.moves.addEventListener("click", (e) => { const b = e.target.closest("[data-ply]"); if (b) go(Number(b.dataset.ply)); });
  ui.first.addEventListener("click", () => go(0)); ui.prev.addEventListener("click", () => go(ply - 1));
  ui.next.addEventListener("click", () => go(ply + 1)); ui.last.addEventListener("click", () => go(hist.length));
  ui.reset.addEventListener("click", () => { hist = []; go(0); });
  // Edit from here: take the position on the analysis board back to the set-up board.
  if (ui.editHere) ui.editHere.addEventListener("click", () => {
    const g = fenAt(ply);
    setTurn(g.turn()); ui.board.setPosition(g.fen().split(" ")[0], false);
    setMode("setup"); track("ai_edit_here", {});
  });
  ui.aflip.addEventListener("click", () => { ui.aboard.orientation = ui.aboard.orientation === "black" ? "white" : "black"; ab.orient(ui.aboard.orientation === "black" ? "b" : "w"); });
  ui.deeper.addEventListener("click", () => evaluate(fenAt(ply), 4000));
  document.addEventListener("keydown", (e) => {
    if (mode !== "play" || /input|textarea|select/i.test((e.target.tagName || ""))) return;
    if (e.key === "ArrowLeft") { e.preventDefault(); go(ply - 1); } else if (e.key === "ArrowRight") { e.preventDefault(); go(ply + 1); }
    else if (e.key === "Home") { e.preventDefault(); go(0); } else if (e.key === "End") { e.preventDefault(); go(hist.length); }
  });

  function lineSan(fen, pv, max) {
    const g = new Chess(fen), out = []; let n = Number(fen.split(" ")[5]) || 1, white = g.turn() === "w", first = true;
    for (const u of pv.slice(0, max)) {
      let m; try { m = g.move({ from: u.slice(0, 2), to: u.slice(2, 4), promotion: u[4] }); } catch (e) { break; }
      if (!m) break;
      out.push(white ? `${n}.${m.san}` : first ? `${n}...${m.san}` : m.san);
      if (!white) n++; white = !white; first = false;
    }
    return out.join(" ");
  }
  function whiteScore(sc, turn) {
    if (!sc) return { txt: "", share: 50, verdict: "" };
    const s = turn === "w" ? 1 : -1;
    if (sc.mate != null) { const w = (sc.mate > 0) === (turn === "w"); return { txt: `${w ? "" : "-"}M${Math.abs(sc.mate)}`, share: w ? 100 : 0, verdict: `${w ? "White" : "Black"} mates in ${Math.abs(sc.mate)}` }; }
    const cp = sc.cp * s, a = Math.abs(cp), who = cp > 0 ? "White" : "Black";
    return { txt: a < 5 ? "0.0" : `${cp > 0 ? "+" : ""}${(cp / 100).toFixed(1)}`, share: 50 + 50 * (2 / (1 + Math.exp(-cp / 250)) - 1),
      verdict: a < 30 ? "The position is equal" : a < 100 ? `${who} is slightly better` : a < 300 ? `${who} is clearly better` : `${who} is winning` };
  }
  function evaluate(g, ms) {
    const id = ++runId; clearTimeout(timer);
    const fen = g.fen(), turn = g.turn();
    if (g.isGameOver()) {
      ab.draw.show([]);
      ui.lines.innerHTML = ""; ui.evalFill.style.width = g.isCheckmate() ? (turn === "w" ? "0%" : "100%") : "50%";
      ui.evalTxt.textContent = g.isCheckmate() ? "#" : "½";
      ui.verdict.textContent = g.isCheckmate() ? `Checkmate. ${turn === "w" ? "Black" : "White"} wins.` : g.isStalemate() ? "Stalemate. It's a draw." : "Draw.";
      return;
    }
    ui.verdict.textContent = ms ? "Thinking longer…" : "Thinking…"; ui.lines.classList.add("is-busy"); ui.deeper.disabled = true;
    timer = setTimeout(async () => {
      try {
        const { topLines } = await import("../lab/engine.js");
        const res = await topLines(fen, ms || 1200, 3);
        if (id !== runId) return;
        const top = whiteScore(res[0] && res[0].score, turn);
        ui.evalTxt.textContent = top.txt; ui.evalFill.style.width = top.share.toFixed(1) + "%"; ui.verdict.textContent = top.verdict;
        ui.lines.innerHTML = res.map((r, i) => {
          const s = whiteScore(r.score, turn), san = lineSan(fen, r.pv, 8);
          return `<li><button type="button" data-uci="${r.move}" title="Play this move"><span class="ai-lev">${s.txt}</span><span class="ai-lsan"><b>${san.split(" ")[0]}</b> ${san.split(" ").slice(1).join(" ")}</span></button></li>`;
        }).join("");
        if (res[0]) ab.draw.show([{ from: res[0].move.slice(0, 2), to: res[0].move.slice(2, 4), c: "g" }]);
        track("ai_analyse_eval", { deep: !!ms });
      } catch (e) { if (id === runId) ui.verdict.textContent = "The engine couldn't start in this browser. Use Analyse on Lichess instead."; }
      finally { if (id === runId) { ui.lines.classList.remove("is-busy"); ui.deeper.disabled = false; } }
    }, ms ? 0 : 250);
  }
  ui.lines.addEventListener("click", (e) => {
    const b = e.target.closest("[data-uci]"); if (!b) return;
    const u = b.dataset.uci; if (ab.play(u)) addMove(u); track("ai_line_click", {});
  });

  buildPalette(); setTool("hand");
  return { setMode, get mode() { return mode; }, get fen() { return mode === "play" ? fenAt(ply).fen() : getFen(); } };
}
