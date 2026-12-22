// DepthVision (ChessDepth AI) - turn a screenshot or diagram into a board and a FEN, entirely in the browser.
import { loadModel, classify, readOrientation, CLASSES } from "./model.js";
import { decide } from "./decide.js";
import { explainMove } from "./explain.js";
import { toGray, findBoards } from "./detect.js";
import { Chess } from "https://cdn.jsdelivr.net/npm/chess.js@1.0.0/dist/esm/chess.js";
import { initAnalysis } from "./analysis.js";

const $ = (id) => document.getElementById(id);
const ui = {
  drop: $("ai-drop"), file: $("ai-file"), work: $("ai-work"), src: $("ai-src"), status: $("ai-status"),
  board: $("ai-board"), fen: $("ai-fen"), copy: $("ai-copy"), lichess: $("ai-lichess"), editor: $("ai-editor"),
  flip: $("ai-flip"), swap: $("ai-swap"), turnW: $("ai-turn-w"), turnB: $("ai-turn-b"), adjust: $("ai-adjust"), unsure: $("ai-unsure"),
  again: $("ai-again"), good: $("ai-good"), bad: $("ai-bad"), fb: $("ai-feedback"),
  issue: $("ai-issue"), best: $("ai-best"), bestOut: $("ai-best-out"), link: $("ai-link"), cam: $("ai-cam"),
  send: $("ai-send"), sendBtn: $("ai-send-btn"), sendMsg: $("ai-send-msg"), srcCol: $("ai-src-col"),
  bm: $("ai-bm"), bmMove: $("ai-bm-move"), bmEval: $("ai-bm-eval"), bmFill: $("ai-bm-fill"), bmLine: $("ai-bm-line"), bmWhy: $("ai-bm-why"), arrow: $("ai-arrow-line"),
};
const VERSION = "v0.9";
const tick = () => new Promise((r) => setTimeout(r, 0));
const track = (n, p) => { try { if (typeof window.gtag === "function") window.gtag("event", n, p || {}); } catch (e) { /* ignore */ } };
let img = null, box = null, turn = "w", whiteBottom = true, edited = false, scaleShown = 1, drawing = null;
let lastCrops = null, lastRead = "", runId = 0, boards = [], boardIdx = 0;
const modelReady = loadModel().catch((e) => { console.error(e); return null; });

// ---------- input: upload, drop, paste, examples ----------
ui.file.addEventListener("change", () => { if (ui.file.files[0]) readFile(ui.file.files[0], "upload"); ui.file.value = ""; });
if (ui.cam) ui.cam.addEventListener("change", () => { if (ui.cam.files[0]) readFile(ui.cam.files[0], "camera"); ui.cam.value = ""; });
["dragenter", "dragover"].forEach((t) => ui.drop.addEventListener(t, (e) => { e.preventDefault(); ui.drop.classList.add("is-over"); }));
["dragleave", "drop"].forEach((t) => ui.drop.addEventListener(t, (e) => { e.preventDefault(); ui.drop.classList.remove("is-over"); }));
ui.drop.addEventListener("drop", (e) => { const f = [...(e.dataTransfer.files || [])].find((x) => x.type.startsWith("image/")); if (f) readFile(f, "drop"); });
document.addEventListener("paste", (e) => {
  const it = [...(e.clipboardData ? e.clipboardData.items : [])].find((x) => x.type.startsWith("image/"));
  if (it) { e.preventDefault(); readFile(it.getAsFile(), "paste"); }
});
document.querySelectorAll("[data-example]").forEach((b) => b.addEventListener("click", () => loadUrl(b.dataset.example, "example")));
ui.again.addEventListener("click", () => { if (AN.mode === "play") AN.setMode("setup"); runId++; history.replaceState(null, "", location.pathname); ui.work.classList.add("hidden"); ui.drop.classList.remove("hidden"); (ui.drop.closest(".ai-v2-card") || ui.drop).scrollIntoView({ block: "start", behavior: "smooth" }); });

function readFile(f, how) {
  if (AN.mode === "play") AN.setMode("setup");
  if (!f || !f.type.startsWith("image/")) return say("Please choose an image file (PNG, JPG or WebP).", "bad");
  const url = URL.createObjectURL(f); loadUrl(url, how);
}
function loadUrl(url, how) {
  const im = new Image();
  im.onload = () => { img = im; track("ai_image", { how }); run(); };
  im.onerror = () => say("That image couldn't be opened. Try a PNG or JPG screenshot.", "bad");
  im.src = url;
}
function say(t, kind) { ui.status.textContent = t; ui.status.className = "ai-status-line " + (kind || ""); }

// ---------- pipeline ----------
async function run(manualBox, keepBoards) {
  const id = ++runId;
  ui.drop.classList.add("hidden"); ui.work.classList.remove("hidden"); ui.srcCol.classList.remove("hidden"); edited = false; ui.fb.classList.remove("hidden");
  ui.good.disabled = false; ui.bad.disabled = false; ui.fb.querySelector("span").textContent = "Did it read the position correctly?";
  ui.send.classList.add("hidden"); clearMarks(); bmState("idle", "Reading the board first…");
  (ui.work.closest(".ai-v2-card") || ui.work).scrollIntoView({ block: "start", behavior: "smooth" });
  say("Step 1 of 3 · Finding the board…");
  await new Promise((r) => setTimeout(r, 20));
  // work on a copy at most 900px wide for detection
  const sc = Math.min(1, 900 / Math.max(img.naturalWidth, img.naturalHeight));
  const cw = Math.round(img.naturalWidth * sc), ch = Math.round(img.naturalHeight * sc);
  const cv = document.createElement("canvas"); cv.width = cw; cv.height = ch;
  const ctx = cv.getContext("2d", { willReadFrequently: true }); ctx.drawImage(img, 0, 0, cw, ch);
  if (!keepBoards) { boards = []; boardIdx = 0; }
  if (manualBox) box = manualBox;
  else {
    boards = findBoards(toGray(ctx, cw, ch), cw, ch).map((f) => ({ x: f.x / sc, y: f.y / sc, size: f.size / sc }));
    const found = boards[0] || null; box = found ? { ...found } : null;
    if (!box) {   // fall back: assume the image is (mostly) the board
      const s = Math.min(img.naturalWidth, img.naturalHeight);
      box = { x: (img.naturalWidth - s) / 2, y: (img.naturalHeight - s) / 2, size: s };
    }
  }
  drawSource(); showBoardPicker();
  const model = await modelReady;
  if (!model) return say("The recognition model couldn't load. Please refresh the page and try again.", "bad");
  say("Step 2 of 3 · Reading the pieces…"); await new Promise((r) => setTimeout(r, 20));
  const t0 = performance.now();
  let big = drawBoard(box), probs = readSquares(big);
  // 1) Line the grid up exactly: nudge and resize the box while the model gets more sure of what it sees.
  say("Step 2 of 3 · Lining up the squares…"); await tick();
  const fit = await refine(box, probs, !!manualBox, id);
  if (id !== runId) return;
  if (fit.changed) { box = fit.box; big = drawBoard(box); drawSource(); }
  // The final read uses both networks together.
  say("Step 2 of 3 · Reading the pieces…"); await tick();
  probs = readSquares(big, null, 0, 0, true);
  // 2) Second look at any square the model is unsure about, from four slightly shifted views.
  probs.forEach((p, i) => {
    if (Math.max(...p) >= 0.95) return;
    const L = p.map((v) => Math.log(v + 1e-6));
    for (const [dx, dy] of [[2, 0], [-2, 0], [0, 2], [0, -2]]) readSquares(big, [i], dx, dy, true)[0].forEach((v, k) => { L[k] += Math.log(v + 1e-6); });
    const e = L.map((v) => Math.exp(v / 5)), sum = e.reduce((a, c) => a + c, 0);
    probs[i] = e.map((v) => v / sum);
  });
  lastCrops = cropBytes(big);
  // v0.9: read the board's coordinates (if it shows any) from the four corner squares to tell which side is at the bottom
  const ori = readOrientation([0, 7, 56, 63].map((i) => fullCrop(big, i)));
  const res = decide(probs, ori);
  lastRead = res.pick.map((v) => CLASSES[v]).join("");
  whiteBottom = res.whiteBottom; turn = "w";
  showResult(res);
  const ms = Math.round(performance.now() - t0);
  track("ai_result", { pieces: res.count, unsure: res.unsure.length, ms, refined: fit.changed, version: VERSION, boards: boards.length, side: res.oriSource });
  const multi = boards.length > 1 ? `Diagram ${boardIdx + 1} of ${boards.length} (pick another under Your picture). ` : "";
  say(res.count ? `${multi}Board ready: ${res.count} pieces found${res.unsure.length ? `. Please check the orange squares.` : "."} Step 3 of 3 · Finding the best move…` : "No pieces found. Try drawing a box around the board.", res.count ? "ok" : "bad");
}

// the board area of the image, straightened to 512 x 512 (64 px per square)
function drawBoard(b) {
  const big = document.createElement("canvas"); big.width = big.height = 512;
  const bctx = big.getContext("2d", { willReadFrequently: true }); bctx.imageSmoothingEnabled = true; bctx.imageSmoothingQuality = "high";
  bctx.fillStyle = "#888"; bctx.fillRect(0, 0, 512, 512);
  bctx.drawImage(img, b.x, b.y, b.size, b.size, 0, 0, 512, 512);
  return big;
}
const sqCanvas = document.createElement("canvas"); sqCanvas.width = sqCanvas.height = 32;
const sqCtx = sqCanvas.getContext("2d", { willReadFrequently: true });
function grayCrop(big, i, dx = 0, dy = 0) {
  const r = i >> 3, c = i & 7;
  sqCtx.imageSmoothingEnabled = true; sqCtx.imageSmoothingQuality = "high";
  sqCtx.fillStyle = "#888"; sqCtx.fillRect(0, 0, 32, 32); sqCtx.drawImage(big, c * 64 + dx, r * 64 + dy, 64, 64, 0, 0, 32, 32);
  const d = sqCtx.getImageData(0, 0, 32, 32).data, px = new Float32Array(1024);
  for (let k = 0, j = 0; k < 1024; k++, j += 4) px[k] = 0.299 * d[j] + 0.587 * d[j + 1] + 0.114 * d[j + 2];
  return px;
}
// probabilities for the listed squares (all 64 by default), each downscaled the same way
// a whole square at full size (64x64 grey), for the coordinate reader
const fullCanvas = document.createElement("canvas"); fullCanvas.width = fullCanvas.height = 64;
const fullCtx = fullCanvas.getContext("2d", { willReadFrequently: true });
function fullCrop(big, i) {
  const r = i >> 3, c = i & 7; fullCtx.drawImage(big, c * 64, r * 64, 64, 64, 0, 0, 64, 64);
  const d = fullCtx.getImageData(0, 0, 64, 64).data, px = new Float32Array(4096);
  for (let k = 0, j = 0; k < 4096; k++, j += 4) px[k] = 0.299 * d[j] + 0.587 * d[j + 1] + 0.114 * d[j + 2];
  return px;
}
function readSquares(big, list, dx, dy, both) {
  const idx = list || Array.from({ length: 64 }, (_, i) => i);
  return idx.map((i) => classify(grayCrop(big, i, dx, dy), both));
}
function cropBytes(big) {
  const out = new Uint8Array(64 * 1024);
  for (let i = 0; i < 64; i++) { const px = grayCrop(big, i); for (let k = 0; k < 1024; k++) out[i * 1024 + k] = Math.round(px[k]); }
  return out;
}
// Fine-tune the box. A grid that is a few pixels off cuts pieces in half and confuses the model, so we try
// small shifts and size changes and keep any that make the model more confident (measured on the occupied
// squares plus a few empty ones). On our test screenshots this roughly doubles the number of perfect reads
// when the box starts 4% off.
async function refine(b0, P, manual, id) {
  const occ = [], emp = [];
  P.forEach((p, i) => { let b = 0; p.forEach((v, k) => { if (v > p[b]) b = k; }); (b ? occ : emp).push(i); });
  if (occ.length < 2) return { box: b0, changed: false };
  const spread = (a, n) => (a.length <= n ? a : Array.from({ length: n }, (_, k) => a[Math.floor((k * a.length) / n)]));
  const sub = spread(occ, 16).concat(spread(emp, 6));
  const score = (Q) => Q.reduce((s, p) => s + Math.log(Math.max(...p) + 1e-6), 0);
  let best = b0, bc = score(sub.map((i) => P[i])), changed = false;
  for (const step of manual ? [0.06, 0.03, 0.015] : [0.03, 0.015]) {
    for (let pass = 0; pass < 2; pass++) {
      const { x, y, size: s } = best; let got = false;
      const cands = [{ x: x + step * s, y, size: s }, { x: x - step * s, y, size: s }, { x, y: y + step * s, size: s }, { x, y: y - step * s, size: s }];
      for (const ds of [-step, step]) { const s1 = s * (1 + ds); cands.push({ x: x - (s1 - s) / 2, y: y - (s1 - s) / 2, size: s1 }); }
      for (const cd of cands) {
        const q = score(readSquares(drawBoard(cd), sub));
        if (q > bc + 0.05) { bc = q; best = cd; got = true; changed = true; }
        await tick(); if (id !== runId) return { box: b0, changed: false };
      }
      if (!got) break;
    }
  }
  return { box: best, changed };
}

// ---------- output ----------
const SQ = (i, wb) => { const r = Math.floor(i / 8), c = i % 8; return wb ? "abcdefgh"[c] + (8 - r) : "abcdefgh"[7 - c] + (r + 1); };
function showResult(res) {
  const pos = {};
  res.pick.forEach((v, i) => { if (v) { const ch = CLASSES[v]; pos[SQ(i, res.whiteBottom)] = (ch === ch.toUpperCase() ? "w" : "b") + ch.toUpperCase(); } });
  ui.board.orientation = res.whiteBottom ? "white" : "black";
  quiet = true; ui.board.setPosition(pos, false); setTimeout(() => { quiet = false; }, 0);
  ui.unsure.innerHTML = res.unsure.length ? `<i class="fas fa-search"></i> Please check: ${res.unsure.map((i) => `<b>${SQ(i, res.whiteBottom)}</b>`).join(", ")}` : "";
  updateFen();
  highlightUnsure(res.unsure.map((i) => SQ(i, res.whiteBottom)));
}
let lastUnsure = [];
function highlightUnsure(squares) {
  lastUnsure = squares;
  const sr = ui.board.shadowRoot; if (!sr) return;
  sr.querySelectorAll("[data-square]").forEach((el) => { el.style.boxShadow = squares.includes(el.dataset.square) ? "inset 0 0 0 3px rgba(234,88,12,.9)" : ""; });
}
function castling(pos) {
  let s = "";
  if (pos.e1 === "wK" && pos.h1 === "wR") s += "K"; if (pos.e1 === "wK" && pos.a1 === "wR") s += "Q";
  if (pos.e8 === "bK" && pos.h8 === "bR") s += "k"; if (pos.e8 === "bK" && pos.a8 === "bR") s += "q";
  return s || "-";
}
function updateFen() {
  const pos = ui.board.position || {};
  const placement = ui.board.fen ? ui.board.fen() : "";
  const fen = `${placement} ${turn} ${castling(pos)} - 0 1`;
  ui.fen.value = fen;
  const problem = issueWith(fen, pos); const ok = !problem;
  ui.issue.textContent = problem; ui.issue.classList.toggle("hidden", ok);
  ui.best.disabled = !ok; clearMarks();
  if (ok) scheduleBest(); else { bestId++; bmState("bad", problem); }
  ui.lichess.href = "https://lichess.org/analysis/standard/" + fen.replace(/ /g, "_");
  ui.editor.href = "https://lichess.org/editor/" + fen.replace(/ /g, "_");
  ui.lichess.classList.toggle("is-disabled", !ok);
  ui.lichess.title = ok ? "" : problem;
  ui.turnW.setAttribute("aria-pressed", String(turn === "w")); ui.turnB.setAttribute("aria-pressed", String(turn === "b"));
}
// Why the position can't be analysed yet, in plain words ("" when it is fine).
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
function markSquares(list, colour) {
  const sr = ui.board.shadowRoot; if (!sr) return;
  sr.querySelectorAll("[data-square]").forEach((el) => { if (list.includes(el.dataset.square)) el.style.boxShadow = `inset 0 0 0 4px ${colour}`; });
}
function clearMarks() { lastUnsure = []; const sr = ui.board.shadowRoot; if (sr) sr.querySelectorAll("[data-square]").forEach((el) => { el.style.boxShadow = ""; }); }
// ---------- best move (Stockfish in the browser), shown automatically ----------
let bestId = 0, bestTimer = null, lastArrow = null;
function bmState(kind, note) {
  ui.bm.className = "ai-bm is-" + kind;
  if (kind !== "done") { ui.bmMove.textContent = kind === "think" ? "" : "–"; ui.bmEval.textContent = ""; ui.bmLine.textContent = ""; if (ui.bmWhy) ui.bmWhy.innerHTML = ""; ui.bmFill.style.width = "50%"; hideArrow(); }
  if (kind === "think") ui.bmMove.innerHTML = '<i class="fas fa-circle-notch fa-spin" aria-hidden="true"></i>';
  ui.bestOut.textContent = note || "";
}
function scheduleBest() { clearTimeout(bestTimer); bestTimer = setTimeout(() => analyse(1200), 350); }
async function analyse(ms) {
  const fen = ui.fen.value, id = ++bestId;
  bmState("think", ms > 2000 ? "Stockfish is thinking longer…" : "Stockfish is thinking…"); ui.best.disabled = true;
  try {
    const { bestMove } = await import("../lab/engine.js");
    const r = await bestMove(fen, ms);
    if (id !== bestId || fen !== ui.fen.value) return;
    if (!r.move || r.move === "(none)") { bmState("done"); ui.bmMove.textContent = "–"; ui.bestOut.textContent = new Chess(fen).isCheckmate() ? "It's checkmate: there is no move to find." : "No legal moves: it's stalemate."; return; }
    const g = new Chess(fen), mv = g.move({ from: r.move.slice(0, 2), to: r.move.slice(2, 4), promotion: r.move[4] });
    const sc = r.score || {}, sign = turn === "w" ? 1 : -1; let verdict, evalTxt, whiteShare;
    if (sc.mate != null) { const white = (sc.mate > 0) === (turn === "w"); verdict = `${white ? "White" : "Black"} mates in ${Math.abs(sc.mate)}`; evalTxt = `M${Math.abs(sc.mate)}`; whiteShare = white ? 100 : 0; }
    else {
      const cp = (sc.cp || 0) * sign, a = Math.abs(cp), who = cp > 0 ? "White" : "Black";
      verdict = a < 30 ? "The position is equal" : a < 100 ? `${who} is slightly better` : a < 300 ? `${who} is clearly better` : `${who} is winning`;
      evalTxt = a < 5 ? "0.0" : `${cp > 0 ? "+" : ""}${(cp / 100).toFixed(1)}`;
      whiteShare = 50 + 50 * (2 / (1 + Math.exp(-cp / 250)) - 1);
    }
    // main line in SAN, numbered from the side to move
    const line = new Chess(fen), sans = [];
    for (const u of (r.pv || []).slice(0, 6)) { try { sans.push(line.move({ from: u.slice(0, 2), to: u.slice(2, 4), promotion: u[4] }).san); } catch (e) { break; } }
    let txt = "", n = 1, w = turn === "w";
    sans.forEach((m, k) => { if (w) txt += `${n}.${m} `; else { txt += k === 0 ? `${n}...${m} ` : `${m} `; n++; } w = !w; });
    bmState("done", verdict);
    ui.bmMove.textContent = mv.san; ui.bmEval.textContent = evalTxt; ui.bmFill.style.width = whiteShare.toFixed(1) + "%";
    ui.bmLine.textContent = sans.length > 1 ? "Line: " + txt.trim() : "";
    if (ui.bmWhy) { const why = explainMove(Chess, fen, r.move, r.pv || [], r.score || {});
      ui.bmWhy.innerHTML = why.length ? `<p class="ai-why-h"><i class="fas fa-lightbulb" aria-hidden="true"></i> Why ${mv.san}?</p><ul>` + why.map((t) => `<li>${t}</li>`).join("") + "</ul>" : ""; }
    clearMarks(); markSquares([mv.from, mv.to], "rgba(22,163,74,.85)"); showArrow(mv.from, mv.to);
    if (ui.status.className.includes("ok") && /Step 3/.test(ui.status.textContent)) say(ui.status.textContent.replace(/ Step 3 of 3 · Finding the best move…/, " Here is the best move."), "ok");
    track("ai_best_move", { auto: ms < 2000 });
  } catch (e) { if (id === bestId) bmState("bad", "Stockfish couldn't start in this browser. Use the Lichess button instead."); }
  finally { if (id === bestId) ui.best.disabled = !!issueWith(ui.fen.value, ui.board.position || {}); }
}
ui.best.addEventListener("click", () => { if (!ui.best.disabled) analyse(4000); });
function sqXY(sq) {
  const f = "abcdefgh".indexOf(sq[0]), r = Number(sq[1]) - 1, white = ui.board.orientation !== "black";
  return [((white ? f : 7 - f) + 0.5) * 100, ((white ? 7 - r : r) + 0.5) * 100];
}
function showArrow(from, to) {
  lastArrow = [from, to];
  const [x1, y1] = sqXY(from), [x2, y2] = sqXY(to), dx = x2 - x1, dy = y2 - y1, L = Math.hypot(dx, dy) || 1;
  const svg = ui.arrow.ownerSVGElement, bd = ui.board.shadowRoot && ui.board.shadowRoot.querySelector('[part~="board"]');
  if (bd) { const wr = svg.parentElement.getBoundingClientRect(), br = bd.getBoundingClientRect();
    Object.assign(svg.style, { left: (br.left - wr.left) + "px", top: (br.top - wr.top) + "px", width: br.width + "px", height: br.height + "px" }); }
  const a = ui.arrow; a.setAttribute("x1", x1 + dx / L * 18); a.setAttribute("y1", y1 + dy / L * 18); a.setAttribute("x2", x2 - dx / L * 34); a.setAttribute("y2", y2 - dy / L * 34); a.setAttribute("opacity", ".8");
}
function hideArrow() { lastArrow = null; if (ui.arrow) ui.arrow.setAttribute("opacity", "0"); }
ui.link.addEventListener("click", async () => {
  const url = location.origin + "/ai/?fen=" + encodeURIComponent(ui.fen.value);
  try { await navigator.clipboard.writeText(url); ui.link.innerHTML = '<i class="fas fa-check"></i> Link copied'; } catch (e) { ui.fen.value = url; ui.fen.select(); ui.link.innerHTML = "Link is in the box: copy it"; return; }
  setTimeout(() => { ui.link.innerHTML = '<i class="fas fa-link"></i> Copy link'; }, 1500); track("ai_copy_link", {});
});
// Open a shared position: /ai/?fen=...
(async () => {
  const f = new URLSearchParams(location.search).get("fen"); if (!f) return;
  try { new Chess(f); } catch (e) { return; }
  await customElements.whenDefined("chess-board");
  ui.drop.classList.add("hidden"); ui.work.classList.remove("hidden"); ui.srcCol.classList.add("hidden"); ui.fb.classList.add("hidden");
  turn = f.split(" ")[1] === "b" ? "b" : "w"; ui.board.orientation = turn === "b" ? "black" : "white";
  quiet = true; ui.board.setPosition(f.split(" ")[0], false); setTimeout(() => { quiet = false; updateFen(); }, 0);
  say("Shared position. Drag pieces to edit it, or upload your own image with \"New image\".", "ok");
})();

// Opt-in training example: the 64 small grey squares cut from the board plus the corrected position.
// Nothing is sent unless the visitor presses the button.
ui.sendBtn.addEventListener("click", async () => {
  if (!lastCrops) return;
  ui.sendBtn.disabled = true; ui.sendMsg.textContent = "Sending…";
  try {
    const pos = ui.board.position || {}, wb = whiteBottom; let fixed = "";
    for (let i = 0; i < 64; i++) { const p = pos[SQ(i, wb)]; fixed += p ? (p[0] === "w" ? p[1] : p[1].toLowerCase()) : "."; }
    let bin = ""; for (let i = 0; i < lastCrops.length; i += 8192) bin += String.fromCharCode.apply(null, lastCrops.subarray(i, i + 8192));
    const V = "10.12.2";
    const [{ firebaseConfig }, appMod, fs] = await Promise.all([import("../firebase-config.js"),
      import(`https://www.gstatic.com/firebasejs/${V}/firebase-app.js`), import(`https://www.gstatic.com/firebasejs/${V}/firebase-firestore.js`)]);
    const app = appMod.getApps().length ? appMod.getApp() : appMod.initializeApp(firebaseConfig);
    await fs.addDoc(fs.collection(fs.getFirestore(app), "aiExamples"), { v: VERSION, px: btoa(bin), read: lastRead, fixed, wb, at: fs.serverTimestamp() });
    ui.sendMsg.textContent = "Sent. Thank you! This example will be used to train the next version."; track("ai_example_sent", { changed: fixed !== lastRead });
  } catch (e) { ui.sendBtn.disabled = false; ui.sendMsg.textContent = "That couldn't be sent just now. You can send the image on WhatsApp instead (button at the bottom of the page)."; }
});

let quiet = false; // setPosition from the model also fires "change"; only user edits count
ui.board.addEventListener("change", () => { if (quiet) return; edited = true; hideArrow(); setTimeout(() => { updateFen(); highlightUnsure([]); ui.unsure.textContent = ""; }, 0); });
ui.turnW.addEventListener("click", () => { turn = "w"; updateFen(); });
ui.turnB.addEventListener("click", () => { turn = "b"; updateFen(); });
// Flip board: only turns the view. The position, the FEN and the best move stay the same.
ui.flip.addEventListener("click", () => {
  const mv = lastArrow, un = lastUnsure.slice();
  clearMarks(); ui.board.orientation = ui.board.orientation === "white" ? "black" : "white";
  setTimeout(() => {   // the squares are redrawn first, then the marks go back on
    if (mv) { markSquares(mv, "rgba(22,163,74,.85)"); showArrow(mv[0], mv[1]); } else highlightUnsure(un);
  }, 60);
  track("ai_flip", {});
});
// Swap sides: the picture was read from the wrong side, so every piece moves to the opposite square (a1 <-> h8).
ui.swap.addEventListener("click", () => {
  const pos = ui.board.position || {}, np = {};
  for (const [sq, p] of Object.entries(pos)) np["abcdefgh"[7 - "abcdefgh".indexOf(sq[0])] + (9 - Number(sq[1]))] = p;
  whiteBottom = !whiteBottom;
  quiet = true; ui.board.orientation = ui.board.orientation === "white" ? "black" : "white";
  ui.board.setPosition(np, false); setTimeout(() => { quiet = false; }, 0);
  edited = true; updateFen(); highlightUnsure([]); ui.unsure.textContent = ""; track("ai_swap_sides", {});
});
ui.copy.addEventListener("click", async () => {
  try { await navigator.clipboard.writeText(ui.fen.value); ui.copy.innerHTML = '<i class="fas fa-check"></i> Copied'; }
  catch (e) { ui.fen.select(); document.execCommand && document.execCommand("copy"); ui.copy.innerHTML = '<i class="fas fa-check"></i> Copied'; }
  setTimeout(() => { ui.copy.innerHTML = '<i class="far fa-copy"></i> Copy FEN'; }, 1500);
  track("ai_copy_fen", {});
});
ui.lichess.addEventListener("click", (e) => { if (ui.lichess.classList.contains("is-disabled")) { e.preventDefault(); say("Add exactly one white king and one black king first.", "bad"); } else track("ai_open_lichess", { edited }); });
ui.good.addEventListener("click", () => { track("ai_feedback", { correct: true, edited }); ui.good.disabled = ui.bad.disabled = true; ui.fb.querySelector("span").textContent = "Thanks for the feedback!"; });
ui.bad.addEventListener("click", () => {
  track("ai_feedback", { correct: false, edited }); ui.good.disabled = ui.bad.disabled = true; ui.fb.querySelector("span").textContent = "Thanks for telling us.";
  if (lastCrops) { ui.send.classList.remove("hidden"); ui.sendBtn.disabled = false; ui.sendMsg.textContent = ""; }
});

// ---------- several diagrams on one page: let the visitor pick one ----------
function showBoardPicker() {
  let el = document.getElementById("ai-boards");
  if (!el) { el = document.createElement("div"); el.id = "ai-boards"; el.className = "ai-boards"; ui.src.parentElement.insertAdjacentElement("beforebegin", el); }
  if (boards.length < 2) { el.classList.add("hidden"); el.innerHTML = ""; return; }
  el.classList.remove("hidden"); if (ui.srcCol && "open" in ui.srcCol) ui.srcCol.open = true;
  el.innerHTML = `<span>${boards.length} diagrams found. Read:</span>` + boards.map((_, k) => `<button type="button" class="ai-board-pick${k === boardIdx ? " is-on" : ""}" data-k="${k}" aria-pressed="${k === boardIdx}">${k + 1}</button>`).join("");
  el.querySelectorAll("button").forEach((b) => b.addEventListener("click", () => {
    const k = +b.dataset.k; if (k === boardIdx) return;
    boardIdx = k; track("ai_board_pick", { k, n: boards.length }); run({ ...boards[k] }, true);
  }));
}

// ---------- source image with the board box; draw a new box by dragging ----------
function drawSource() {
  const maxW = ui.src.parentElement.clientWidth || 480;
  scaleShown = Math.min(1, maxW / img.naturalWidth, 520 / img.naturalHeight);
  ui.src.width = Math.round(img.naturalWidth * scaleShown); ui.src.height = Math.round(img.naturalHeight * scaleShown);
  const ctx = ui.src.getContext("2d"); ctx.drawImage(img, 0, 0, ui.src.width, ui.src.height);
  if (boards.length > 1) boards.forEach((b, k) => {   // the other diagrams, numbered
    if (k === boardIdx) return;
    ctx.strokeStyle = "rgba(37,99,235,.8)"; ctx.lineWidth = 2; ctx.setLineDash([6, 4]);
    ctx.strokeRect(b.x * scaleShown, b.y * scaleShown, b.size * scaleShown, b.size * scaleShown); ctx.setLineDash([]);
    ctx.fillStyle = "rgba(37,99,235,.9)"; ctx.fillRect(b.x * scaleShown, b.y * scaleShown, 22, 22);
    ctx.fillStyle = "#fff"; ctx.font = "bold 14px sans-serif"; ctx.fillText(String(k + 1), b.x * scaleShown + 7, b.y * scaleShown + 16);
  });
  if (box) {
    ctx.strokeStyle = "#16a34a"; ctx.lineWidth = 3;
    ctx.strokeRect(box.x * scaleShown, box.y * scaleShown, box.size * scaleShown, box.size * scaleShown);
    ctx.lineWidth = 1; ctx.strokeStyle = "rgba(22,163,74,.6)";
    for (let k = 1; k < 8; k++) {
      const s = box.size * scaleShown / 8;
      ctx.beginPath(); ctx.moveTo(box.x * scaleShown + k * s, box.y * scaleShown); ctx.lineTo(box.x * scaleShown + k * s, (box.y + box.size) * scaleShown); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(box.x * scaleShown, box.y * scaleShown + k * s); ctx.lineTo((box.x + box.size) * scaleShown, box.y * scaleShown + k * s); ctx.stroke();
    }
  }
}
ui.adjust.addEventListener("click", () => { ui.src.classList.add("is-drawing"); say("Drag a square around the board, from one corner to the opposite corner.", ""); });
ui.src.addEventListener("pointerdown", (e) => {
  if (!ui.src.classList.contains("is-drawing")) return;
  const r = ui.src.getBoundingClientRect(); drawing = { x: e.clientX - r.left, y: e.clientY - r.top }; ui.src.setPointerCapture(e.pointerId);
});
ui.src.addEventListener("pointermove", (e) => {
  if (!drawing) return;
  const r = ui.src.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top;
  const s = Math.max(Math.abs(x - drawing.x), Math.abs(y - drawing.y));
  const bx = { x: Math.min(drawing.x, drawing.x + Math.sign(x - drawing.x) * s), y: Math.min(drawing.y, drawing.y + Math.sign(y - drawing.y) * s), size: s };
  box = { x: bx.x / scaleShown, y: bx.y / scaleShown, size: bx.size / scaleShown }; drawSource();
});
ui.src.addEventListener("pointerup", () => {
  if (!drawing) return; drawing = null; ui.src.classList.remove("is-drawing");
  if (box && box.size * scaleShown > 40) { track("ai_manual_box", {}); run(box); }
});
window.addEventListener("resize", () => { if (img && !ui.work.classList.contains("hidden")) drawSource(); });

// ---------- Set up tools and the interactive Analyse board ----------
const AN = initAnalysis({ getFen: () => ui.fen.value, setTurn: (t) => { turn = t; }, onSetup: () => updateFen() });
const goPlay = document.getElementById("ai-go-play");
if (goPlay) goPlay.addEventListener("click", () => { if (AN.setMode("play")) track("ai_analyse_mode", { from: "best_move" }); });
