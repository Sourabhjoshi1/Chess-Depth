// ChessDepth - game trees for Studies: read PGN (variations, comments, NAGs, [%cal]/[%csl] arrows) and write it back.
// A node: { id, san, uci, fen, comment, nags: [1..6], shapes: [{from,to,c}], children: [nodes] }. The root has only fen.
import { Chess } from "https://cdn.jsdelivr.net/npm/chess.js@1.0.0/dist/esm/chess.js";
export const START = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1";
export const NAG = { 1: "!", 2: "?", 3: "!!", 4: "??", 5: "!?", 6: "?!" };
const NAG_FROM = { "!": 1, "?": 2, "!!": 3, "??": 4, "!?": 5, "?!": 6 };
let seq = 0;
export const nid = () => "n" + Date.now().toString(36).slice(-4) + (seq++).toString(36);
export function newRoot(fen) { return { id: nid(), fen: fen || START, comment: "", shapes: [], children: [] }; }

// Play a move (SAN or {from,to,promotion}) from a node. Returns the child (existing or new), or null if illegal.
export function addMove(node, mv) {
  const g = new Chess(node.fen); let m;
  try { m = g.move(mv); } catch (e) { return null; }
  if (!m) return null;
  const uci = m.from + m.to + (m.promotion || "");
  let child = node.children.find((c) => c.uci === uci);
  if (!child) { child = { id: nid(), san: m.san, uci, fen: g.fen(), comment: "", nags: [], shapes: [], children: [] }; node.children.push(child); }
  return child;
}

// [%cal Gc2c4,Re7e5] and [%csl Ge4] inside a comment -> shapes; returns { text, shapes }.
function readShapes(txt) {
  const shapes = []; const C = { G: "g", R: "r", B: "b", Y: "y" };
  txt = txt.replace(/\[%(cal|csl)\s+([^\]]*)\]/g, (_, kind, list) => {
    list.split(",").map((s) => s.trim()).forEach((s) => {
      const m = s.match(/^([GRBY])([a-h][1-8])([a-h][1-8])?$/); if (!m) return;
      shapes.push({ from: m[2], to: kind === "cal" && m[3] ? m[3] : m[2], c: C[m[1]] });
    }); return "";
  }).replace(/\[%[^\]]*\]/g, "");
  return { text: txt.replace(/\s+/g, " ").trim(), shapes };
}
function writeShapes(shapes) {
  if (!shapes || !shapes.length) return "";
  const C = { g: "G", r: "R", b: "B", y: "Y" };
  const cal = shapes.filter((s) => s.from !== s.to).map((s) => C[s.c] + s.from + s.to), csl = shapes.filter((s) => s.from === s.to).map((s) => C[s.c] + s.from);
  return [csl.length ? `[%csl ${csl.join(",")}]` : "", cal.length ? `[%cal ${cal.join(",")}]` : ""].filter(Boolean).join(" ");
}

// Split a PGN file into games. Returns [{ headers, root }].
export function parsePgn(text) {
  const games = []; const src = String(text || "").replace(/\r/g, "").replace(/^;.*$/gm, "");
  const parts = src.split(/\n(?=\s*\[Event\s)/).map((s) => s.trim()).filter(Boolean);
  (parts.length ? parts : [src]).forEach((part) => {
    const headers = {}; const body = part.replace(/^\s*\[(\w+)\s+"((?:[^"\\]|\\.)*)"\]\s*$/gm, (_, k, v) => { headers[k] = v.replace(/\\"/g, '"'); return ""; });
    let fen = headers.FEN || START; try { new Chess(fen); } catch (e) { fen = START; }
    const root = newRoot(fen);
    const parent = new Map(); let cur = root, lastWasMove = false; const stack = [];
    const tokens = body.match(/\{[^}]*\}|\(|\)|\$\d+|\d+\.(?:\.\.)?|\.\.\.|1-0|0-1|1\/2-1\/2|\*|[^\s(){}]+/g) || [];
    for (const t of tokens) {
      if (t[0] === "{") { const { text: c, shapes } = readShapes(t.slice(1, -1)); cur.comment = (cur.comment ? cur.comment + " " : "") + c; if (shapes.length) cur.shapes = (cur.shapes || []).concat(shapes); continue; }
      if (t === "(") { stack.push(cur); cur = parent.get(cur) || cur; continue; }
      if (t === ")") { cur = stack.pop() || cur; continue; }
      if (t[0] === "$") { const n = Number(t.slice(1)); if (NAG[n] && cur !== root) cur.nags = [n]; continue; }
      if (/^\d+\.(\.\.)?$/.test(t) || t === "..." || /^(1-0|0-1|1\/2-1\/2|\*)$/.test(t)) continue;
      const mm = t.replace(/^\d+\.+/, "").match(/^(.*?)([!?]{1,2})?$/); if (!mm || !mm[1]) continue;
      const child = addMove(cur, mm[1].replace(/0/g, "O").replace(/[+#]$/, "") ) || addMove(cur, mm[1]);
      if (!child) continue;              // skip anything we cannot read
      parent.set(child, cur); if (mm[2] && NAG_FROM[mm[2]]) child.nags = [NAG_FROM[mm[2]]];
      cur = child; lastWasMove = true;
    }
    games.push({ headers, root });
  });
  return games;
}

// Write a tree as PGN movetext (with headers).
export function toPgn(root, headers = {}) {
  const h = { Event: "ChessDepth Study", Site: "chessdepth.in", Result: "*", ...headers };
  if (root.fen !== START) { h.SetUp = "1"; h.FEN = root.fen; }
  const head = Object.entries(h).map(([k, v]) => `[${k} "${String(v).replace(/"/g, '\\"')}"]`).join("\n");
  const cm = (n) => { const s = [n.comment || "", writeShapes(n.shapes)].filter(Boolean).join(" "); return s ? ` {${s.replace(/[{}]/g, "")}}` : ""; };
  const mv = (n, p, force) => {
    const [, turn, , , , num] = p.fen.split(" ");
    const no = turn === "w" ? `${num}. ` : force ? `${num}... ` : "";
    return no + n.san + (n.nags && n.nags[0] ? NAG[n.nags[0]] : "") + cm(n);
  };
  function line(p, force) {
    let out = []; let node = p;
    while (node.children.length) {
      const [m, ...alts] = node.children;
      out.push(mv(m, node, force));
      alts.forEach((a) => out.push("(" + [mv(a, node, true), line(a, false)].filter(Boolean).join(" ") + ")"));
      force = alts.length > 0 || !!(m.comment || (m.shapes && m.shapes.length)); node = m;
    }
    return out.join(" ");
  }
  const pre = cm(root).trim();
  return head + "\n\n" + [pre, line(root, true), h.Result].filter(Boolean).join(" ") + "\n";
}

// Helpers for the tree.
export function findPath(root, id) {           // [root, ..., node] or null
  if (root.id === id) return [root];
  for (const c of root.children) { const p = findPath(c, id); if (p) return [root, ...p]; }
  return null;
}
export function mainline(root) { const out = []; let n = root; while (n.children.length) { n = n.children[0]; out.push(n); } return out; }
export function strip(node) {                   // compact copy for saving
  const o = { id: node.id, fen: node.fen, children: node.children.map(strip) };
  if (node.san) { o.san = node.san; o.uci = node.uci; }
  if (node.comment) o.comment = node.comment; if (node.nags && node.nags.length) o.nags = node.nags; if (node.shapes && node.shapes.length) o.shapes = node.shapes; if (node.best) o.best = node.best;
  return o;
}
export function revive(o) { return { comment: "", nags: [], shapes: [], ...o, children: (o.children || []).map(revive) }; }
