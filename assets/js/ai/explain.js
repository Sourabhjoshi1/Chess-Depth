// DepthVision: explain the best move in plain language.
// explainMove(Chess, fen, uci, pv, score) -> array of short sentences (HTML-safe text).
// It looks at what the move does (capture, check, mate, promotion, castling), the tactic it creates
// (fork, pin, discovered attack, threat), what it defends against, what the main line wins, and,
// for quiet moves, the plan behind it (development, centre, king safety, open file, passed pawn).

const VAL = { p: 1, n: 3, b: 3, r: 5, q: 9, k: 100 };
const NAME = { p: "pawn", n: "knight", b: "bishop", r: "rook", q: "queen", k: "king" };
const FILES = "abcdefgh";
const sqName = (f, r) => FILES[f] + (r + 1);
const fr = (sq) => [FILES.indexOf(sq[0]), Number(sq[1]) - 1];

// board grid [file][rank] -> {type,color} | null
function grid(g) {
  const b = g.board(), out = Array.from({ length: 8 }, () => Array(8).fill(null));
  for (let r = 0; r < 8; r++) for (let f = 0; f < 8; f++) { const p = b[r][f]; if (p) out[f][7 - r] = p; }
  return out;
}
// squares attacked by the piece on sq (pseudo, ignores pins)
function attacksFrom(G, sq) {
  const [f, r] = fr(sq), p = G[f][r]; if (!p) return [];
  const res = [], add = (x, y) => { if (x >= 0 && x < 8 && y >= 0 && y < 8) res.push([x, y]); };
  const ray = (dx, dy) => { let x = f + dx, y = r + dy; while (x >= 0 && x < 8 && y >= 0 && y < 8) { res.push([x, y]); if (G[x][y]) break; x += dx; y += dy; } };
  if (p.type === "p") { const d = p.color === "w" ? 1 : -1; add(f - 1, r + d); add(f + 1, r + d); }
  if (p.type === "n") [[1, 2], [2, 1], [-1, 2], [-2, 1], [1, -2], [2, -1], [-1, -2], [-2, -1]].forEach(([a, b]) => add(f + a, r + b));
  if (p.type === "k") for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) if (a || b) add(f + a, r + b);
  if (p.type === "b" || p.type === "q") [[1, 1], [1, -1], [-1, 1], [-1, -1]].forEach(([a, b]) => ray(a, b));
  if (p.type === "r" || p.type === "q") [[1, 0], [-1, 0], [0, 1], [0, -1]].forEach(([a, b]) => ray(a, b));
  return res.map(([x, y]) => sqName(x, y));
}
function attackers(G, sq, color) {
  const out = [];
  for (let f = 0; f < 8; f++) for (let r = 0; r < 8; r++) { const p = G[f][r]; if (p && p.color === color && attacksFrom(G, sqName(f, r)).includes(sq)) out.push(sqName(f, r)); }
  return out;
}
function material(G, color) { let s = 0; for (let f = 0; f < 8; f++) for (let r = 0; r < 8; r++) { const p = G[f][r]; if (p && p.color === color && p.type !== "k") s += VAL[p.type]; } return s; }
const at = (G, sq) => { const [f, r] = fr(sq); return G[f][r]; };
const side = (c) => (c === "w" ? "White" : "Black");
const pName = (p, sq) => `the ${NAME[p.type]} on ${sq}`;
// pieces of colour c that are attacked and either undefended or attacked by something cheaper
function looseOrHanging(G, c) {
  const them = c === "w" ? "b" : "w", out = [];
  for (let f = 0; f < 8; f++) for (let r = 0; r < 8; r++) {
    const p = G[f][r]; if (!p || p.color !== c || p.type === "k") continue; const sq = sqName(f, r);
    const att = attackers(G, sq, them); if (!att.length) continue;
    const def = attackers(G, sq, c), cheapest = Math.min(...att.map((a) => VAL[at(G, a).type]));
    if (!def.length || cheapest < VAL[p.type]) out.push({ sq, p });
  }
  return out.sort((a, b) => VAL[b.p.type] - VAL[a.p.type]);
}
function gainWords(n) {
  if (n >= 8) return "wins the queen";
  if (n >= 4.5) return "wins a rook";
  if (n >= 2.5) return "wins a piece";
  if (n >= 1.75) return "wins the exchange";
  if (n >= 0.75) return "wins a pawn";
  return "";
}

export function explainMove(Chess, fen, uci, pv = [], score = {}) {
  const out = [];
  let g; try { g = new Chess(fen); } catch (e) { return out; }
  const me = g.turn(), them = me === "w" ? "b" : "w", W = side(me), T = side(them);
  const before = grid(g);
  const threatsBefore = looseOrHanging(before, me);           // my pieces in danger before the move
  let mv; try { mv = g.move({ from: uci.slice(0, 2), to: uci.slice(2, 4), promotion: uci[4] }); } catch (e) { return out; }
  const after = grid(g), piece = NAME[mv.piece];

  // 1) what the move is
  if (g.isCheckmate()) { out.push(`${mv.san} is checkmate.`); return out; }
  if (mv.flags.includes("k") || mv.flags.includes("q")) out.push(`${W} castles${mv.flags.includes("k") ? " kingside" : " queenside"}, tucking the king away and bringing a rook towards the centre.`);
  else if (mv.promotion) out.push(`The pawn promotes to a ${NAME[mv.promotion]}.`);
  else if (mv.captured) {
    const wasDefended = attackers(before, mv.to, them).length > 0;
    out.push(`The ${piece} takes the ${NAME[mv.captured]} on ${mv.to}${!wasDefended ? ", which was not defended" : ""}.`);
  }
  if (g.inCheck() && !g.isCheckmate()) out.push(`It gives check, so ${T} has to deal with that first.`);

  // 2) the tactic the move creates
  const targets = attacksFrom(after, mv.to).map((sq) => ({ sq, p: at(after, sq) })).filter((x) => x.p && x.p.color === them);
  const valuable = targets.filter((x) => x.p.type === "k" || VAL[x.p.type] > VAL[mv.piece] || attackers(after, x.sq, them).length === 0);
  if (valuable.length >= 2 && !mv.captured) {
    const names = valuable.slice(0, 2).map((x) => (x.p.type === "k" ? "the king" : pName(x.p, x.sq)));
    out.push(`It is a fork: the ${piece} attacks ${names.join(" and ")} at the same time.`);
  } else if (valuable.length === 1 && valuable[0].p.type !== "k" && !mv.captured && !g.inCheck()) {
    out.push(`It attacks ${pName(valuable[0].p, valuable[0].sq)}.`);
  }
  // discovered attack: a line piece behind the moved piece now hits something
  for (let f = 0; f < 8; f++) for (let r = 0; r < 8; r++) {
    const p = after[f][r]; if (!p || p.color !== me || !"bqr".includes(p.type)) continue; const sq = sqName(f, r);
    if (sq === mv.to) continue;
    const now = attacksFrom(after, sq).filter((s) => { const t = at(after, s); return t && t.color === them && (t.type === "k" || VAL[t.type] >= 3); });
    const then = attacksFrom(before, sq);
    const fresh = now.filter((s) => !then.includes(s));
    if (fresh.length) { const t = at(after, fresh[0]); out.push(`Moving the ${piece} opens a line, so ${pName(p, sq)} now ${t.type === "k" ? "gives a discovered check" : "attacks " + pName(t, fresh[0])}.`); break; }
  }
  // pin by the moved piece
  if ("bqr".includes(mv.piece)) {
    const [f0, r0] = fr(mv.to), dirs = mv.piece === "b" ? [[1, 1], [1, -1], [-1, 1], [-1, -1]] : mv.piece === "r" ? [[1, 0], [-1, 0], [0, 1], [0, -1]] : [[1, 1], [1, -1], [-1, 1], [-1, -1], [1, 0], [-1, 0], [0, 1], [0, -1]];
    for (const [dx, dy] of dirs) {
      let x = f0 + dx, y = r0 + dy, first = null;
      while (x >= 0 && x < 8 && y >= 0 && y < 8) {
        const p = after[x][y];
        if (p) { if (!first) { if (p.color !== them) break; first = { p, sq: sqName(x, y) }; } else { if (p.color === them && (p.type === "k" || VAL[p.type] > VAL[first.p.type]) && first.p.type !== "k") out.push(`It pins ${pName(first.p, first.sq)} to the ${NAME[p.type]} behind it.`); break; } }
        x += dx; y += dy;
      }
    }
  }

  // 3) defence: was something of mine attacked before, and is it safe now?
  if (threatsBefore.length) {
    const t = threatsBefore[0];
    const moved = t.sq === mv.from;
    const stillHanging = looseOrHanging(after, me).some((x) => x.sq === (moved ? mv.to : t.sq));
    if (!stillHanging && !mv.captured) out.push(moved ? `It also gets ${pName(t.p, t.sq)} out of danger.` : `It also deals with the threat to ${pName(t.p, t.sq)}.`);
  }

  // 4) what the main line wins
  const line = new Chess(fen); let plies = 0;
  for (const u of pv.slice(0, 8)) { try { line.move({ from: u.slice(0, 2), to: u.slice(2, 4), promotion: u[4] }); plies++; } catch (e) { break; } }
  if (plies >= 2) {
    const G1 = grid(line), diff = (material(G1, me) - material(G1, them)) - (material(before, me) - material(before, them));
    const words = gainWords(diff);
    if (words && !(mv.captured && plies <= 2 && diff <= VAL[mv.captured])) out.push(`Following the main line, ${W} ${words}.`);
    else if (diff <= -1.5 && (score.mate == null) && (score.cp || 0) > 50) out.push(`${W} gives up material here, but gets more than enough play for it.`);
  }
  if (score.mate != null && score.mate > 0 && !g.isCheckmate()) out.push(`It leads to a forced mate in ${score.mate}.`);

  // 5) quiet move: the plan behind it
  if (out.length === 0) {
    const [tf, tr] = fr(mv.to), central = tf >= 2 && tf <= 5 && tr >= 2 && tr <= 5;
    const edge = (s) => { const [f, r] = fr(s); return Math.min(f, 7 - f) + Math.min(r, 7 - r); };   // how far from the edge: bigger is more central
    const backRank = me === "w" ? 0 : 7, homeRank = (FILES.indexOf(mv.from[0]) >= 0) && Number(mv.from[1]) - 1 === backRank;
    if ((mv.piece === "n" || mv.piece === "b") && homeRank) out.push(`It develops the ${piece}${central ? " towards the centre" : ""}, getting another piece into the game.`);
    else if (mv.piece === "p" && central && Math.abs(tr - fr(mv.from)[1]) >= 1 && "cdef".includes(mv.to[0])) out.push(`The pawn claims space in the centre.`);
    else if (mv.piece === "r") {
      const file = mv.to[0]; let pawns = 0; for (let r = 0; r < 8; r++) { const p = after[FILES.indexOf(file)][r]; if (p && p.type === "p") pawns++; }
      out.push(pawns === 0 ? `The rook moves to the open ${file}-file, where it has room to work.` : `The rook moves to a more active square.`);
    } else if (mv.piece === "k" && material(after, me) + material(after, them) <= 26 && edge(mv.to) > edge(mv.from)) out.push(`In the endgame the king is a strong piece: it walks towards the action.`);
    else if (mv.piece === "p") {
      let passed = true; const [pf, pr] = fr(mv.to), dir = me === "w" ? 1 : -1;
      for (let x = pf - 1; x <= pf + 1; x++) for (let y = pr + dir; y >= 0 && y < 8; y += dir) { if (x < 0 || x > 7) continue; const p = after[x][y]; if (p && p.type === "p" && p.color === them) passed = false; }
      out.push(passed ? `It pushes a passed pawn closer to promotion.` : `The pawn move gains space and limits ${T}'s pieces.`);
    } else out.push(`A quiet improving move: the ${piece} goes to a better square, and ${T} has no easy way to make progress.`);
    // threat it sets up, if any
    const nowLoose = looseOrHanging(after, them);
    if (nowLoose.length && !g.inCheck()) out.push(`It also threatens to win ${pName(nowLoose[0].p, nowLoose[0].sq)}.`);
  }

  // 6) the reply the engine expects
  if (pv.length >= 2 && out.length < 4) {
    try { const r = new Chess(g.fen()), m2 = r.move({ from: pv[1].slice(0, 2), to: pv[1].slice(2, 4), promotion: pv[1][4] }); const no = g.moveNumber();
      out.push(`${T}'s best reply is ${them === "w" ? no + "." : no + "..."}${m2.san}.`); } catch (e) { /* ignore */ }
  }
  return out.slice(0, 4);
}
