// ChessDepth Chess Lab - the adaptive puzzle trainer ("Train my weaknesses").
// It keeps an estimate of how strong the student is in each of ten theme groups, relative to their puzzle rating,
// with an uncertainty that shrinks as they solve. The next group is chosen by Thompson sampling (a bandit): draw a
// plausible strength for every group and train the lowest draw, so weak groups come up often and unknown ones still
// get tested. All choices are made in the browser; the estimates are part of the student's own private progress.
export const GROUPS = {
  fork: ["Forks", ["fork"]],
  line: ["Pins and skewers", ["pin", "skewer", "xRayAttack"]],
  discovered: ["Discovered attacks", ["discoveredAttack", "doubleCheck"]],
  mate: ["Checkmates", ["mateIn1", "mateIn2", "mateIn3", "backRankMate", "smotheredMate"]],
  decoy: ["Decoys and deflections", ["deflection", "attraction", "clearance", "interference"]],
  loose: ["Loose and trapped pieces", ["hangingPiece", "trappedPiece", "capturingDefender"]],
  attack: ["King attacks and sacrifices", ["sacrifice", "kingsideAttack", "exposedKing"]],
  quiet: ["Quiet and defensive moves", ["quietMove", "defensiveMove", "intermezzo"]],
  pawn: ["Passed pawns and promotion", ["advancedPawn", "promotion"]],
  ending: ["Rook and pawn endings", ["rookEndgame", "pawnEndgame"]],
};
const IDS = Object.keys(GROUPS), DAY = 86400000;
const K = Math.LN10 / 400, SD0 = 150, V0 = SD0 * SD0;      // before any results, groups differ by about 150 points
export const TARGET = 0.72;                                 // aim for about 72% clean solves
export const REVIEW_DAYS = [1, 3, 7, 21];
const sig = (x) => 1 / (1 + Math.exp(-x));
const logit = (p) => Math.log(p / (1 - p));
export const groupsOf = (themes) => IDS.filter((g) => GROUPS[g][1].some((t) => themes.includes(t)));

// The trainer's memory inside progress.puzzle. The first time, start from the per-theme results already saved.
export function memory(P) {
  if (P.trainer && P.trainer.g) { IDS.forEach((g) => { P.trainer.g[g] = P.trainer.g[g] || { m: 0, v: V0, s: 0, a: 0 }; }); P.trainer.recent = P.trainer.recent || []; P.trainer.log = P.trainer.log || []; return P.trainer; }
  const T = (P.trainer = { v: 1, since: Date.now(), g: {}, recent: [], log: [] });
  const all = P.attempted ? (Object.values(P.byTheme || {}).reduce((n, r) => n + r.s, 0) + 1) / (Object.values(P.byTheme || {}).reduce((n, r) => n + r.a, 0) + 2) : 0.5;
  IDS.forEach((g) => {
    let s = 0, a = 0; GROUPS[g][1].forEach((t) => { const r = (P.byTheme || {})[t]; if (r) { s += r.s; a += r.a; } });
    const n = a / 1.5, info = n * K * K * 0.25;             // a puzzle often carries two themes of a group, so count a little less
    const diff = a ? (logit((s + 1) / (a + 2)) - logit(all)) / K : 0;
    T.g[g] = { m: (diff * info) / (info + 1 / V0), v: 1 / (info + 1 / V0), s, a };
  });
  return T;
}

// Learn from one new puzzle: a clean solve above expectation raises its groups, a miss lowers them.
export function learn(P, puzzle, clean, ratingBefore) {
  const T = memory(P), gs = groupsOf(puzzle.themes); if (!gs.length) return;
  const w = 1 / gs.length;
  gs.forEach((g) => {
    const r = T.g[g]; r.a++; if (clean) r.s++;
    const v = Math.min(V0, r.v + 100);                      // skills change, so old results slowly count for less
    const p = sig(K * (ratingBefore + r.m - puzzle.rating));
    r.v = 1 / (1 / v + w * K * K * p * (1 - p));
    r.m = Math.max(-500, Math.min(500, r.m + r.v * w * K * ((clean ? 1 : 0) - p)));
  });
}
const gauss = (rnd) => Math.sqrt(-2 * Math.log(1 - rnd())) * Math.cos(2 * Math.PI * rnd());

// ---------- spaced review of missed puzzles ----------
// Puzzles missed before the trainer existed have no date: they are due straight away.
export const dueMissed = (P, now = Date.now()) => (P.missed || []).filter((m) => (m.due || 0) <= now);
// After a review: a clean solve moves the puzzle to the next, longer gap; after the last one it is learned.
export function review(P, id, clean, now = Date.now()) {
  const i = (P.missed || []).findIndex((m) => m.id === id); if (i < 0) return "";
  const m = P.missed[i];
  if (!clean) { m.box = 0; m.due = now + REVIEW_DAYS[0] * DAY; return "again"; }
  const box = (m.box || 0) + 1;
  if (box >= REVIEW_DAYS.length) { P.missed.splice(i, 1); return "learned"; }
  m.box = box; m.due = now + REVIEW_DAYS[box] * DAY; return "later";
}
export const schedule = (now = Date.now()) => ({ box: 0, due: now + REVIEW_DAYS[0] * DAY });

// Put a puzzle on the retry list (used by the Tactics trainer, Depth Dive and Depth Sprint). Returns true if it is new there.
export function addMissed(P, p) {
  P.missed = Array.isArray(P.missed) ? P.missed : [];
  if (P.missed.some((m) => m.id === p.id)) return false;
  P.missed.unshift({ id: p.id, fen: p.fen, moves: p.moves, rating: p.rating, themes: p.themes, title: p.title || "", opponentFirst: !!p.opponentFirst, ...schedule() });
  P.missed = P.missed.slice(0, 60); return true;
}

// ---------- what to train next ----------
// Returns { kind: "review", puzzle } or { kind: "weak" | "test" | "mix", order: [group ids to try] , group }.
export function choose(P, rnd = Math.random, now = Date.now()) {
  const T = memory(P), last = T.recent.slice(-3), due = dueMissed(P, now);
  if (due.length && last[last.length - 1] !== "review" && rnd() < 0.25) {   // about one puzzle in five once "not twice in a row" is counted
    due.sort((a, b) => (a.due || 0) - (b.due || 0)); return { kind: "review", puzzle: due[0] };
  }
  const tired = last.length === 3 && last.every((x) => x === last[0]) ? last[0] : null;   // never four in a row
  const ids = IDS.filter((g) => g !== tired), u = rnd();
  const by = (f) => ids.map((g) => [g, f(T.g[g])]).sort((a, b) => a[1] - b[1]).map((x) => x[0]);
  if (u < 0.12) return { kind: "mix", order: by(() => rnd()) };
  if (u < 0.30) return { kind: "test", order: by((r) => -r.v + rnd()) };
  return { kind: "weak", order: by((r) => r.m + Math.sqrt(r.v) * gauss(rnd)) };
}
// The puzzle rating that gives this student about a 72% chance in a group.
export function targetRating(P, g) { return Math.max(450, Math.min(2750, P.rating + memory(P).g[g].m - logit(TARGET) / K)); }
export function note(P, kind, g, puzzle, clean) {
  const T = memory(P); T.recent = T.recent.concat([kind === "review" ? "review" : g]).slice(-3);
  T.log = T.log.concat([{ t: Date.now(), k: kind[0], g: g || "", r: puzzle.rating, c: clean ? 1 : 0 }]).slice(-400);
}

// ---------- words for the student ----------
export function summary(P) {
  const T = memory(P);
  const rows = IDS.map((g) => ({ g, name: GROUPS[g][0], ...T.g[g], known: T.g[g].a >= 5, rating: Math.round(P.rating + T.g[g].m) })).sort((a, b) => b.known - a.known || a.m - b.m);
  const d0 = new Date(); d0.setHours(0, 0, 0, 0); const day = T.log.filter((x) => x.t >= d0.getTime());
  return { today: { n: day.length, clean: day.filter((x) => x.c).length }, rows, known: rows.filter((r) => r.known).length, total: IDS.length, due: dueMissed(P).length };
}
export function reason(P, kind, g) {
  if (kind === "review") return "You missed this puzzle before, so it came back for review.";
  if (kind === "focus") return `You chose to train ${GROUPS[g][0].toLowerCase()}.`;
  const r = memory(P).g[g], name = GROUPS[g][0].toLowerCase();
  if (r.a < 5) return `Finding out how strong you are in ${name}.`;
  if (kind === "mix") return `For variety: ${name}.`;
  const n = `${r.s} of ${r.a} solved cleanly so far`;
  return r.m <= -25 ? `One of your weaker areas: ${name} (${n}).` : `Checking ${name} (${n}).`;
}
