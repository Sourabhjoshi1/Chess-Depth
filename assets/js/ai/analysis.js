// ChessDepth AI - "Set up" tools (hand, piece palette, eraser, clear, start) and the interactive "Analyse" board:
// play legal moves, step through them, live evaluation and the engine's top three lines.
import { makeBoard, Chess } from "../lab/board.js";
import { explainMove } from "./explain.js";
import { START, newRoot, addMove as treeAdd, toPgn, parsePgn, findPath, strip, revive } from "../lab/pgn.js";

const $ = (id) => document.getElementById(id);
const track = (n, p) => { try { if (typeof window.gtag === "function") window.gtag("event", n, p || {}); } catch (e) { /* ignore */ } };
const FILES = "abcdefgh";

export function initAnalysis({ getFen, setTurn, onSetup }) {
  const ui = {
    board: $("ai-board"), aboard: $("ai-aboard"), setupUi: $("ai-setup-ui"), playUi: $("ai-play-ui"),
    modeSetup: $("ai-mode-setup"), modePlay: $("ai-mode-play"), palette: $("ai-palette"), bm: $("ai-bm"), panel: $("ai-apanel"),
    lines: $("ai-lines"), moves: $("ai-moves"), evalTxt: $("ai-aeval"), evalFill: $("ai-aeval-fill"), verdict: $("ai-averdict"), why: $("ai-awhy"),
    first: $("ai-nav-first"), prev: $("ai-nav-prev"), next: $("ai-nav-next"), last: $("ai-nav-last"), reset: $("ai-nav-reset"),
    deeper: $("ai-adeeper"), aflip: $("ai-aflip"), issue: $("ai-issue"), lichess: $("ai-alichess"),
    cont: $("ai-continue"), editHere: $("ai-edit-here"),
  };
  let mode = "setup", tool = "hand", ab = null, startFen = "", root = null, cur = null, runId = 0, timer = null, loading = null;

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
      if (!loading && !ui.issue.classList.contains("hidden")) { ui.issue.classList.add("ai-shake"); setTimeout(() => ui.issue.classList.remove("ai-shake"), 500); return false; }
      startFen = loading ? loading.fen : getFen();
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

  // ---------- Analyse: a move tree with variations ----------
  // Every move is a node; playing a different move from an earlier position starts a variation.
  async function startPlay() {
    if (!ab) {
      ab = await makeBoard(ui.aboard, {
        canDrag: () => mode === "play",
        onUserMove: (m) => { const r = ab.game.move({ from: m.from, to: m.to, promotion: m.promotion }); if (!r) return false; addMove(m.uci); return true; },
      });
    }
    ui.aboard.orientation = ui.board.orientation === "black" ? "black" : "white";
    if (loading) { root = loading; loading = null; } else root = newRoot(startFen);
    cur = root; ab.load(root.fen); refresh();
  }
  const parentOf = (n) => { const p = findPath(root, n.id); return p && p.length > 1 ? p[p.length - 2] : null; };
  function fenAt() { return new Chess(cur.fen); }
  function addMove(uci) {
    const child = treeAdd(cur, { from: uci.slice(0, 2), to: uci.slice(2, 4), promotion: uci[4] || "q" });
    if (!child) return;
    cur = child; refresh(true);
  }
  function goNode(n) { if (n) { cur = n; refresh(); } }
  function endOfLine(n) { while (n.children.length) n = n.children[0]; return n; }
  function refresh(played) {
    const g = fenAt();
    if (!played) ab.load(g.fen()); else ab.draw.clear();
    renderMoves(); ui.prev.disabled = ui.first.disabled = cur === root; ui.next.disabled = ui.last.disabled = !cur.children.length;
    if (ui.lichess) ui.lichess.href = "https://lichess.org/analysis/standard/" + g.fen().replace(/ /g, "_");
    if (ui.cont) { ui.cont.href = "/lab/play/?fen=" + encodeURIComponent(g.fen()); ui.cont.classList.toggle("is-disabled", g.isGameOver()); }
    if (vt) { const inVar = (() => { const p = findPath(root, cur.id) || []; return p.some((n, i) => i > 0 && p[i - 1].children[0] !== n); })(); vt.promote.disabled = !inVar; vt.cut.disabled = cur === root; }
    evaluate(g);
  }
  const num = (p, force) => { const [, t, , , , n] = p.fen.split(" "); return t === "w" ? `<span class="ai-mn">${n}.</span>` : force ? `<span class="ai-mn">${n}...</span>` : ""; };
  const btn = (n) => `<button type="button" data-id="${n.id}" class="${n === cur ? "is-cur" : ""}">${n.san}</button>`;
  function lineHtml(p, force) {
    let h = "", node = p;
    while (node.children.length) {
      const [m, ...alts] = node.children;
      h += num(node, force) + btn(m);
      if (alts.length) h += alts.map((a) => `<span class="ai-var">(${num(node, true)}${btn(a)}${lineHtml(a, false)})</span>`).join("");
      force = alts.length > 0; node = m;
    }
    return h;
  }
  function renderMoves() {
    if (!root.children.length) { ui.moves.innerHTML = '<p class="ai-moves-empty">Play a move on the board: drag a piece, or tap a piece and then a square. Go back and play a different move to start a variation.</p>'; return; }
    ui.moves.innerHTML = lineHtml(root, true);
    const c = ui.moves.querySelector(".is-cur"); if (c) c.scrollIntoView({ block: "nearest", inline: "nearest" });
  }
  ui.moves.addEventListener("click", (e) => { const b = e.target.closest("[data-id]"); if (b) { const p = findPath(root, b.dataset.id); if (p) goNode(p[p.length - 1]); } });
  ui.first.addEventListener("click", () => goNode(root)); ui.prev.addEventListener("click", () => goNode(parentOf(cur)));
  ui.next.addEventListener("click", () => goNode(cur.children[0])); ui.last.addEventListener("click", () => goNode(endOfLine(cur)));
  ui.reset.addEventListener("click", () => { root.children = []; goNode(root); });
  // Edit from here: take the position on the analysis board back to the set-up board.
  if (ui.editHere) ui.editHere.addEventListener("click", () => {
    const g = fenAt();
    setTurn(g.turn()); ui.board.setPosition(g.fen().split(" ")[0], false);
    setMode("setup"); track("ai_edit_here", {});
  });
  ui.aflip.addEventListener("click", () => { ui.aboard.orientation = ui.aboard.orientation === "black" ? "white" : "black"; ab.orient(ui.aboard.orientation === "black" ? "b" : "w"); });
  ui.deeper.addEventListener("click", () => evaluate(fenAt(), 4000));
  document.addEventListener("keydown", (e) => {
    if (mode !== "play" || /input|textarea|select/i.test((e.target.tagName || ""))) return;
    if (e.key === "ArrowLeft") { e.preventDefault(); goNode(parentOf(cur)); } else if (e.key === "ArrowRight") { e.preventDefault(); goNode(cur.children[0]); }
    else if (e.key === "Home") { e.preventDefault(); goNode(root); } else if (e.key === "End") { e.preventDefault(); goNode(endOfLine(cur)); }
  });

  // ---------- Variation tools, PGN and saved analyses (added under "Moves played") ----------
  const LS = "cd-saved-analyses";
  const store = { get() { try { return JSON.parse(localStorage.getItem(LS) || "[]"); } catch (e) { return []; } }, set(v) { try { localStorage.setItem(LS, JSON.stringify(v)); return true; } catch (e) { return false; } } };
  const esc = (t) => String(t).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
  let vt = null;
  (function buildTools() {
    const box = document.createElement("div"); box.className = "ai-vtools";
    box.innerHTML = `
      <div class="ai-vrow">
        <button type="button" data-v="promote" class="ai-ghost-btn" title="Make the variation you are in the main line"><i class="fas fa-level-up-alt"></i> Make main line</button>
        <button type="button" data-v="cut" class="ai-ghost-btn" title="Delete this move and everything after it"><i class="fas fa-cut"></i> Delete from here</button>
      </div>
      <div class="ai-vrow">
        <button type="button" data-v="copy" class="ai-ghost-btn"><i class="far fa-copy"></i> Copy PGN</button>
        <button type="button" data-v="dl" class="ai-ghost-btn"><i class="fas fa-download"></i> Download PGN</button>
        <button type="button" data-v="save" class="ai-ghost-btn"><i class="far fa-bookmark"></i> Save analysis</button>
      </div>
      <details class="ai-vmore"><summary><i class="fas fa-folder-open"></i> Saved analyses and PGN import</summary>
        <ul class="ai-saved" aria-label="Saved analyses"></ul>
        <label class="ai-vlab" for="ai-pgn-in">Paste a PGN to analyse a game (variations and comments are kept)</label>
        <textarea id="ai-pgn-in" rows="3" spellcheck="false" placeholder="1. e4 e5 2. Nf3 Nc6 …"></textarea>
        <button type="button" data-v="import" class="ai-ghost-btn"><i class="fas fa-file-import"></i> Load this PGN</button>
        <p class="ai-vnote">Saved analyses stay in this browser on this device.</p>
      </details>
      <p class="ai-vmsg" role="status"></p>`;
    ui.moves.insertAdjacentElement("afterend", box);
    vt = { box, promote: box.querySelector('[data-v="promote"]'), cut: box.querySelector('[data-v="cut"]'), list: box.querySelector(".ai-saved"), pgn: box.querySelector("#ai-pgn-in"), msg: box.querySelector(".ai-vmsg") };
    const say = (t) => { vt.msg.textContent = t; clearTimeout(say.t); say.t = setTimeout(() => { vt.msg.textContent = ""; }, 2500); };
    const pgnText = () => toPgn(root, { Event: "ChessDepth analysis", Date: new Date().toISOString().slice(0, 10).replace(/-/g, ".") });
    function renderSaved() {
      const all = store.get();
      vt.list.innerHTML = all.length ? all.map((a, i) => `<li><button type="button" data-open="${i}" class="ai-saved-open">${esc(a.name)} <small>${esc(a.date)}</small></button><button type="button" data-del="${i}" class="ai-saved-del" title="Delete this saved analysis" aria-label="Delete ${esc(a.name)}"><i class="fas fa-times"></i></button></li>`).join("") : '<li class="ai-saved-none">Nothing saved yet.</li>';
    }
    function loadTree(r) {
      startFen = r.fen; const parts = r.fen.split(" ");
      setTurn(parts[1]); ui.board.setPosition(parts[0], false);
      loading = r;
      if (mode === "play") startPlay(); else setMode("play");
    }
    box.addEventListener("click", async (e) => {
      const b = e.target.closest("button"); if (!b) return;
      const v = b.dataset.v;
      if (v === "promote") {
        const p = findPath(root, cur.id) || [];
        for (let i = 1; i < p.length; i++) { const kids = p[i - 1].children, k = kids.indexOf(p[i]); if (k > 0) { kids.splice(k, 1); kids.unshift(p[i]); } }
        refresh(); say("Made this the main line."); track("ai_var_promote", {});
      }
      if (v === "cut" && cur !== root) { const par = parentOf(cur); par.children = par.children.filter((c) => c !== cur); goNode(par); say("Deleted."); }
      if (v === "copy") { try { await navigator.clipboard.writeText(pgnText()); say("PGN copied."); } catch (err) { vt.pgn.value = pgnText(); b.closest(".ai-vtools").querySelector("details").open = true; vt.pgn.select(); say("The PGN is in the box below: copy it from there."); } track("ai_pgn", { act: "copy" }); }
      if (v === "dl") {
        const url = URL.createObjectURL(new Blob([pgnText()], { type: "application/x-chess-pgn" }));
        const a = document.createElement("a"); a.href = url; a.download = "chessdepth-analysis.pgn"; document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(url), 2000);
        track("ai_pgn", { act: "download" });
      }
      if (v === "save") {
        const name = (window.prompt("Name this analysis", "Analysis " + new Date().toLocaleDateString("en-GB", { day: "numeric", month: "short" })) || "").trim();
        if (!name) return;
        const all = store.get(); all.unshift({ name: name.slice(0, 60), date: new Date().toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" }), tree: strip(root) });
        if (!store.set(all.slice(0, 50))) { say("Couldn't save: this browser blocks storage."); return; }
        renderSaved(); say("Saved. Find it under Saved analyses."); track("ai_saved", {});
      }
      if (b.dataset.open != null) { const a = store.get()[Number(b.dataset.open)]; if (a) { loadTree(revive(a.tree)); say(`Opened "${a.name}".`); } }
      if (b.dataset.del != null) { const all = store.get(); const a = all[Number(b.dataset.del)]; if (a && window.confirm(`Delete "${a.name}"?`)) { all.splice(Number(b.dataset.del), 1); store.set(all); renderSaved(); } }
      if (v === "import") {
        const games = parsePgn(vt.pgn.value || "");
        const g = games.find((x) => x.root.children.length || x.root.fen !== START);
        if (!g) { say("That PGN couldn't be read. Check it and try again."); return; }
        loadTree(revive(strip(g.root))); vt.pgn.value = ""; say("PGN loaded. Step through it with the arrows."); track("ai_pgn", { act: "import" });
      }
    });
    renderSaved();
  })();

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
      ui.lines.classList.remove("is-busy"); ui.deeper.disabled = true; if (ui.why) ui.why.innerHTML = "";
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
        if (ui.why) { const why = res[0] ? explainMove(Chess, fen, res[0].move, res[0].pv || [], res[0].score || {}) : [];
          ui.why.innerHTML = why.length ? `<p class="ai-why-h"><i class="fas fa-lightbulb" aria-hidden="true"></i> Why ${lineSan(fen, [res[0].move], 1).split(" ")[0].replace(/^\d+\.+/, "")}?</p><ul>` + why.map((t) => `<li>${t}</li>`).join("") + "</ul>" : ""; }
        track("ai_analyse_eval", { deep: !!ms });
      } catch (e) { if (id === runId) ui.verdict.textContent = "The engine didn't answer. Press Think longer to try again."; }
      finally { if (id === runId) { ui.lines.classList.remove("is-busy"); ui.deeper.disabled = false; } }
    }, ms ? 0 : 250);
  }
  ui.lines.addEventListener("click", (e) => {
    const b = e.target.closest("[data-uci]"); if (!b) return;
    const u = b.dataset.uci; if (ab.play(u)) addMove(u); track("ai_line_click", {});
  });

  buildPalette(); setTool("hand");
  return { setMode, get mode() { return mode; }, get fen() { return mode === "play" && cur ? cur.fen : getFen(); } };
}
