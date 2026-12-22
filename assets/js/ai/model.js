// DepthVision - square classifier, run in the browser (no uploads, no libraries).
// Network: 4 conv layers (3x3, ReLU, max-pool) + 2 dense layers, 32x32 grayscale input, 13 classes.
// Three sets of weights with the same layout (float16 .bin, described by a .json):
//   model2 (v0.7: trained on 34 piece styles, book diagrams, photographed pages and textured boards) is used on its own to line up the grid;
//   model3 (v0.9 Knight: model2 fine-tuned on 480,000 more squares with arrows, circles, move dots, check glows,
//          board textures, coordinates and phone-style downscaling) and model (v0.2) join it for the final read,
//          which averages all three.
// orient (v0.9 Knight) reads the board's coordinates from the four corner squares to tell which side is at the bottom.
export const CLASSES = [".", "P", "N", "B", "R", "Q", "K", "p", "n", "b", "r", "q", "k"];
let W = null, W_OLD = null, W_MAIN = null, W_ORI = null;

function f16(u) { // IEEE half -> float
  const s = (u & 0x8000) ? -1 : 1, e = (u >> 10) & 0x1f, m = u & 0x3ff;
  if (e === 0) return s * Math.pow(2, -14) * (m / 1024);
  if (e === 31) return m ? NaN : s * Infinity;
  return s * Math.pow(2, e - 15) * (1 + m / 1024);
}
async function loadWeights(base, name) {
  const [meta, buf] = await Promise.all([
    fetch(base + name + ".json", { cache: "no-cache" }).then((r) => r.json()),
    fetch(base + name + ".bin", { cache: "no-cache" }).then((r) => r.arrayBuffer()),
  ]);
  const u16 = new Uint16Array(buf); const out = {};
  for (const t of meta.tensors) {
    const a = new Float32Array(t.size);
    for (let i = 0; i < t.size; i++) a[i] = f16(u16[t.offset + i]);
    out[t.name] = { data: a, shape: t.shape };
  }
  return out;
}
export async function loadModel(base = "/assets/ai/") {
  if (W) return W;
  const [neu, old, main, ori] = await Promise.all(["model2", "model", "model3", "orient"].map((n) => loadWeights(base, n).catch(() => null)));
  if (!neu && !old) throw new Error("no model");
  W = neu || old; W_OLD = neu && old ? old : null;   // with only one file available, use it alone
  W_MAIN = main; W_ORI = ori;   // v0.9: the Knight network joins the final read; the coordinate reader is optional
  return W;
}
// conv 3x3, padding 1, then ReLU. input [C,H,W] -> [O,H,W]. The input is copied into a zero-padded
// buffer first, so the inner loop has no edge checks.
function conv(x, C, H, Wd, w, b, O) {
  const Wp = Wd + 2, Hp = H + 2, xp = new Float32Array(C * Hp * Wp);
  for (let c = 0; c < C; c++) for (let r = 0; r < H; r++) xp.set(x.subarray(c * H * Wd + r * Wd, c * H * Wd + (r + 1) * Wd), c * Hp * Wp + (r + 1) * Wp + 1);
  const y = new Float32Array(O * H * Wd);
  for (let o = 0; o < O; o++) {
    const yo = o * H * Wd; y.fill(b[o], yo, yo + H * Wd);
    for (let c = 0; c < C; c++) {
      const xc = c * Hp * Wp, wb = (o * C + c) * 9;
      const k0 = w[wb], k1 = w[wb + 1], k2 = w[wb + 2], k3 = w[wb + 3], k4 = w[wb + 4], k5 = w[wb + 5], k6 = w[wb + 6], k7 = w[wb + 7], k8 = w[wb + 8];
      for (let r = 0; r < H; r++) {
        let p = xc + r * Wp, q = yo + r * Wd;
        for (const end = q + Wd; q < end; q++, p++) {
          y[q] += k0 * xp[p] + k1 * xp[p + 1] + k2 * xp[p + 2] + k3 * xp[p + Wp] + k4 * xp[p + Wp + 1] + k5 * xp[p + Wp + 2] + k6 * xp[p + 2 * Wp] + k7 * xp[p + 2 * Wp + 1] + k8 * xp[p + 2 * Wp + 2];
        }
      }
    }
    for (let i = yo; i < yo + H * Wd; i++) if (y[i] < 0) y[i] = 0;
  }
  return y;
}
function pool(x, C, H, Wd) {
  const h = H >> 1, w = Wd >> 1, y = new Float32Array(C * h * w);
  for (let c = 0; c < C; c++) for (let r = 0; r < h; r++) for (let q = 0; q < w; q++) {
    const p = c * H * Wd + 2 * r * Wd + 2 * q;
    y[c * h * w + r * w + q] = Math.max(x[p], x[p + 1], x[p + Wd], x[p + Wd + 1]);
  }
  return y;
}
function dense(x, w, b, O, relu) {
  const I = x.length, y = new Float32Array(O);
  for (let o = 0; o < O; o++) { let s = b[o]; const wo = o * I; for (let i = 0; i < I; i++) s += w[wo + i] * x[i]; y[o] = relu && s < 0 ? 0 : s; }
  return y;
}
function forward(M, x) {   // layer sizes come from the weights, so wider networks run unchanged
  const ch = (n) => M[n].shape[0];
  let h = conv(x, 1, 32, 32, M.c1w.data, M.c1b.data, ch("c1w")); h = pool(h, ch("c1w"), 32, 32);
  h = conv(h, ch("c1w"), 16, 16, M.c2w.data, M.c2b.data, ch("c2w")); h = pool(h, ch("c2w"), 16, 16);
  h = conv(h, ch("c2w"), 8, 8, M.c3w.data, M.c3b.data, ch("c3w"));
  h = conv(h, ch("c3w"), 8, 8, M.c4w.data, M.c4b.data, ch("c4w")); h = pool(h, ch("c4w"), 8, 8);
  h = dense(h, M.f1w.data, M.f1b.data, ch("f1w"), true);
  return softmax(dense(h, M.f2w.data, M.f2b.data, 13, false));
}
function softmax(z) {
  let mx = -Infinity; for (const a of z) mx = Math.max(mx, a);
  let sum = 0; const p = Array.from(z, (a) => { const e = Math.exp(a - mx); sum += e; return e; });
  return p.map((a) => a / sum);
}
function normSquare(px, x, off) {   // per-square normalisation, as in training
  let m = 0; for (let i = 0; i < 1024; i++) m += px[i]; m /= 1024 * 255;
  let v = 0; for (let i = 0; i < 1024; i++) { const d = px[i] / 255 - m; v += d * d; }
  const sd = Math.sqrt(v / 1024) + 0.05;
  for (let i = 0; i < 1024; i++) x[off + i] = (px[i] / 255 - m) / sd;
}
// v0.9 Knight: the coordinate reader. Input: the four corner squares (top-left, top-right, bottom-left,
// bottom-right) at full size, each 64x64 = 4096 grey values. Output: [no coordinates, White at the bottom, Black at the bottom].
export function readOrientation(corners) {
  if (!W_ORI) return null;
  const M = W_ORI, N = 4096, x = new Float32Array(4 * N);
  corners.forEach((px, k) => {
    let m = 0; for (let i = 0; i < N; i++) m += px[i]; m /= N * 255;
    let v = 0; for (let i = 0; i < N; i++) { const d = px[i] / 255 - m; v += d * d; }
    const sd = Math.sqrt(v / N) + 0.05; for (let i = 0; i < N; i++) x[k * N + i] = (px[i] / 255 - m) / sd;
  });
  let h = conv(x, 4, 64, 64, M.c1w.data, M.c1b.data, 16); h = pool(h, 16, 64, 64);
  h = conv(h, 16, 32, 32, M.c2w.data, M.c2b.data, 32); h = pool(h, 32, 32, 32);
  h = conv(h, 32, 16, 16, M.c3w.data, M.c3b.data, 32); h = pool(h, 32, 16, 16);
  h = conv(h, 32, 8, 8, M.c4w.data, M.c4b.data, 32); h = pool(h, 32, 8, 8);
  h = dense(h, M.f1w.data, M.f1b.data, 64, true);
  return softmax(dense(h, M.f2w.data, M.f2b.data, 3, false));
}
// px: Float32Array(1024) of raw grayscale 0..255 -> probabilities for the 13 classes.
// both = false: the newer network alone (fast; used while lining up the grid). both = true: average of the two.
export function classify(px, both = false) {
  const x = new Float32Array(1024); normSquare(px, x, 0);
  const p = forward(W, x);
  if (!both) return p;
  const nets = [W_OLD, W_MAIN].filter(Boolean);
  if (!nets.length) return p;
  const all = [p, ...nets.map((N) => forward(N, x))];
  return p.map((_, i) => all.reduce((s, q) => s + q[i], 0) / all.length);
}
