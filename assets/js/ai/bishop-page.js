// DepthVision v1.0 Bishop preview page: photo in, position out. All work happens in the browser.

import { loadNet, findBoard, labellings, cameraFrom, squareBoxes, cropSquares, readSquare, sideScore, relabel, fitH, applyH } from "./bishop.js";
const GLYPH = { P: "♙", N: "♘", B: "♗", R: "♖", Q: "♕", K: "♔", p: "♟", n: "♞", b: "♝", r: "♜", q: "♛", k: "♚" };
const SOLID = { P: "♟", N: "♞", B: "♝", R: "♜", Q: "♛", K: "♚" };
const CLS = ".PNBRQKpnbrqk";
const $ = (id) => document.getElementById(id);
let FIND, READ, photo = null, pw = 0, ph = 0, quad = null, probs0 = null, L = null, k = 0, labels = null, unsure = [], sel = -1, drag = -1, shownScale = 1;

Promise.all([loadNet("/assets/ai/bishop-find"), loadNet("/assets/ai/bishop-read")]).then(([f, r]) => {
  FIND = f; READ = r; $("status").textContent = "Ready. Choose a photo of a real board.";
}).catch(() => say("The networks couldn't load. Please refresh the page.", true));

$("file").addEventListener("change", () => {
  const f = $("file").files[0]; if (!f) return;
  const im = new Image(); im.onload = () => start(im); im.onerror = () => say("That file could not be opened as a picture.", true);
  im.src = URL.createObjectURL(f); $("file").value = "";
});
function say(t, bad) { $("status").textContent = t; $("status").className = "status" + (bad ? " bad" : ""); }
const tick = () => new Promise((r) => setTimeout(r, 20));

async function start(im) {
  // work at most 768 px on the long side, like the test photos
  const s = Math.min(1, 768 / Math.max(im.naturalWidth, im.naturalHeight));
  pw = Math.round(im.naturalWidth * s); ph = Math.round(im.naturalHeight * s);
  photo = document.createElement("canvas"); photo.width = pw; photo.height = ph;
  photo.getContext("2d").drawImage(im, 0, 0, pw, ph);
  quad = null; draw(); say("Finding the board…"); await tick();
  const t0 = performance.now();
  quad = findBoard(FIND, photo, pw, ph);
  const t1 = performance.now();
  if (!quad) { say("No board found. Drag the corners by hand: tap the four board corners in order.", true); quad = [[pw * .2, ph * .8], [pw * .8, ph * .8], [pw * .8, ph * .3], [pw * .2, ph * .3]]; }
  draw(); await read(t1 - t0);
}
async function read(findMs) {
  say("Reading the pieces…"); await tick();
  const t0 = performance.now();
  L = labellings(quad);
  const proj = cameraFrom(L[0], pw, ph), boxes = squareBoxes(proj), crops = cropSquares(photo, boxes, READ.meta.norm);
  probs0 = crops.map((px) => readSquare(READ, px));
  const lab0 = probs0.map((p) => p.indexOf(Math.max(...p)));
  const scores = L.map((Lk) => sideScore(relabel(lab0, L[0], Lk)));
  k = scores.indexOf(Math.max(...scores));
  show();
  const ms = performance.now() - t0;
  $("meta").textContent = `Board found in ${findMs ? Math.round(findMs) + " ms" : "-"}, pieces read in ${Math.round(ms)} ms.`;
  say("Done. Check the orange squares.");
  $("turn").disabled = $("copy").disabled = false;
}
function show() {
  const map = relabel([...Array(64).keys()], L[0], L[k]);   // square under labelling k -> square index under labelling 0
  const P = map.map((i) => probs0[i]);
  labels = legal(P); unsure = P.map((p, i) => p[labels[i]] < .7);
  renderBoard(); draw();
}
// make the reading look like a real position: one king a side, no pawns on the first or last rank,
// at most eight pawns a side (the least sure extras take their second choice)
function legal(P) {
  const best = (p, not) => { let b = -1; p.forEach((v, c) => { if (!not.includes(c) && (b < 0 || v > p[b])) b = c; }); return b; };
  const lab = P.map((p) => best(p, []));
  lab.forEach((c, i) => { const r = i >> 3; if ((c === 1 || c === 7) && (r === 0 || r === 7)) lab[i] = best(P[i], [1, 7, 6, 12]); });
  for (const pw of [1, 7]) {
    const idx = lab.map((c, i) => (c === pw ? i : -1)).filter((i) => i >= 0).sort((a, b) => P[b][pw] - P[a][pw]);
    idx.slice(8).forEach((i) => { lab[i] = best(P[i], [pw]); });
  }
  for (const kg of [6, 12]) {
    const idx = lab.map((c, i) => (c === kg ? i : -1)).filter((i) => i >= 0).sort((a, b) => P[b][kg] - P[a][kg]);
    idx.slice(1).forEach((i) => { lab[i] = best(P[i], [kg, 6, 12]); });
    if (!idx.length) {
      let bi = -1; lab.forEach((c, i) => { if (c && c !== 6 && c !== 12 && (kg === 6 ? c <= 6 : c > 6) && (bi < 0 || P[i][kg] > P[bi][kg])) bi = i; });
      if (bi >= 0) lab[bi] = kg;
    }
  }
  return lab;
}
function renderBoard() {
  const wrap = $("boardWrap"), b = document.createElement("div"); b.className = "board";
  for (let row = 0; row < 8; row++) for (let f = 0; f < 8; f++) {
    const r = 7 - row, i = r * 8 + f, c = CLS[labels[i]], d = document.createElement("div");
    d.className = "sq " + ((r + f) % 2 ? "l" : "d") + (unsure[i] ? " unsure" : ""); d.dataset.i = i;
    d.setAttribute("role", "button"); d.setAttribute("aria-label", "abcdefgh"[f] + (r + 1) + (c === "." ? " empty" : " " + c));
    if (c !== ".") { const s = document.createElement("span"); const white = c === c.toUpperCase(); s.className = white ? "pc-w" : "pc-b"; s.textContent = white ? SOLID[c] : GLYPH[c]; d.appendChild(s); }
    if (f === 0) { const co = document.createElement("span"); co.className = "co"; co.textContent = r + 1; d.appendChild(co); }
    d.addEventListener("click", () => { sel = i; buildPalette(); });
    b.appendChild(d);
  }
  wrap.replaceChildren(b); $("fen").value = toFen();
}
function buildPalette() {
  const p = $("palette"); p.replaceChildren(); p.classList.add("on");
  for (const c of CLS) {
    const bt = document.createElement("button"); bt.type = "button";
    bt.textContent = c === "." ? "×" : (c === c.toUpperCase() ? GLYPH[c] : GLYPH[c]); bt.title = c === "." ? "Empty" : c;
    bt.addEventListener("click", () => { labels[sel] = CLS.indexOf(c); unsure[sel] = false; p.classList.remove("on"); renderBoard(); });
    p.appendChild(bt);
  }
}
function toFen() {
  const rows = [];
  for (let r = 7; r >= 0; r--) { let s = "", e = 0; for (let f = 0; f < 8; f++) { const c = CLS[labels[r * 8 + f]]; if (c === ".") e++; else { if (e) s += e; e = 0; s += c; } } if (e) s += e; rows.push(s); }
  return rows.join("/") + " w - - 0 1";
}
$("turn").addEventListener("click", () => { k = (k + 1) % 4; show(); });
$("copy").addEventListener("click", async () => { try { await navigator.clipboard.writeText($("fen").value); say("FEN copied."); } catch (e) { $("fen").select(); say("Select the FEN and copy it."); } });

function draw() {
  const cv = $("photo"); if (!photo) return;
  const maxW = cv.parentElement.clientWidth - 28; shownScale = Math.min(1, maxW / pw);
  cv.width = pw; cv.height = ph; const ctx = cv.getContext("2d"); ctx.drawImage(photo, 0, 0);
  if (!quad) return;
  const H = fitH([[0, 0], [8, 0], [8, 8], [0, 8]], L ? L[k] : quad);
  ctx.strokeStyle = "rgba(22,163,74,.75)"; ctx.lineWidth = 1.2;
  for (let t = 0; t <= 8; t++) {
    for (const [a, b] of [[[t, 0], [t, 8]], [[0, t], [8, t]]]) { const p = applyH(H, ...a), q = applyH(H, ...b); ctx.beginPath(); ctx.moveTo(...p); ctx.lineTo(...q); ctx.stroke(); }
  }
  ctx.strokeStyle = "#16a34a"; ctx.lineWidth = 3; ctx.beginPath(); quad.forEach((p, i) => (i ? ctx.lineTo(...p) : ctx.moveTo(...p))); ctx.closePath(); ctx.stroke();
  quad.forEach((p) => { ctx.beginPath(); ctx.arc(p[0], p[1], 9, 0, 2 * Math.PI); ctx.fillStyle = "rgba(255,255,255,.9)"; ctx.fill(); ctx.lineWidth = 3; ctx.strokeStyle = "#16a34a"; ctx.stroke(); });
  if (L) { const a1 = applyH(H, .5, .5); ctx.fillStyle = "#1f2547"; ctx.font = "bold 15px system-ui"; ctx.fillText("a1", a1[0] - 8, a1[1] + 5); }
}
const toImg = (e) => { const r = $("photo").getBoundingClientRect(); return [(e.clientX - r.left) * pw / r.width, (e.clientY - r.top) * ph / r.height]; };
$("photo").addEventListener("pointerdown", (e) => {
  if (!quad) return; const [x, y] = toImg(e), r = 24 * pw / $("photo").getBoundingClientRect().width;
  drag = quad.findIndex((p) => Math.hypot(p[0] - x, p[1] - y) < r);
  if (drag >= 0) { $("photo").setPointerCapture(e.pointerId); e.preventDefault(); }
});
$("photo").addEventListener("pointermove", (e) => { if (drag < 0) return; quad[drag] = toImg(e); L = null; draw(); });
$("photo").addEventListener("pointerup", () => { if (drag < 0) return; drag = -1; read(0); });
window.addEventListener("resize", draw);
