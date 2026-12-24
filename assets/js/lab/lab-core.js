// ChessDepth Chess Lab - accounts, access, points and progress.
// Three modes:
//   "firebase" - real Google sign-in; access = admin-granted membership (students/{uid}.lab),
//                a claimed ChessDepth Academy enrollment number (free forever), or the launch offer.
//   "demo"     - everything stored in this browser; open with ?demo=1 (for testing before launch).
//   "closed"   - Firebase not set up yet and no demo requested: the Lab shows "opening soon".
import { pack, unpack } from "./pack.js";
import { merge3, clone, assignInPlace } from "./merge.js";
import { firebaseConfig } from "../firebase-config.js";
import { checkBadges } from "./badges.js";

export const CFG = window.CD_LAB || {};
export const LEVELS = [
  { name: "Pawn", min: 0, icon: "♙" },
  { name: "Knight", min: 250, icon: "♘" },
  { name: "Bishop", min: 600, icon: "♗" },
  { name: "Rook", min: 1200, icon: "♖" },
  { name: "Queen", min: 2500, icon: "♕" },
  { name: "King", min: 5000, icon: "♔" },
];

const LS = {
  get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
  set(k, v) { try { localStorage.setItem(k, v); } catch (e) { /* storage unavailable */ } },
  del(k) { try { localStorage.removeItem(k); } catch (e) { /* storage unavailable */ } },
  works() { try { localStorage.setItem("cd-t", "1"); const ok = localStorage.getItem("cd-t") === "1"; localStorage.removeItem("cd-t"); return ok; } catch (e) { return false; } },
};

let mode = "closed", user = null, access = false, fb = null, progress = null, saveTimer = null, academy = false, enrollmentNo = null;
const listeners = [];
function emit() { const s = state(); listeners.forEach((f) => { try { f(s); } catch (e) { console.error(e); } }); }
export function onChange(f) { listeners.push(f); }
// Launch offer: every signed-in visitor gets full access until the end of `freeUntil` (YYYY-MM-DD).
export function promoEnd() {
  if (!CFG.freeUntil || !/^\d{4}-\d{2}-\d{2}$/.test(CFG.freeUntil)) return null;
  const [y, m, d] = CFG.freeUntil.split("-").map(Number); return new Date(y, m - 1, d, 23, 59, 59);
}
export function promoActive() { const e = promoEnd(); return !!e && Date.now() <= e.getTime(); }
export function promoLabel() { const e = promoEnd(); return e ? e.toLocaleDateString("en-IN", { day: "numeric", month: "long", year: "numeric" }) : ""; }
let paid = false, accessError = false, offline = false;   // offline: the sign-in service could not be reached
export function state() { return { mode, offline, user, access, accessError, paid, academy, enrollment: enrollmentNo, promo: promoActive(), admin: !!(user && isAdminEmail(user.email)) }; }
let adminFor = null; // email whose SHA-256 matched CFG.adminHashes
function isAdminEmail(email) { return !!email && adminFor === String(email).toLowerCase(); }
async function checkAdmin(email) {
  adminFor = null; if (!email) return;
  const e = String(email).toLowerCase();
  try {
    const buf = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(e));
    const hex = [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, "0")).join("");
    if ((CFG.adminHashes || []).includes(hex)) adminFor = e;
  } catch (err) { console.error(err); }
}
// The name shown in the Lab: the player's own name, not the Google account's (often a parent's).
// Order: the name the player set themself > the student's name on their academy enrollment > the Google account name.
function applyName(r) {
  if (!user) return;
  const pn = (r && r.playerName) || "", en = (r && r.enrollName) || "";
  user.name = pn || en || user.googleName || "";
  user.nameSource = pn ? "player" : en ? "enrollment" : "google";
  user.playerName = pn;
  acct(user.uid ? { displayName: user.name, photoURL: user.photoURL, email: user.email, player: true } : null);
}
export function cleanPlayerName(raw) { return String(raw || "").replace(/[<>"`{}\[\]\\]/g, "").replace(/\s+/g, " ").trim().slice(0, 30); }
export async function setPlayerName(raw) {
  const n = cleanPlayerName(raw);
  if (n && !/[A-Za-z\u00C0-\u024F\u0900-\u097F\u0A00-\u0A7F]/.test(n)) throw new Error("Please use letters in the name.");
  if (!user) throw new Error("Please sign in first.");
  if (mode === "demo") { if (n) LS.set("cd-lab-demo-player", n); else LS.del("cd-lab-demo-player"); applyName({ playerName: n }); emit(); return n; }
  if (mode !== "firebase") throw new Error("The Chess Lab isn't connected yet.");
  await fb.setDoc(fb.doc(fb.db, "students", user.uid), { playerName: n }, { merge: true });
  const r = await checkAccess(user); applyName(r);
  const first = firstName(user);
  // Update the name on the leaderboards straight away (only members can write there).
  fb.updateDoc(fb.doc(fb.db, "blindBoard", user.uid), { name: first.slice(0, 30), updated: fb.serverTimestamp() }).catch(() => {});   // only if they are on it already
  for (const col of ["leaderboard", "streakBoard"]) { fb.setDoc(fb.doc(fb.db, col, user.uid), { name: first }, { merge: true }).catch(() => {}); }
  emit(); track("lab_player_name_set", { source: n ? "player" : "reset" });
  return n;
}
export function firstName(u) { return ((u && u.name) || "Student").trim().split(/\s+/)[0]; }

// ---------- dates ----------
export function dayKey(d = new Date()) { return d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0"); }
export function weekKey(d = new Date()) {
  const t = new Date(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()));
  const day = t.getUTCDay() || 7; t.setUTCDate(t.getUTCDate() + 4 - day);
  const y0 = new Date(Date.UTC(t.getUTCFullYear(), 0, 1));
  return t.getUTCFullYear() + "-W" + String(Math.ceil(((t - y0) / 86400000 + 1) / 7)).padStart(2, "0");
}

// ---------- levels ----------
export function levelFor(points) {
  let i = 0; while (i + 1 < LEVELS.length && points >= LEVELS[i + 1].min) i++;
  const cur = LEVELS[i], next = LEVELS[i + 1] || null;
  const pct = next ? Math.round(((points - cur.min) / (next.min - cur.min)) * 100) : 100;
  return { ...cur, index: i, next, pct, toNext: next ? next.min - points : 0 };
}

// ---------- progress ----------
function blankProgress() {
  return { v: 1, points: 0, week: { key: weekKey(), points: 0 }, streak: { last: null, count: 0, best: 0 },
    puzzle: { rating: 1000, solved: 0, attempted: 0, cleanRun: 0, bestRun: 0, byTheme: {}, history: [], seen: [] },
    openings: {}, log: [], pstreak: { best: 0, runs: 0, last: 0, total: 0, history: [], seen: [] },
    rush: { best3: 0, best5: 0, runs: 0, history: [] }, coords: { best: {}, runs: 0 }, endgames: {}, lessons: {}, days: {}, goal: 50,
    play: { games: 0, w: 0, d: 0, l: 0, byLevel: {}, history: [] }, badges: {}, plans: {} };
}
const yesterdayOf = () => { const d = new Date(); d.setDate(d.getDate() - 1); return d; };
function normalise(p) {
  const b = blankProgress(); p = p || {};
  const out = { ...b, ...p, puzzle: { ...b.puzzle, ...(p.puzzle || {}) }, streak: { ...b.streak, ...(p.streak || {}) }, pstreak: { ...b.pstreak, ...(p.pstreak || {}) }, rush: { ...b.rush, ...(p.rush || {}) }, coords: { ...b.coords, ...(p.coords || {}) }, endgames: p.endgames || {}, lessons: p.lessons || {}, days: p.days || {}, week: { ...b.week, ...(p.week || {}) }, openings: p.openings || {}, log: p.log || [], play: { ...b.play, ...(p.play || {}) }, badges: p.badges || {}, plans: p.plans || {}, studies: p.studies || {} };
  if (out.week.key !== weekKey()) out.week = { key: weekKey(), points: 0 };
  // A day streak ends when a whole day is missed.
  if (out.streak.last && out.streak.last !== dayKey() && out.streak.last !== dayKey(yesterdayOf())) out.streak.count = 0;
  return out;
}
// How saving works: every change is written to this browser straight away (so closing the tab or losing the connection
// can't lose it), then to the database a moment later. Before writing, the database copy is checked: if another tab or
// device has saved in the meantime, both sets of changes are merged instead of overwriting each other.
const TAB = Math.random().toString(36).slice(2, 10);
let adopted = {}, base = null, dirty = false, saving = false, retryTimer = null, backup = null, savedFor = null;
let revNo = 0; const newRev = () => TAB + Date.now().toString(36) + (revNo++).toString(36);
const pendingPrefix = (uid) => "cd-lab-pending-" + uid + "-";
function pendingKeys(uid) { try { return Object.keys(localStorage).filter((k) => k.startsWith(pendingPrefix(uid))); } catch (e) { return []; } }
const fromDb = (snap) => normalise(snap.exists() ? unpack(snap.data()) : null);
export async function loadProgress() {
  if (progress) return progress;
  if (mode === "firebase" && user) {
    const uid = user.uid, cur = fromDb(await fb.getDoc(fb.doc(fb.db, "labProgress", uid)));
    if (progress) return progress;                       // another call finished first
    if (!user || user.uid !== uid) throw new Error("The account changed while loading");
    base = clone(cur); progress = cur; savedFor = uid; backup = null; dirty = false;
    // Changes an earlier visit could not save (tab closed, no connection).
    for (const k of pendingKeys(uid)) {
      try {
        const p = JSON.parse(LS.get(k)); if (k.endsWith(TAB) || !p || (!p.closed && Date.now() - p.t < 8000)) continue;   // a tab that is still open saves its own
        LS.del(k); if (p.mine.rev && p.mine.rev === cur.rev) continue;   // it did reach the database
        adopted[p.mine.rev] = p.mine; assignInPlace(progress, normalise(merge3(p.base, p.mine, progress))); dirty = true;
      } catch (e) { LS.del(k); }
    }
    if (dirty) saveProgress();
  } else {
    let p = null; try { p = JSON.parse(LS.get("cd-lab-progress-demo") || "null"); } catch (e) { p = null; }
    progress = normalise(p);
  }
  return progress;
}
export function saveProgress() {
  if (!progress) return;
  if (mode !== "firebase") { LS.set("cd-lab-progress-demo", JSON.stringify(progress)); return; }
  if (!user) return;
  progress.rev = newRev();                               // a mark for this exact version, so it is clear later whether it was saved
  dirty = true; backup = clone(progress);
  keep(user.uid);
  clearTimeout(saveTimer); saveTimer = setTimeout(flush, 400);
}
function keep(uid, closed) { LS.set(pendingPrefix(uid) + TAB, JSON.stringify({ t: Date.now(), closed: !!closed, base, mine: backup })); }
async function flush() {
  clearTimeout(saveTimer); clearTimeout(retryTimer); retryTimer = null;
  if (!progress || !dirty || saving || mode !== "firebase" || !user || user.uid !== savedFor) return;
  const uid = user.uid, key = pendingPrefix(uid) + TAB, ref = fb.doc(fb.db, "labProgress", uid);
  let denied = false; saving = true;
  try {
    if (backup && LS.works() && LS.get(key) === null) base = backup;     // another tab has already taken over and saved these changes
    const theirs = fromDb(await fb.getDoc(ref));
    if (!progress || !user || user.uid !== uid) return;
    if (theirs.rev && adopted[theirs.rev]) base = adopted[theirs.rev];   // a closed page finished its save after we had picked up its changes
    if (theirs.rev !== base.rev) assignInPlace(progress, normalise(merge3(base, progress, theirs)));
    progress.rev = newRev();
    const now = clone(progress); dirty = false; backup = now; keep(uid);
    await fb.setDoc(ref, pack(now));
    base = now;
    if (!dirty) { LS.del(key); backup = null; }
    fb.setDoc(fb.doc(fb.db, "leaderboard", uid), { name: firstName(user), week: now.week.key, weeklyPoints: now.week.points, points: now.points, level: levelFor(now.points).name, updated: fb.serverTimestamp() }).catch((e) => console.warn("Could not update the leaderboard:", e.code || e));
    document.dispatchEvent(new CustomEvent("cdlab:saved", { detail: { ok: true } }));
  } catch (e) {
    dirty = true; console.error("Could not save Lab progress:", e);
    track("lab_save_error", { code: String(e.code || "invalid").slice(0, 40) });
    document.dispatchEvent(new CustomEvent("cdlab:saved", { detail: { ok: false } }));
    denied = e.code === "permission-denied"; if (!denied) retryTimer = setTimeout(flush, 20000);
  } finally { saving = false; if (dirty && progress && !retryTimer && !denied) saveTimer = setTimeout(flush, 400); }
}
addEventListener("pagehide", () => { if (backup && user && user.uid === savedFor && LS.get(pendingPrefix(user.uid) + TAB) !== null) keep(user.uid, true); });
addEventListener("online", flush);
document.addEventListener("visibilitychange", () => { if (document.visibilityState === "hidden") flush(); });

// Add points (and keep the streak and weekly total up to date). Returns what changed.
export function award(points, reason) {
  const p = progress; if (!p) return null;
  const before = levelFor(p.points);
  const today = dayKey(), yesterday = dayKey(yesterdayOf());
  let streakBonus = 0;
  if (p.streak.last !== today) {
    p.streak.count = p.streak.last === yesterday ? p.streak.count + 1 : 1;
    p.streak.best = Math.max(p.streak.best || 0, p.streak.count);
    p.streak.last = today;
    if (p.streak.count > 1) streakBonus = Math.min(5 * p.streak.count, 25);
  }
  const total = Math.max(0, Math.round(points)) + streakBonus;
  if (p.week.key !== weekKey()) p.week = { key: weekKey(), points: 0 };
  p.points += total; p.week.points += total;
  // Points per day for the activity calendar (last 400 days kept).
  p.days = p.days || {}; p.days[today] = (p.days[today] || 0) + total;
  const keys = Object.keys(p.days); if (keys.length > 400) keys.sort().slice(0, keys.length - 400).forEach((k) => delete p.days[k]);
  if (total > 0) { p.log.unshift({ t: Date.now(), pts: total, why: reason + (streakBonus ? " (+" + streakBonus + " streak bonus)" : "") }); p.log = p.log.slice(0, 40); }
  if (LEARN.test(reason) && !/^Puzzle/.test(reason)) p.learnDay = today;   // for the daily plan: the points log only keeps 40 entries
  const fresh = checkBadges(p);
  saveProgress();
  const after = levelFor(p.points);
  const res = { added: total, streakBonus, levelUp: after.index > before.index ? after : null, badges: fresh };
  document.dispatchEvent(new CustomEvent("cdlab:points", { detail: { progress: p, ...res } }));
  if (fresh.length) document.dispatchEvent(new CustomEvent("cdlab:badges", { detail: { badges: fresh } }));
  return res;
}

// ---------- daily training plan ----------
// Four tasks for today, worked out from what the member has done today. Completing all four pays a one-off bonus.
const LEARN = /lesson|endgame|opening|learn|practice|course|positional|coordinates|whole|study/i;
const isToday = (t) => dayKey(new Date(t)) === dayKey();
export function planToday(p) {
  const today = dayKey(), pz = ((p.puzzle.daily || {})[today]) || { a: 0, s: 0 };
  const warm = (p.rush.history || []).some((h) => isToday(h[0])) || (p.pstreak.history || []).some((h) => isToday(h[0])) || !!((p.blind || {}).on || {})[today];
  const learn = p.learnDay === today || (p.log || []).some((l) => isToday(l.t) && LEARN.test(l.why) && !/^Puzzle/.test(l.why));
  const game = (p.play.history || []).some((h) => isToday(h[0]));
  return [
    { id: "warm", done: warm, title: "Warm up", sub: "A Depth Sprint, a Depth Dive or a blindfold round", href: "/lab/rush/", icon: "fa-stopwatch" },
    { id: "puzzles", done: pz.a >= 5, title: "Solve 5 puzzles", sub: `${Math.min(pz.a, 5)} of 5 done today`, href: "/lab/tactics/", icon: "fa-bolt", count: Math.min(pz.a, 5), of: 5 },
    { id: "learn", done: learn, title: "Learn something new", sub: "A lesson, an opening or an endgame", href: "/lab/courses/", icon: "fa-graduation-cap" },
    { id: "play", done: game, title: "Play a game", sub: "Against the computer, at your level", href: "/lab/play/", icon: "fa-chess" },
  ];
}
// Call after any activity: pays the plan bonus once per day when all four tasks are done.
export function checkPlan() {
  const p = progress; if (!p) return null;
  const today = dayKey(); p.plans = p.plans || {};
  if (p.plans[today]) return null;
  if (planToday(p).every((t) => t.done)) { p.plans[today] = Date.now(); const r = award(25, "Daily training plan complete"); document.dispatchEvent(new CustomEvent("cdlab:plan", { detail: r })); return r; }
  return null;
}
document.addEventListener("cdlab:points", (e) => { if (!/Daily training plan/.test((e.detail && e.detail.progress && e.detail.progress.log[0] || {}).why || "")) setTimeout(checkPlan, 0); });

// ---------- Depth Dive ----------
export function recordStreakRun(score) {
  const s = progress.pstreak, newBest = score > (s.best || 0);
  s.runs++; s.last = score; s.total += score; if (newBest) s.best = score;
  s.history.push([Date.now(), score]); s.history = s.history.slice(-50);
  saveProgress();
  if (newBest && mode === "firebase" && user) {
    fb.setDoc(fb.doc(fb.db, "streakBoard", user.uid), { name: firstName(user), best: score, updated: fb.serverTimestamp() }, { merge: true })
      .catch((e) => console.warn("Could not save best streak:", e.code || e));
  }
  return { newBest };
}

// ---------- Blindfold training ----------
// A finished round pays by level, a new medal pays extra. There is a daily limit so points can't be farmed.
const BLIND_PTS = { easy: 5, medium: 8, hard: 12 }, BLIND_MEDAL = 20, BLIND_DAY = 60;
// good: the round was a real try (not all wrong). Returns { added, full } or null when points are not available.
export function awardBlindfold({ drill, level, good, newMedals = 0, medals = 0 }) {
  const p = progress; if (!p || !access) return null;
  const today = dayKey(), b = p.blind = { rounds: 0, best: 0, on: {}, ...(p.blind || {}) };
  b.rounds++; b.best = Math.max(b.best || 0, medals);
  const had = b.on[today] || 0, room = Math.max(0, BLIND_DAY - had), round = good ? Math.min(room, BLIND_PTS[level] || 5) : 0;
  const pts = round + BLIND_MEDAL * newMedals;                 // medals are won once, so they are outside the limit
  if (round || !(today in b.on)) b.on[today] = had + round;
  const keys = Object.keys(b.on).sort(); keys.slice(0, -7).forEach((k) => delete b.on[k]);
  if (!pts) { saveProgress(); setTimeout(checkPlan, 0); return { added: 0, full: good && !room }; }
  const r = award(pts, `Blindfold: ${drill}${newMedals ? " and a new medal" : ""}`);
  return { ...r, full: false };
}
// Medals and rounds from before points were counted (or from another device) show on the Progress page too. No points for them.
export function syncBlindfold(medals, rounds) {
  const p = progress; if (!p || !access) return; const b = p.blind = { rounds: 0, best: 0, on: {}, ...(p.blind || {}) };
  if (medals > b.best || rounds > b.rounds) { b.best = Math.max(b.best, medals); b.rounds = Math.max(b.rounds, rounds); saveProgress(); }
}
// The Blindfold leaderboard is open to everyone who signs in (the trainer is free), so it has its own table.
export async function postBlindfold(medals, rounds) {
  if (mode !== "firebase" || !user || !(rounds > 0)) return;
  await fb.setDoc(fb.doc(fb.db, "blindBoard", user.uid), { name: firstName(user).slice(0, 30), medals: Math.min(30, medals), rounds: Math.min(100000, Math.round(rounds)), updated: fb.serverTimestamp() });
}
export async function blindfoldBoard() {
  if (mode !== "firebase" || !user) return [];
  const snap = await fb.getDocs(fb.query(fb.collection(fb.db, "blindBoard"), fb.orderBy("medals", "desc"), fb.limit(50)));
  const rows = []; snap.forEach((d) => rows.push({ ...d.data(), me: d.id === user.uid }));
  return rows.sort((a, b) => b.medals - a.medals || b.rounds - a.rounds);
}

// ---------- All-time records (Depth Sprint, Coordinates): one row per member in streakBoard ----------
// field: "rush3", "rush5", "coordsFind", "coordsName". Returns true for a new personal best.
export function postRecord(field, score) {
  if (mode === "firebase" && user) {
    fb.setDoc(fb.doc(fb.db, "streakBoard", user.uid), { name: firstName(user), [field]: score, updated: fb.serverTimestamp() }, { merge: true })
      .catch((e) => console.warn("Could not save record:", e.code || e));
  }
}
const SAMPLE = [["Kabir", 1], ["Aarav", .8], ["Diya", .66], ["Meera", .5], ["Anaya", .33], ["Vihaan", .2]];
export async function recordBoard(field, myBest, scale) {
  if (mode === "firebase") {
    const snap = await fb.getDocs(fb.query(fb.collection(fb.db, "streakBoard"), fb.orderBy(field, "desc"), fb.limit(20)));
    const rows = []; snap.forEach((d) => { const v = d.data()[field]; if (typeof v === "number" && v > 0) rows.push({ uid: d.id, name: d.data().name, best: v, me: user && d.id === user.uid }); });
    return { sample: false, rows };
  }
  const rows = SAMPLE.map(([n, f]) => ({ name: n, best: Math.round(scale * f) })).concat([{ name: firstName(user) + " (you)", best: myBest || 0, me: true }]);
  return { sample: true, rows: rows.sort((a, b) => b.best - a.best) };
}
export async function streakLeaderboard() {
  if (mode === "firebase") {
    const snap = await fb.getDocs(fb.query(fb.collection(fb.db, "streakBoard"), fb.orderBy("best", "desc"), fb.limit(20)));
    const rows = []; snap.forEach((d) => rows.push({ uid: d.id, ...d.data(), me: user && d.id === user.uid }));
    return { sample: false, rows: rows.sort((a, b) => b.best - a.best).slice(0, 20) };
  }
  const me = { name: firstName(user) + " (you)", best: progress ? progress.pstreak.best : 0, me: true };
  const sample = [["Kabir", 41], ["Aarav", 33], ["Diya", 27], ["Meera", 19], ["Anaya", 12], ["Vihaan", 8]].map(([n, b]) => ({ name: n, best: b }));
  return { sample: true, rows: sample.concat([me]).sort((a, b) => b.best - a.best) };
}

// ---------- leaderboard ----------
export async function leaderboard() {
  const wk = weekKey();
  if (mode === "firebase") {
    const q = fb.query(fb.collection(fb.db, "leaderboard"), fb.where("week", "==", wk), fb.limit(200));
    const snap = await fb.getDocs(q);
    const rows = []; snap.forEach((d) => rows.push({ uid: d.id, ...d.data(), me: user && d.id === user.uid }));
    return { sample: false, rows: rows.sort((a, b) => b.weeklyPoints - a.weeklyPoints).slice(0, 20) };
  }
  const me = { uid: "me", name: firstName(user) + " (you)", weeklyPoints: progress ? progress.week.points : 0, me: true };
  const sample = [["Aarav", 340], ["Diya", 275], ["Kabir", 210], ["Meera", 160], ["Vihaan", 95], ["Anaya", 40]].map(([n, p]) => ({ name: n, weeklyPoints: p }));
  return { sample: true, rows: sample.concat([me]).sort((a, b) => b.weeklyPoints - a.weeklyPoints) };
}

// ---------- sign in / access ----------
export async function signIn() {
  if (mode === "demo") { user = { uid: "demo", name: "Demo Student", email: "demo@chessdepth.in" }; LS.set("cd-lab-demo-user", JSON.stringify(user)); paid = LS.get("cd-lab-demo-access") === "1"; enrollmentNo = LS.get("cd-lab-demo-enrollment"); academy = !!enrollmentNo; access = paid || academy || promoActive(); progress = null; emit(); return; }
  if (mode !== "firebase") return;
  const provider = new fb.GoogleAuthProvider(); provider.setCustomParameters({ prompt: "select_account" });
  try { await fb.signInWithPopup(fb.auth, provider); }
  catch (e) { if (e.code === "auth/popup-blocked" || e.code === "auth/operation-not-supported-in-this-environment") await fb.signInWithRedirect(fb.auth, provider); else if (e.code !== "auth/popup-closed-by-user" && e.code !== "auth/cancelled-popup-request") throw e; }
}
export async function signOut() {
  if (mode === "demo") { LS.del("cd-lab-demo-user"); user = null; access = false; paid = false; academy = false; enrollmentNo = null; progress = null; emit(); return; }
  if (mode === "firebase") { await Promise.race([flush(), new Promise((r) => setTimeout(r, 2500))]); await fb.signOut(fb.auth); }
}
export function unlockDemo() { if (mode !== "demo") return; LS.set("cd-lab-demo-access", "1"); paid = true; access = true; emit(); }
export function exitDemo() { ["cd-lab-demo", "cd-lab-demo-user", "cd-lab-demo-access", "cd-lab-demo-enrollment"].forEach(LS.del); location.href = location.pathname; }
export function resetDemoProgress() { LS.del("cd-lab-progress-demo"); progress = null; }

async function checkAccess(u) {
  try {
    const ref = fb.doc(fb.db, "students", u.uid);
    const snap = await fb.getDoc(ref);
    const d = snap.exists() ? snap.data() : {};
    const base = { name: u.googleName || "", email: u.email || "", photoURL: u.photoURL || "", lastLogin: fb.serverTimestamp() };
    if (!snap.exists()) base.firstLogin = fb.serverTimestamp();
    fb.setDoc(ref, base, { merge: true }).catch(() => {});
    const until = d.labUntil && d.labUntil.toMillis ? d.labUntil.toMillis() : null;
    const isPaid = d.lab === true && (!until || until > Date.now());
    let isAcademy = false, enrollName = "";
    if (d.enrollment) {
      try {
        const e = await fb.getDoc(fb.doc(fb.db, "enrollments", d.enrollment));
        isAcademy = e.exists() && e.data().claimedBy === u.uid && e.data().active !== false;
        if (isAcademy) enrollName = String(e.data().name || "").trim();
      } catch (err) { /* not linked to this account */ }
    }
    return { paid: isPaid, academy: isAcademy, enrollment: isAcademy ? d.enrollment : null, playerName: String(d.playerName || "").trim(), enrollName };
  } catch (e) { console.warn("Access check failed:", e.code || e); return { paid: false, academy: false, enrollment: null, playerName: "", enrollName: "", error: true }; }
}

// ChessDepth Academy students unlock the Lab for free, forever, with their enrollment number.
export function normalizeEnrollment(raw) { return String(raw || "").trim().toUpperCase().replace(/\s+/g, "").replace(/\//g, "-"); }
export async function claimEnrollment(raw) {
  const no = normalizeEnrollment(raw);
  if (!/^[A-Z0-9][A-Z0-9_.-]{1,39}$/.test(no)) throw new Error("Please enter your enrollment number exactly as given by the academy.");
  if (!user) throw new Error("Please sign in first.");
  if (mode === "demo") { LS.set("cd-lab-demo-enrollment", no); enrollmentNo = no; academy = true; access = true; emit(); return no; }
  if (mode !== "firebase") throw new Error("The Chess Lab isn't connected yet.");
  try {
    await fb.updateDoc(fb.doc(fb.db, "enrollments", no), { claimedBy: user.uid, claimedEmail: user.email || "", claimedAt: fb.serverTimestamp() });
  } catch (e) {
    throw new Error("We couldn't find that enrollment number, or it's already linked to another account. Check the number, or WhatsApp us on +91 98230 29262.");
  }
  await fb.setDoc(fb.doc(fb.db, "students", user.uid), { enrollment: no }, { merge: true });
  const r = await checkAccess(user);
  paid = r.paid; academy = r.academy; enrollmentNo = r.enrollment; applyName(r); access = paid || academy || promoActive(); emit();   // keep the progress object: open pages are using it
  track("lab_enrollment_linked", {});
  return no;
}

const acct = (u) => { try { if (window.cdAccount) window.cdAccount.set(u); } catch (e) { /* header only */ } };
async function initFirebase() {
  const V = "10.12.2";
  const [appMod, authMod, fsMod] = await Promise.all([
    import(`https://www.gstatic.com/firebasejs/${V}/firebase-app.js`),
    import(`https://www.gstatic.com/firebasejs/${V}/firebase-auth.js`),
    import(`https://www.gstatic.com/firebasejs/${V}/firebase-firestore.js`),
  ]);
  const app = appMod.getApps().length ? appMod.getApp() : appMod.initializeApp(firebaseConfig);
  fb = { ...authMod, ...fsMod, auth: authMod.getAuth(app), db: fsMod.getFirestore(app) };
  fb.getRedirectResult(fb.auth).catch(() => {});
  await new Promise((resolve) => {
    let first = true;
    fb.onAuthStateChanged(fb.auth, async (u) => {
      const before = user && user.uid;
      user = u ? { uid: u.uid, name: u.displayName || "", googleName: u.displayName || "", email: u.email || "", photoURL: u.photoURL || "" } : null;
      acct(u);
      await checkAdmin(user && user.email);
      const r = user ? await checkAccess(user) : { paid: false, academy: false, enrollment: null };
      paid = r.paid; academy = r.academy; enrollmentNo = r.enrollment;
      applyName(r);
      accessError = !!r.error;
      access = !!user && (paid || academy || promoActive());
      if (before !== (user && user.uid)) { progress = null; dirty = false; }
      if (first) { first = false; resolve(); } else emit();
    });
  });
}

export async function initLab() {
  const configured = firebaseConfig.apiKey && !String(firebaseConfig.apiKey).startsWith("PASTE");
  const params = new URLSearchParams(location.search);
  if (params.get("demo") === "1") LS.set("cd-lab-demo", "1");
  if (params.get("demo") === "0") { ["cd-lab-demo", "cd-lab-demo-user", "cd-lab-demo-access"].forEach(LS.del); }
  if (configured) {
    mode = "firebase";
    try { await initFirebase(); } catch (e) { console.error(e); mode = "closed"; offline = true; }
  } else if (LS.get("cd-lab-demo") === "1") {
    mode = "demo";
    try { user = JSON.parse(LS.get("cd-lab-demo-user") || "null"); } catch (e) { user = null; }
    if (user) { user.googleName = user.googleName || user.name; applyName({ playerName: LS.get("cd-lab-demo-player") || "" }); }
    paid = !!user && LS.get("cd-lab-demo-access") === "1";
    enrollmentNo = user ? LS.get("cd-lab-demo-enrollment") : null; academy = !!enrollmentNo;
    access = !!user && (paid || academy || promoActive());
  } else {
    mode = "closed";
  }
  return state();
}

// Firestore helpers for the admin page (rules only allow admins to use these).
export async function adminListStudents() {
  const snap = await fb.getDocs(fb.collection(fb.db, "students"));
  const rows = []; snap.forEach((d) => rows.push({ uid: d.id, ...d.data() })); return rows;
}
export async function adminSetAccess(uid, on, untilDate) {
  const data = { lab: !!on, labUntil: untilDate ? fb.Timestamp.fromDate(untilDate) : null, labUpdated: fb.serverTimestamp() };
  await fb.setDoc(fb.doc(fb.db, "students", uid), data, { merge: true });
}

// Enrollment numbers (admin only; the rules enforce it).
export async function adminListEnrollments() {
  const snap = await fb.getDocs(fb.collection(fb.db, "enrollments"));
  const rows = []; snap.forEach((d) => rows.push({ no: d.id, ...d.data() })); return rows;
}
export async function adminAddEnrollments(list) {
  const batch = fb.writeBatch(fb.db);
  list.forEach(({ no, name }) => batch.set(fb.doc(fb.db, "enrollments", no), { name: name || "", active: true, addedAt: fb.serverTimestamp() }, { merge: true }));
  await batch.commit();
}
export async function adminSetEnrollment(no, data) { await fb.setDoc(fb.doc(fb.db, "enrollments", no), data, { merge: true }); }
export async function adminReleaseEnrollment(no) { await fb.setDoc(fb.doc(fb.db, "enrollments", no), { claimedBy: null, claimedEmail: null, claimedAt: null }, { merge: true }); }

// Quiz links (admin only to write; academy students can read them in the Student Area).
export async function adminListQuizLinks() {
  const snap = await fb.getDocs(fb.collection(fb.db, "quizLinks"));
  const out = {}; snap.forEach((d) => { out[d.id] = d.data().url || ""; }); return out;
}
export async function adminSetQuizLink(id, url) {
  if (url) await fb.setDoc(fb.doc(fb.db, "quizLinks", id), { url, updated: fb.serverTimestamp() });
  else await fb.deleteDoc(fb.doc(fb.db, "quizLinks", id));
}

// Reviews (admin only): list every review, hide/unhide, reply publicly.
export async function adminListReviews() {
  const snap = await fb.getDocs(fb.collection(fb.db, "reviews"));
  const rows = []; snap.forEach((d) => rows.push({ id: d.id, ...d.data() })); return rows;
}
export async function adminUpdateReview(id, data) {
  const body = { ...data };
  if ("reply" in body) body.replyAt = fb.serverTimestamp();
  await fb.updateDoc(fb.doc(fb.db, "reviews", id), body);
}

export function track(name, params) { try { if (typeof window.gtag === "function") window.gtag("event", name, params || {}); } catch (e) { /* ignore */ } }

// ---------- Studies (Lichess-style: chapters with moves, variations, comments, arrows) ----------
// studies/{id}: { owner, ownerName, title, desc, chapters: [{ id, title, orient, quiz, data (JSON tree) }],
//                 sharedWith: [enrollment numbers], created, updated }
// Owners edit their own studies; admins (coaches) can also share with enrollment numbers;
// academy students read the studies shared with their enrollment number. Demo mode keeps them in this browser.
const DEMO_STUDIES = "cd-lab-studies-demo";
function demoStudies() { try { return JSON.parse(LS.get(DEMO_STUDIES) || "{}"); } catch (e) { return {}; } }
function sortStudies(rows) { return rows.sort((a, b) => (b.updatedMs || 0) - (a.updatedMs || 0)); }
function studyRow(id, d) { return { id, ...d, updatedMs: d.updated && d.updated.toMillis ? d.updated.toMillis() : (d.updatedMs || 0) }; }
export function newStudyId() { return Date.now().toString(36) + Math.random().toString(36).slice(2, 8); }
export async function listMyStudies() {
  if (mode === "firebase" && user) {
    const snap = await fb.getDocs(fb.query(fb.collection(fb.db, "studies"), fb.where("owner", "==", user.uid)));
    const rows = []; snap.forEach((d) => rows.push(studyRow(d.id, d.data()))); return sortStudies(rows);
  }
  return sortStudies(Object.entries(demoStudies()).map(([id, d]) => studyRow(id, d)));
}
export async function listSharedStudies() {
  if (mode === "firebase" && user && enrollmentNo && academy) {
    const snap = await fb.getDocs(fb.query(fb.collection(fb.db, "studies"), fb.where("sharedWith", "array-contains", enrollmentNo)));
    const rows = []; snap.forEach((d) => { if (d.data().owner !== user.uid) rows.push(studyRow(d.id, d.data())); }); return sortStudies(rows);
  }
  return [];
}
export async function getStudy(id) {
  if (mode === "firebase") { const s = await fb.getDoc(fb.doc(fb.db, "studies", id)); return s.exists() ? studyRow(s.id, s.data()) : null; }
  const d = demoStudies()[id]; return d ? studyRow(id, d) : null;
}
export async function saveStudy(id, data, isNew) {
  const body = { ...data }; delete body.id; delete body.updatedMs;
  if (mode === "firebase" && user) {
    body.updated = fb.serverTimestamp();
    if (isNew) { body.created = fb.serverTimestamp(); body.owner = user.uid; body.ownerName = firstName(user); body.sharedWith = body.sharedWith || []; }
    else { delete body.owner; delete body.created; delete body.ownerName; }
    await fb.setDoc(fb.doc(fb.db, "studies", id), body, { merge: !isNew });
    return;
  }
  const all = demoStudies(); all[id] = { ...(all[id] || { owner: "demo", ownerName: "Demo", sharedWith: [] }), ...body, updatedMs: Date.now() };
  LS.set(DEMO_STUDIES, JSON.stringify(all));
}
export async function deleteStudy(id) {
  if (mode === "firebase") { await fb.deleteDoc(fb.doc(fb.db, "studies", id)); return; }
  const all = demoStudies(); delete all[id]; LS.set(DEMO_STUDIES, JSON.stringify(all));
}
// Coaches (admins) share a study with enrollment numbers. The rules allow only admins to set sharedWith.
export async function shareStudy(id, list) {
  const clean = [...new Set((list || []).map(normalizeEnrollment).filter(Boolean))].slice(0, 300);
  if (mode === "firebase") { await fb.updateDoc(fb.doc(fb.db, "studies", id), { sharedWith: clean, updated: fb.serverTimestamp() }); return clean; }
  const all = demoStudies(); if (all[id]) { all[id].sharedWith = clean; LS.set(DEMO_STUDIES, JSON.stringify(all)); } return clean;
}
// Interactive chapters a student has completed (kept in their progress; points the first time only).
export function studyDone(studyId, chapterId) { return !!(progress && progress.studies && progress.studies[studyId + "/" + chapterId]); }
export function markStudyDone(studyId, chapterId) {
  if (!progress) return null; progress.studies = progress.studies || {};
  const k = studyId + "/" + chapterId; if (progress.studies[k]) return null;
  progress.studies[k] = Date.now(); return award(15, "Study chapter completed");
}
