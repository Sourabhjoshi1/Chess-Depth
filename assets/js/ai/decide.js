// DepthVision - turn the 64 square probabilities into a legal-looking position and work out which side is at
// the bottom. Shared by the site (app.js) and the offline test kit, so both always decide the same way.
// Classes: 0 empty, 1-6 white P N B R Q K, 7-12 black p n b r q k.

const second = (p, exclude) => { let b = -1; p.forEach((v, i) => { if (!exclude.includes(i) && (b < 0 || v > p[b])) b = i; }); return b; };

// P: 64 arrays of 13 probabilities, in image order (top-left first).
// ori: [none, white at bottom, black at bottom] from the coordinate reader, or null.
export function decide(P, ori) {
  const pick = P.map((p) => { let b = 0; p.forEach((v, i) => { if (v > p[b]) b = i; }); return b; });
  const at = (cls) => pick.map((v, i) => (v === cls ? i : -1)).filter((i) => i >= 0);
  // pawns can't stand on the first or last rank (checked before the king rule so it can't add a king)
  pick.forEach((v, i) => { const r = i >> 3; if ((v === 1 || v === 7) && (r === 0 || r === 7)) pick[i] = second(P[i], [1, 6, 7, 12]); });
  // at most eight pawns a side: turn the least certain extras into the model's second choice
  for (const pw of [1, 7]) {
    const idx = at(pw);
    if (idx.length > 8) { idx.sort((a, b) => P[b][pw] - P[a][pw]); idx.slice(8).forEach((i) => { pick[i] = second(P[i], [pw]); }); }
  }
  // exactly one king of each colour: keep the most confident; if none was read, take the likeliest occupied square
  for (const k of [6, 12]) {
    const idx = at(k);
    if (idx.length > 1) { idx.sort((a, b) => P[b][k] - P[a][k]); idx.slice(1).forEach((i) => { pick[i] = second(P[i], [k, 6, 12]); }); }
    if (!idx.length) {
      let bi = -1; pick.forEach((v, i) => { if (v && v !== 6 && v !== 12 && (bi < 0 || P[i][k] > P[bi][k])) bi = i; });
      if (bi >= 0 && P[bi][k] > 0.02) pick[bi] = k;
    }
  }
  // v0.9: pieces beyond the starting set (two knights, bishops, rooks, one queen) need a missing pawn each
  // (a promotion). If a side has more extras than missing pawns, the least certain extra is probably a misread.
  for (const side of [0, 6]) {
    for (let guard = 0; guard < 6; guard++) {
      const pawns = at(1 + side).length; let extra = 0;
      const over = [];
      for (const [cls, start] of [[2, 2], [3, 2], [4, 2], [5, 1]]) {
        const idx = at(cls + side); if (idx.length > start) { extra += idx.length - start; over.push(...idx.map((i) => [i, cls + side])); }
      }
      if (extra <= 8 - pawns || !over.length) break;
      over.sort((a, b) => P[a[0]][a[1]] - P[b[0]][b[1]]);
      const [i, cls] = over[0]; pick[i] = second(P[i], [cls, 6, 12]);
    }
  }
  const whiteBottom = orientation(pick, ori);
  const unsure = []; let count = 0;
  pick.forEach((v, i) => { if (v) count++; if (P[i][v] < 0.75) unsure.push(i); });
  return { pick, P, whiteBottom, unsure, count, oriSource: lastSource };
}

let lastSource = "pieces";
// Which side is at the bottom? 1) board coordinates, when the reader is sure it sees them; 2) the pieces:
// pawns facing each other on a file, how far the pawns have moved, and where the kings stand.
function orientation(pick, ori) {
  let score = 0;
  pick.forEach((v, i) => { const w = (i >> 3) - 3.5; if (v === 1) score += w; else if (v === 7) score -= w; else if (v === 6) score += 0.5 * w; else if (v === 12) score -= 0.5 * w; });
  for (let c = 0; c < 8; c++) {   // a white pawn below a black pawn on the same file means White is at the bottom
    let wMin = 9, wMax = -1, bMin = 9, bMax = -1;
    for (let r = 0; r < 8; r++) { const v = pick[r * 8 + c]; if (v === 1) { wMin = Math.min(wMin, r); wMax = Math.max(wMax, r); } else if (v === 7) { bMin = Math.min(bMin, r); bMax = Math.max(bMax, r); } }
    if (wMax < 0 || bMax < 0) continue;
    if (wMin > bMax) score += 2; else if (wMax < bMin) score -= 2;
  }
  // coordinates win when the reader is sure, unless the pieces clearly say the opposite
  if (ori && ori[0] < 0.5) {
    if (ori[1] > 0.9 && score > -6) { lastSource = "coordinates"; return true; }
    if (ori[2] > 0.9 && score < 6) { lastSource = "coordinates"; return false; }
  }
  lastSource = "pieces";
  return score > -3;   // most diagrams are from White's side: only flip on clear evidence
}
