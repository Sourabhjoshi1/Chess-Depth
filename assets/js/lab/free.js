// ChessDepth Chess Lab - helpers for the free trainers (Blunder check, Time scramble, Find the plan):
// results kept on this device for everyone, and Lab points for signed-in members.
import { award, track } from "./lab-core.js";

export function getLocal(key, def) {
  try { const v = localStorage.getItem("cd-free-" + key); return v ? { ...def, ...JSON.parse(v) } : { ...def }; } catch (e) { return { ...def }; }
}
export function setLocal(key, val) { try { localStorage.setItem("cd-free-" + key, JSON.stringify(val)); } catch (e) { /* private window */ } }

// Points only for members whose progress is loaded; everyone else just keeps local stats.
export function memberPoints(st, prog, pts, why) {
  if (!(st && st.user && st.access && prog) || !(pts > 0)) return null;
  try { return award(pts, why); } catch (e) { console.error(e); return null; }
}
export { track };

// Level bands used by the free trainers. Members start at their puzzle rating.
export const BANDS = [
  { id: "beginner", name: "Beginner", min: 500, max: 999, note: "under 1000" },
  { id: "club", name: "Club player", min: 1000, max: 1399, note: "1000 to 1400" },
  { id: "strong", name: "Strong player", min: 1400, max: 1999, note: "1400 and up" },
];
export function bandFor(rating) { return rating >= 1400 ? "strong" : rating >= 1000 ? "club" : "beginner"; }

export function shuffle(a) { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }
export const wait = (ms) => new Promise((r) => setTimeout(r, ms));

// Today's free 10-minute plan (Lab home): which free tasks were done today, on this device.
export function dayKey(d = new Date()) { return d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0"); }
export function markFree(task) {
  const t = getLocal("today", {}); const k = dayKey();
  if (t.day !== k) { t.day = k; t.done = {}; }
  t.done = { ...(t.done || {}), [task]: true }; setLocal("today", t);
}
export function freeDone() { const t = getLocal("today", {}); return t.day === dayKey() ? (t.done || {}) : {}; }
