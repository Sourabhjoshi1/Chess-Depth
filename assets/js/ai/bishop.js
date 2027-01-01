// DepthVision v1.0 Bishop - reads photos of real 3D boards, in the browser (no uploads, no libraries).
// Step 1, board finder: a small encoder-decoder marks the four outer corners of the 8x8 grid and its
//   81 grid points on a 32x32 map; four corners are picked, then the fit is refined on the grid points.
// Step 2, camera: from the board outline the camera's focal length and pose are worked out, so each
//   square's column (the square plus the height of a king) can be cut out of the photo.
// Step 3, square reader: each 60x40 crop is classified into 13 classes (empty or one of 12 pieces).
// Step 4, which side is White: of the four ways to label the corners, the one where the pieces sit
//   most like a real game is chosen; the user can turn the board if it is wrong.
// All networks were trained only on boards rendered in Blender (procedural pieces, boards, rooms).

function f16(u) {
  const s = (u & 0x8000) ? -1 : 1, e = (u >> 10) & 0x1f, m = u & 0x3ff;
  if (e === 0) return s * Math.pow(2, -14) * (m / 1024);
  if (e === 31) return m ? NaN : s * Infinity;
  return s * Math.pow(2, e - 15) * (1 + m / 1024);
}
export async function loadNet(url) {
  const [meta, buf] = await Promise.all([
    fetch(url + ".json", { cache: "no-cache" }).then((r) => r.json()),
    fetch(url + ".bin", { cache: "no-cache" }).then((r) => r.arrayBuffer()),
  ]);
  const u16 = new Uint16Array(buf), T = {};
  for (const t of meta.tensors) {
    const a = new Float32Array(t.size);
    for (let i = 0; i < t.size; i++) a[i] = f16(u16[t.offset + i]);
    T[t.name] = { data: a, shape: t.shape };
  }
  return { meta, T };
}

// ---------- layers. tensors are [C,H,W] Float32Arrays ----------
// 3x3 convolution, padding 1, stride 1 or 2, then ReLU (unless relu=false).
function conv3(x, C, H, W, w, b, O, stride = 1, relu = true) {
  const Wp = W + 2, Hp = H + 2, xp = new Float32Array(C * Hp * Wp);
  for (let c = 0; c < C; c++) for (let r = 0; r < H; r++) xp.set(x.subarray(c * H * W + r * W, c * H * W + (r + 1) * W), c * Hp * Wp + (r + 1) * Wp + 1);
  const Ho = stride === 2 ? Math.ceil(H / 2) : H, Wo = stride === 2 ? Math.ceil(W / 2) : W;
  const y = new Float32Array(O * Ho * Wo);
  for (let o = 0; o < O; o++) {
    const yo = o * Ho * Wo; y.fill(b[o], yo, yo + Ho * Wo);
    for (let c = 0; c < C; c++) {
      const xc = c * Hp * Wp, wb = (o * C + c) * 9;
      const k0 = w[wb], k1 = w[wb + 1], k2 = w[wb + 2], k3 = w[wb + 3], k4 = w[wb + 4], k5 = w[wb + 5], k6 = w[wb + 6], k7 = w[wb + 7], k8 = w[wb + 8];
      for (let r = 0; r < Ho; r++) {
        let p = xc + r * stride * Wp, q = yo + r * Wo;
        for (const end = q + Wo; q < end; q++, p += stride) {
          y[q] += k0 * xp[p] + k1 * xp[p + 1] + k2 * xp[p + 2] + k3 * xp[p + Wp] + k4 * xp[p + Wp + 1] + k5 * xp[p + Wp + 2] + k6 * xp[p + 2 * Wp] + k7 * xp[p + 2 * Wp + 1] + k8 * xp[p + 2 * Wp + 2];
        }
      }
    }
    if (relu) for (let i = yo; i < yo + Ho * Wo; i++) if (y[i] < 0) y[i] = 0;
  }
  return { y, H: Ho, W: Wo };
}
function pool2(x, C, H, W) {
  const h = H >> 1, w = W >> 1, y = new Float32Array(C * h * w);
  for (let c = 0; c < C; c++) for (let r = 0; r < h; r++) for (let q = 0; q < w; q++) {
    const p = c * H * W + 2 * r * W + 2 * q;
    y[c * h * w + r * w + q] = Math.max(x[p], x[p + 1], x[p + W], x[p + W + 1]);
  }
  return { y, H: h, W: w };
}
function up2(x, C, H, W) {
  const y = new Float32Array(C * 4 * H * W), W2 = 2 * W;
  for (let c = 0; c < C; c++) for (let r = 0; r < 2 * H; r++) for (let q = 0; q < W2; q++) y[c * 4 * H * W + r * W2 + q] = x[c * H * W + (r >> 1) * W + (q >> 1)];
  return y;
}
function cat(a, b) { const y = new Float32Array(a.length + b.length); y.set(a); y.set(b, a.length); return y; }
function dense(x, w, b, O, relu) {
  const I = x.length, y = new Float32Array(O);
  for (let o = 0; o < O; o++) { let s = b[o]; const wo = o * I; for (let i = 0; i < I; i++) s += w[wo + i] * x[i]; y[o] = relu && s < 0 ? 0 : s; }
  return y;
}
const CH = (T, n) => T[n].shape[0];

// ---------- square reader ----------
export function readSquare(net, px) {   // px: Float32Array [3,60,40], already normalised
  const T = net.T, [IH, IW] = net.meta.input;
  let C = 3, H = IH, W = IW, x = px, r;
  for (const step of net.meta.plan) {
    if (step === "pool") { r = pool2(x, C, H, W); x = r.y; H = r.H; W = r.W; }
    else if (step[0] === "c") { const O = CH(T, step + "w"); r = conv3(x, C, H, W, T[step + "w"].data, T[step + "b"].data, O); x = r.y; C = O; H = r.H; W = r.W; }
    else if (step === "f1") x = dense(x, T.f1w.data, T.f1b.data, CH(T, "f1w"), true);
    else if (step === "f2") x = dense(x, T.f2w.data, T.f2b.data, CH(T, "f2w"), false);
  }
  let m = -Infinity; for (const v of x) m = Math.max(m, v);
  let s = 0; const p = x.map((v) => { const e = Math.exp(v - m); s += e; return e; });
  return p.map((v) => v / s);
}

// ---------- board finder ----------
export function cornerMaps(net, px) {   // px: [3,256,256] normalised -> two 32x32 probability maps
  const T = net.T, st = net.meta.strides; let x = px, C = 3, H = 256, W = 256, r; const skips = [];
  const L = (i, inp, Ci, Hi, Wi) => conv3(inp, Ci, Hi, Wi, T[`c${i}w`].data, T[`c${i}b`].data, CH(T, `c${i}w`), st[i]);
  // encoder: c0..c10 (stage ends after c1, c3, c5, c7 are kept for the decoder)
  const stageEnd = { 1: 0, 3: 1, 5: 2, 7: 3 };
  for (let i = 0; i <= 10; i++) { r = L(i, x, C, H, W); x = r.y; C = CH(T, `c${i}w`); H = r.H; W = r.W; if (i in stageEnd) skips.push({ x, C, H, W }); }
  // decoder: up, concat with skip, conv (c11 with e4, c12 with e3) -> 32x32
  for (let k = 0; k < 2; k++) {
    const s = skips[3 - k]; x = cat(up2(x, C, H, W), s.x); C = C + s.C; H = s.H; W = s.W;
    const i = 11 + k; r = L(i, x, C, H, W); x = r.y; C = CH(T, `c${i}w`); H = r.H; W = r.W;
  }
  // 1x1 head, sigmoid
  const O = CH(T, "hw"), hw = T.hw.data, hb = T.hb.data, n = H * W, out = [];
  for (let o = 0; o < O; o++) {
    const m = new Float32Array(n);
    for (let i = 0; i < n; i++) { let s = hb[o]; for (let c = 0; c < C; c++) s += hw[o * C + c] * x[c * n + i]; m[i] = 1 / (1 + Math.exp(-s)); }
    out.push(m);
  }
  return { maps: out, G: H };
}

// ---------- geometry ----------
// solve A x = b (n x n) by Gaussian elimination with partial pivoting
function solve(A, b) {
  const n = b.length, M = A.map((r, i) => [...r, b[i]]);
  for (let c = 0; c < n; c++) {
    let p = c; for (let r = c + 1; r < n; r++) if (Math.abs(M[r][c]) > Math.abs(M[p][c])) p = r;
    [M[c], M[p]] = [M[p], M[c]];
    if (Math.abs(M[c][c]) < 1e-12) return null;
    for (let r = c + 1; r < n; r++) { const f = M[r][c] / M[c][c]; for (let k = c; k <= n; k++) M[r][k] -= f * M[c][k]; }
  }
  const x = new Array(n).fill(0);
  for (let r = n - 1; r >= 0; r--) { let s = M[r][n]; for (let k = r + 1; k < n; k++) s -= M[r][k] * x[k]; x[r] = s / M[r][r]; }
  return x;
}
// least-squares homography from point pairs (src board coords -> dst pixels), h33 = 1
export function fitH(src, dst) {
  const A = [], b = [];
  src.forEach(([x, y], i) => {
    const [u, v] = dst[i];
    A.push([x, y, 1, 0, 0, 0, -u * x, -u * y]); b.push(u);
    A.push([0, 0, 0, x, y, 1, -v * x, -v * y]); b.push(v);
  });
  if (src.length === 4) { const h = solve(A, b); return h && [[h[0], h[1], h[2]], [h[3], h[4], h[5]], [h[6], h[7], 1]]; }
  const AtA = Array.from({ length: 8 }, () => new Array(8).fill(0)), Atb = new Array(8).fill(0);
  A.forEach((r, i) => { for (let j = 0; j < 8; j++) { Atb[j] += r[j] * b[i]; for (let k = 0; k < 8; k++) AtA[j][k] += r[j] * r[k]; } });
  const h = solve(AtA, Atb); return h && [[h[0], h[1], h[2]], [h[3], h[4], h[5]], [h[6], h[7], 1]];
}
export const applyH = (H, x, y) => { const w = H[2][0] * x + H[2][1] * y + H[2][2]; return [(H[0][0] * x + H[0][1] * y + H[0][2]) / w, (H[1][0] * x + H[1][1] * y + H[1][2]) / w]; };
const BOARD = [[0, 0], [8, 0], [8, 8], [0, 8]];

function focal(H, w, h) {
  const G = H.map((r) => r.slice());   // shift principal point to the origin
  for (let j = 0; j < 3; j++) { G[0][j] -= w / 2 * H[2][j]; G[1][j] -= h / 2 * H[2][j]; }
  const h1 = [G[0][0], G[1][0], G[2][0]], h2 = [G[0][1], G[1][1], G[2][1]], est = [], m = Math.max(w, h);
  let d = h1[2] * h2[2];
  if (Math.abs(d) > 1e-12) { const f2 = -(h1[0] * h2[0] + h1[1] * h2[1]) / d; if (f2 > 0) est.push(Math.sqrt(f2)); }
  d = h1[2] ** 2 - h2[2] ** 2;
  if (Math.abs(d) > 1e-12) { const f2 = -((h1[0] ** 2 + h1[1] ** 2) - (h2[0] ** 2 + h2[1] ** 2)) / d; if (f2 > 0) est.push(Math.sqrt(f2)); }
  const ok = est.filter((e) => e > .45 * m && e < 3 * m).sort((a, b) => a - b);
  return ok.length ? (ok.length === 2 ? (ok[0] + ok[1]) / 2 : ok[0]) : .8 * m;
}
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const nrm = (a) => Math.hypot(...a);
// corners a1,h1,h8,a8 in pixels -> projection (x,y,z board units) -> pixel
export function cameraFrom(corners, w, h) {
  const H = fitH(BOARD, corners), f = focal(H, w, h);
  const Ki = (v) => [(v[0] - w / 2 * v[2]) / f, (v[1] - h / 2 * v[2]) / f, v[2]];
  const b1 = Ki([H[0][0], H[1][0], H[2][0]]), b2 = Ki([H[0][1], H[1][1], H[2][1]]), b3 = Ki([H[0][2], H[1][2], H[2][2]]);
  let lam = 1 / Math.sqrt(nrm(b1) * nrm(b2)); if (b3[2] * lam < 0) lam = -lam;
  let r1 = b1.map((v) => v * lam), r2 = b2.map((v) => v * lam); const t = b3.map((v) => v * lam);
  // nearest orthonormal pair, split symmetrically between r1 and r2
  const a = r1.map((v) => v / nrm(r1)), bb = r2.map((v) => v / nrm(r2));
  const s = a.map((v, i) => v + bb[i]), d = a.map((v, i) => bb[i] - v), sn = nrm(s), dn = nrm(d);
  r1 = s.map((v, i) => (v / sn - d[i] / dn) / Math.SQRT2); r2 = s.map((v, i) => (v / sn + d[i] / dn) / Math.SQRT2);
  let r3 = cross(r1, r2);
  if (-(r3[0] * t[0] + r3[1] * t[1] + r3[2] * t[2]) < 0) r3 = r3.map((v) => -v);   // camera on the +z side
  return (x, y, z) => {
    const X = r1[0] * x + r2[0] * y + r3[0] * z + t[0], Y = r1[1] * x + r2[1] * y + r3[1] * z + t[1], Z = r1[2] * x + r2[2] * y + r3[2] * z + t[2];
    return [f * X / Z + w / 2, f * Y / Z + h / 2];
  };
}
export const CROP = { W: 40, H: 60, HEIGHT: 2.1, MARGIN: .12 };
export function squareBoxes(proj) {
  const out = [], { HEIGHT, MARGIN } = CROP;
  for (let r = 0; r < 8; r++) for (let f = 0; f < 8; f++) {
    let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
    for (const x of [f - MARGIN, f + 1 + MARGIN]) for (const y of [r - MARGIN, r + 1 + MARGIN]) for (const z of [0, HEIGHT]) {
      const [u, v] = proj(x, y, z); x0 = Math.min(x0, u); x1 = Math.max(x1, u); y0 = Math.min(y0, v); y1 = Math.max(y1, v);
    }
    let bw = x1 - x0, bh = y1 - y0;
    if (bw * 1.5 < bh) { const cx = (x0 + x1) / 2; bw = bh / 1.5; x0 = cx - bw / 2; x1 = cx + bw / 2; }
    else { bh = bw * 1.5; y0 = y1 - bh; }
    out.push([x0, y0, x1, y1]);
  }
  return out;
}

// ---------- crops: 64 columns cut from the photo (canvas), normalised for the square reader ----------
export function cropSquares(src, boxes, norm = [.5, .25]) {
  const { W, H } = CROP, cv = document.createElement("canvas"); cv.width = W; cv.height = H;
  const ctx = cv.getContext("2d", { willReadFrequently: true }); ctx.imageSmoothingEnabled = true; ctx.imageSmoothingQuality = "high";
  return boxes.map(([x0, y0, x1, y1]) => {
    ctx.fillStyle = "#808080"; ctx.fillRect(0, 0, W, H);
    ctx.drawImage(src, x0, y0, x1 - x0, y1 - y0, 0, 0, W, H);
    const d = ctx.getImageData(0, 0, W, H).data, px = new Float32Array(3 * W * H), n = W * H;
    for (let i = 0; i < n; i++) for (let c = 0; c < 3; c++) px[c * n + i] = (d[i * 4 + 2 - c] / 255 - norm[0]) / norm[1];   // BGR, as in training
    return px;
  });
}

// ---------- which of the four corner labellings is right ----------
// Pieces of each colour sit mostly on their own half, and pawns never stand on the first or last rank.
export function sideScore(labels) {   // labels: 64 class indexes, index = rank*8 + file
  let s = 0;
  for (let r = 0; r < 8; r++) for (let f = 0; f < 8; f++) {
    const c = labels[r * 8 + f]; if (!c) continue;
    const white = c <= 6, pawn = c === 1 || c === 7, w = pawn ? 2 : 1;
    s += w * (white ? 3.5 - r : r - 3.5);
    if (pawn && (r === 0 || r === 7)) s -= 6;
  }
  return s;
}
// corners in cyclic order (any start): returns the 4 labellings a1,h1,h8,a8 in the board's own turning direction
export function labellings(q) {
  // a1,h1,h8,a8 runs anticlockwise on screen (y down); make q anticlockwise first
  let area = 0; for (let i = 0; i < 4; i++) { const a = q[i], b = q[(i + 1) % 4]; area += a[0] * b[1] - b[0] * a[1]; }
  const ccw = area < 0 ? q.slice() : q.slice().reverse();
  return [0, 1, 2, 3].map((k) => [0, 1, 2, 3].map((i) => ccw[(i + k) % 4]));
}
// map the reading done with labelling 0 onto labelling k
export function relabel(labels0, L0, Lk) {
  const H0 = fitH(BOARD, L0), Hk = fitH(BOARD, Lk), inv = fitH(L0, BOARD), out = new Array(64).fill(0);
  for (let r = 0; r < 8; r++) for (let f = 0; f < 8; f++) {
    const [u, v] = applyH(Hk, f + .5, r + .5), [x, y] = applyH(inv, u, v);
    const F = Math.floor(x), R = Math.floor(y);
    if (F >= 0 && F < 8 && R >= 0 && R < 8) out[r * 8 + f] = labels0[R * 8 + F];
  }
  return out;
}

// ---------- board finder post-processing (same steps as the Python reference) ----------
function peaks(m, G, thr, k) {
  const out = [];
  for (let y = 0; y < G; y++) for (let x = 0; x < G; x++) {
    const v = m[y * G + x]; if (v <= thr) continue;
    let isMax = true;
    for (let dy = -1; dy <= 1 && isMax; dy++) for (let dx = -1; dx <= 1; dx++) {
      const yy = y + dy, xx = x + dx; if (yy < 0 || xx < 0 || yy >= G || xx >= G) continue;
      if (m[yy * G + xx] > v) { isMax = false; break; }
    }
    if (!isMax) continue;
    let sw = 0, sx = 0, sy = 0;   // sub-pixel: weighted centre of the 3x3 window
    for (let yy = Math.max(0, y - 1); yy <= Math.min(G - 1, y + 1); yy++) for (let xx = Math.max(0, x - 1); xx <= Math.min(G - 1, x + 1); xx++) { const w = m[yy * G + xx]; sw += w; sx += w * xx; sy += w * yy; }
    out.push([sx / sw, sy / sw, v]);
  }
  out.sort((a, b) => b[2] - a[2]);
  return out.slice(0, k);
}
function orderCw(pts) {
  const cx = pts.reduce((s, p) => s + p[0], 0) / pts.length, cy = pts.reduce((s, p) => s + p[1], 0) / pts.length;
  return pts.slice().sort((a, b) => Math.atan2(a[1] - cy, a[0] - cx) - Math.atan2(b[1] - cy, b[0] - cx));
}
function convex(q) {
  let sg = 0;
  for (let i = 0; i < 4; i++) {
    const a = q[i], b = q[(i + 1) % 4], c = q[(i + 2) % 4];
    const s = Math.sign((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]));
    if (!s) return false; if (!sg) sg = s; else if (s !== sg) return false;
  }
  return true;
}
const polyArea = (q) => { let a = 0; for (let i = 0; i < q.length; i++) { const p = q[i], n = q[(i + 1) % q.length]; a += p[0] * n[1] - n[0] * p[1]; } return Math.abs(a) / 2; };
function bestQuad(pk) {
  let best = -1, bq = null; const n = pk.length;
  for (let a = 0; a < n; a++) for (let b = a + 1; b < n; b++) for (let c = b + 1; c < n; c++) for (let d = c + 1; d < n; d++) {
    const q = orderCw([pk[a], pk[b], pk[c], pk[d]].map((p) => [p[0], p[1]]));
    if (!convex(q) || polyArea(q) < 40) continue;
    const s = pk[a][2] + pk[b][2] + pk[c][2] + pk[d][2];
    if (s > best) { best = s; bq = q; }
  }
  return bq;
}
// match the 81 grid points near where the 4-corner fit expects them, then refit on all matches
function refineQuad(q, lat, G) {
  const H = fitH(BOARD, q), pk = peaks(lat, G, .12, 200);
  if (pk.length < 10) return q;
  const src = [], dst = [];
  for (let y = 0; y <= 8; y++) for (let x = 0; x <= 8; x++) {
    const e = applyH(H, x, y), e2 = applyH(H, x + 1, y), sp = Math.hypot(e2[0] - e[0], e2[1] - e[1]);
    let bi = -1, bd = Infinity; pk.forEach((p, i) => { const d = Math.hypot(p[0] - e[0], p[1] - e[1]); if (d < bd) { bd = d; bi = i; } });
    if (bd < .35 * sp) { src.push([x, y]); dst.push([pk[bi][0], pk[bi][1]]); }
  }
  if (src.length < 12) return q;
  // a few rounds of fitting and dropping the worst matches (simple stand-in for RANSAC)
  let S = src, D = dst, H2 = null;
  for (let it = 0; it < 3; it++) {
    H2 = fitH(S, D); if (!H2) return q;
    const err = S.map((p, i) => { const e = applyH(H2, p[0], p[1]); return Math.hypot(e[0] - D[i][0], e[1] - D[i][1]); });
    const keep = err.map((e, i) => [e, i]).filter(([e]) => e < 1.0).map(([, i]) => i);
    if (keep.length < 12 || keep.length === S.length) break;
    S = keep.map((i) => S[i]); D = keep.map((i) => D[i]);
  }
  return BOARD.map(([x, y]) => applyH(H2, x, y));
}
// image (canvas or img) -> 4 corners in image pixels, cyclic order, or null
export function findBoard(net, src, w, h) {
  const S = 256, sc = S / Math.max(w, h), nw = Math.round(w * sc), nh = Math.round(h * sc), ox = (S - nw) >> 1, oy = (S - nh) >> 1;
  const cv = document.createElement("canvas"); cv.width = S; cv.height = S;
  const ctx = cv.getContext("2d", { willReadFrequently: true }); ctx.fillStyle = "#000"; ctx.fillRect(0, 0, S, S);
  ctx.imageSmoothingQuality = "high"; ctx.drawImage(src, 0, 0, w, h, ox, oy, nw, nh);
  const d = ctx.getImageData(0, 0, S, S).data, px = new Float32Array(3 * S * S), n = S * S, [m, sd] = net.meta.norm;
  // the network was trained on BGR images (OpenCV order)
  for (let i = 0; i < n; i++) { px[i] = (d[i * 4 + 2] / 255 - m) / sd; px[n + i] = (d[i * 4 + 1] / 255 - m) / sd; px[2 * n + i] = (d[i * 4] / 255 - m) / sd; }
  const { maps, G } = cornerMaps(net, px);
  const pk = peaks(maps[0], G, .1, 8);
  if (pk.length < 4) return null;
  let q = bestQuad(pk); if (!q) return null;
  q = refineQuad(q, maps[1], G);
  return q.map(([x, y]) => [(x * S / G - ox) / sc, (y * S / G - oy) / sc]);
}
