// ChessDepth Chess Lab - Tournament Prep: the thinking behind the page (no screen code here, so it can be tested alone).
import { Chess } from "https://cdn.jsdelivr.net/npm/chess.js@1.0.0/dist/esm/chess.js";
import { START, addMove, mainline, newRoot } from "./pgn.js";

export const fenKey = (fen) => fen.split(" ").slice(0, 4).join(" ");
export const turnOf = (n) => n.fen.split(" ")[1];
export const plyNo = (fen) => { const [, t, , , , n] = fen.split(" "); return t === "w" ? `${n}.` : `${n}...`; };   // number of the move about to be played
export const moveText = (p, san) => plyNo(p.fen) + san;

// ---------- repertoire trees: one for White, one for Black ----------
export function walk(root, f, path = []) { f(root, path); root.children.forEach((c) => walk(c, f, path.concat(root))); }
export function lines(root) { const out = []; walk(root, (n, path) => { if (!n.children.length && path.length) out.push(path.concat(n)); }); return out; }
export const lineName = (path, max = 99) => path.slice(1, max + 1).map((n, i) => (i % 2 === 0 ? `${i / 2 + 1}.` : "") + n.san).join(" ") + (path.length - 1 > max ? " …" : "");
// Add every move of one tree to another (same start position). Returns how many moves were new.
export function mergeTree(into, from) {
  let added = 0;
  from.children.forEach((c) => {
    const had = into.children.some((x) => x.uci === c.uci), n = addMove(into, { from: c.uci.slice(0, 2), to: c.uci.slice(2, 4), promotion: c.uci[4] });
    if (!n) return;
    if (!had) added++;
    if (c.comment && !n.comment) n.comment = c.comment;
    if (c.nags && c.nags.length && !(n.nags || []).length) n.nags = c.nags;
    if (c.shapes && c.shapes.length && !(n.shapes || []).length) n.shapes = c.shapes;
    added += mergeTree(n, c);
  });
  return added;
}
// A Chess Lab opening course as a tree: the main line plus the branches that were chosen.
export function courseTree(c, ids) {
  const root = newRoot();
  (c.variations || [{ id: "main", line: c.line }]).filter((v) => !ids || ids.includes(v.id)).forEach((v) => {
    let n = root; for (const m of v.line) { n = addMove(n, m.san); if (!n) break; if (m.note && !n.comment) n.comment = m.note; }
  });
  return root;
}
const COMMON = {   // the replies you are most likely to meet, by moves so far
  w: { "e4": [["e5", "1...e5"], ["c5", "the Sicilian"], ["e6", "the French"], ["c6", "the Caro-Kann"], ["d5", "the Scandinavian"]],
    "d4": [["d5", "1...d5"], ["Nf6", "1...Nf6"], ["f5", "the Dutch"]], "c4": [["e5", "1...e5"], ["Nf6", "1...Nf6"], ["c5", "1...c5"]], "Nf3": [["d5", "1...d5"], ["Nf6", "1...Nf6"], ["c5", "1...c5"]] },
  b: { "": [["e4", "1.e4"], ["d4", "1.d4"], ["c4", "1.c4"], ["Nf3", "1.Nf3"]] },
};
// What is still missing: common replies with no answer, lines that stop when it is your move, and places with two choices.
export function gaps(root, side) {
  const missing = [], open = [], double = [];
  if (!root.children.length) return { missing, open, double, empty: true };
  const check = (node, list, path) => (list || []).forEach(([san, name]) => { if (!node.children.some((c) => c.san === san)) missing.push({ node, san, name, path }); });
  if (side === "b") check(root, COMMON.b[""], [root]); else root.children.forEach((c) => check(c, COMMON.w[c.san], [root, c]));
  walk(root, (n, path) => {
    if (turnOf(n) !== side || (!path.length && side === "w")) return;
    if (!n.children.length && path.length) { if (!new Chess(n.fen).isGameOver()) open.push({ node: n, path: path.concat(n) }); }
    else if (n.children.length > 1) double.push({ node: n, path: path.concat(n) });
  });
  return { missing, open, double, empty: false };
}

// ---------- compare a played game with the repertoire ----------
// Positions are matched, not move orders, so a transposition still counts as "in the repertoire".
export function compareGame(gameRoot, repRoot, side) {
  const ml = mainline(gameRoot); if (!ml.length || gameRoot.fen !== START) return { kind: "none" };
  if (!repRoot.children.length) return { kind: "norep" };
  const map = new Map(); walk(repRoot, (n) => { const k = fenKey(n.fen), had = map.get(k); if (!had || (!had.children.length && n.children.length)) map.set(k, n); });
  let p = gameRoot, ply = 0, skipTo = -1;
  for (let i = 0; i < ml.length; i++) {
    const m = ml[i];
    if (i <= skipTo) { p = m; ply++; continue; }          // a different move order that comes back to a known position
    const r = map.get(fenKey(p.fen));
    if (!r) return { kind: "off", ply };
    if (!r.children.length) return { kind: "end", ply, node: r, at: p };
    if (!r.children.some((c) => c.uci === m.uci) && !map.has(fenKey(m.fen))) {
      const back = ml.findIndex((x, j) => j > i && j <= i + 8 && map.has(fenKey(x.fen)));
      if (back > 0) { skipTo = back; p = m; ply++; continue; }
      return turnOf(p) === side ? { kind: "me", ply, node: r, at: p, played: m, want: r.children[0] } : { kind: "opp", ply, node: r, at: p, played: m };
    }
    p = m; ply++;
  }
  return { kind: "all", ply };
}

// ---------- results ----------
export const PTS = { "1": 1, "=": .5, "0": 0, "bye1": 1, "bye5": .5, "+": 1, "-": 0 };
export const RESULT = { "1": "Win", "=": "Draw", "0": "Loss", "bye1": "Bye (1 point)", "bye5": "Bye (½ point)", "+": "Win, opponent absent", "-": "Loss, I was absent" };
const PLAYED = ["1", "=", "0"];
export function score(rounds) {
  const s = { pts: 0, done: 0, w: 0, d: 0, l: 0, games: 0, white: { p: 0, n: 0 }, black: { p: 0, n: 0 }, avg: null, perf: null };
  let sum = 0, rated = 0, rp = 0;
  rounds.forEach((r) => {
    if (!(r.result in PTS)) return;
    s.done++; s.pts += PTS[r.result]; if (!PLAYED.includes(r.result)) return;
    s.games++; s[r.result === "1" ? "w" : r.result === "=" ? "d" : "l"]++;
    const c = r.color === "b" ? s.black : r.color === "w" ? s.white : null; if (c) { c.p += PTS[r.result]; c.n++; }
    const e = Number(r.oppRating); if (e >= 100 && e <= 3500) { sum += e; rated++; rp += PTS[r.result]; }
  });
  if (rated) { s.avg = Math.round(sum / rated); s.rated = rated; s.perf = Math.round(s.avg + 800 * (rp / rated - .5)); }
  return s;
}
export const fmtPts = (p) => (p % 1 ? (p >= 1 ? Math.floor(p) : "") + "½" : String(p));

// ---------- an opponent's games: what do they play? ----------
export function opponentStats(games, name) {
  const norm = (s) => String(s || "").toLowerCase().normalize("NFD").replace(/[^a-z ]/g, " ").replace(/\s+/g, " ").trim();
  const words = norm(name).split(" ").filter((w) => w.length > 2);
  const hit = (h) => words.length && words.filter((w) => norm(h).split(" ").includes(w)).length >= Math.min(2, words.length);
  let who = null;
  if (!games.some((g) => hit(g.headers.White) || hit(g.headers.Black))) {   // no name match: the player who is in most of the games
    const n = {}; games.forEach((g) => [g.headers.White, g.headers.Black].forEach((x) => { if (x && x !== "?") n[x] = (n[x] || 0) + 1; }));
    const top = Object.entries(n).sort((a, b) => b[1] - a[1])[0]; if (!top || (games.length > 1 && top[1] < 2)) return null; who = top[0];
  }
  const is = (h) => (who ? h === who : hit(h));
  const out = { name: who || name, n: 0, white: {}, e4: {}, d4: {}, other: {} };
  const add = (t, k, p) => { const x = (t[k] = t[k] || { n: 0, p: 0 }); x.n++; x.p += p; };
  games.forEach((g) => {
    const w = is(g.headers.White), b = !w && is(g.headers.Black); if (!w && !b) return;
    const ml = mainline(g.root); if (ml.length < 2 || g.root.fen !== START) return;
    const r = g.headers.Result, p = r === "1/2-1/2" ? .5 : r === "1-0" ? (w ? 1 : 0) : r === "0-1" ? (w ? 0 : 1) : .5;
    out.n++;
    if (w) add(out.white, `1.${ml[0].san}`, p);
    else add(ml[0].san === "e4" ? out.e4 : ml[0].san === "d4" ? out.d4 : out.other, (ml[0].san === "e4" || ml[0].san === "d4" ? "" : `1.${ml[0].san} `) + `1...${ml[1].san}` + (ml[3] ? ` 2.${ml[2].san} ${ml[3].san}` : ""), p);
  });
  if (!out.n) return null;
  const top = (t) => Object.entries(t).map(([k, x]) => ({ m: k, n: x.n, p: x.p })).sort((a, b) => b.n - a.n).slice(0, 5);
  return { name: out.name, n: out.n, white: top(out.white), e4: top(out.e4), d4: top(out.d4), other: top(out.other) };
}

// ---------- mistakes: from engine scores (in pawns/100, White's view) before and after each move ----------
export function judge(before, after, side) {
  const cap = (x) => Math.max(-1000, Math.min(1000, x)), k = side === "w" ? 1 : -1;
  const win = (x) => 100 / (1 + Math.exp(-0.00368 * cap(x) * k)), loss = win(before) - win(after);
  return loss >= 25 ? 4 : loss >= 14 ? 2 : loss >= 8 ? 6 : 0;    // ??, ?, ?!
}

// ---------- dates ----------
export function daysTo(iso, now = new Date()) {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(iso || "")) return null; const [y, m, d] = iso.split("-").map(Number);
  return Math.round((Date.UTC(y, m - 1, d) - Date.UTC(now.getFullYear(), now.getMonth(), now.getDate())) / 86400000);
}
export function fmtDates(a, b) {
  const f = (s, o) => { const [y, m, d] = s.split("-").map(Number); return new Date(y, m - 1, d).toLocaleDateString("en-GB", o); }, ok = (s) => /^\d{4}-\d{2}-\d{2}$/.test(s || "");
  if (!ok(a)) return ""; const full = { day: "numeric", month: "short", year: "numeric" };
  return ok(b) && b > a ? `${f(a, a.slice(0, 4) === b.slice(0, 4) ? { day: "numeric", month: "short" } : full)} to ${f(b, full)}` : f(a, full);
}
export const uid = () => Math.random().toString(36).slice(2, 9);
export function newInfo(d = {}) {
  const n = Math.max(1, Math.min(20, Number(d.rounds) || 5));
  return { v: 1, start: "", end: "", place: "", tc: "", section: "", link: "", rating: "", goal: "", notes: "", ...d,
    rounds: Array.from({ length: n }, (_, i) => ({ id: uid(), no: i + 1, color: "", opp: "", oppRating: "", date: "", time: "", board: "", result: "", before: "", lesson: "", causes: [], game: "" })),
    prep: ["Check the start time, the time control and the address", "Choose my openings for White and for Black", "Practise every opening line without a mistake", "Solve 10 puzzles a day", "Play 3 practice games at the tournament time control", "Sleep well the night before"].map((t) => ({ id: uid(), t, d: false })),
    pack: ["Entry confirmation and ID (FIDE or national ID number)", "Two pens", "Water and a snack", "A jumper, because playing halls can be cold", "A notebook for what I learn", "Phone switched off before every round"].map((t) => ({ id: uid(), t, d: false })),
    drill: {} };
}
export const CAUSES = { opening: "Opening", tactics: "Missed tactic", plan: "No clear plan", time: "Time trouble", endgame: "Endgame", focus: "Lost focus", good: "I played well", opp: "Opponent played well" };
