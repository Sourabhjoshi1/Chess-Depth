// ChessDepth Chess Lab - combine progress changed in two places (two tabs, or a phone and a laptop).
// merge3(base, mine, theirs): base is what this tab last loaded or saved, mine is this tab now, theirs is what the
// database holds now. Whatever only one side changed is kept; when both changed, counters add up, bests take the
// better value and lists are joined.
export const clone = (v) => (v === undefined ? undefined : JSON.parse(JSON.stringify(v)));
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const isObj = (v) => v && typeof v === "object" && !Array.isArray(v);
const CAPS = { history: 120, log: 40, missed: 60, seen: 3000, recent: 3 };
const MAXED = new Set(["best", "bestRun", "best3", "best5", "count", "last", "since"]);
const itemKey = (x) => (isObj(x) && x.id != null ? "id:" + x.id : JSON.stringify(x));
const timeOf = (x) => (Array.isArray(x) ? x[0] : isObj(x) ? x.t : NaN);

function mergeList(base, mine, theirs, path) {
  const b = new Map((base || []).map((x) => [itemKey(x), x])), m = new Map(mine.map((x) => [itemKey(x), x])), t = new Set(theirs.map(itemKey));
  const kept = theirs.filter((x) => !(b.has(itemKey(x)) && !m.has(itemKey(x))))              // this tab removed it
    .map((x) => { const k = itemKey(x), y = m.get(k); return y !== undefined && b.has(k) && !same(y, b.get(k)) ? y : x; });
  const added = mine.filter((x) => !b.has(itemKey(x)) && !t.has(itemKey(x)));
  const key = path[path.length - 1], cap = path.includes("trainer") && key === "log" ? 400 : CAPS[key];
  const newestFirst = (key === "log" && !path.includes("trainer")) || key === "missed";
  let out = newestFirst ? added.concat(kept) : kept.concat(added);
  if (out.length && out.every((x) => timeOf(x) > 1e11)) out.sort((p, q) => (newestFirst ? timeOf(q) - timeOf(p) : timeOf(p) - timeOf(q)));
  if (cap && out.length > cap) out = newestFirst ? out.slice(0, cap) : out.slice(-cap);
  return out;
}
export function merge3(base, mine, theirs, path = []) {
  if (same(mine, theirs) || same(theirs, base)) return clone(mine);
  if (same(mine, base)) return clone(theirs);
  if (mine === undefined || mine === null) return clone(theirs);
  if (theirs === undefined || theirs === null) return clone(mine);
  const key = path[path.length - 1];
  if (Array.isArray(mine) && Array.isArray(theirs)) return clone(mergeList(Array.isArray(base) ? base : [], mine, theirs, path));
  if (isObj(mine) && isObj(theirs)) {
    if (key === "week" && mine.key !== theirs.key) return clone(mine.key > theirs.key ? mine : theirs);   // a new week starts from zero
    const o = {}, b = isObj(base) ? base : {};
    for (const k of new Set([...Object.keys(theirs), ...Object.keys(mine)])) {
      if (!(k in mine) && k in b && same(theirs[k], b[k])) continue;                       // deleted here, unchanged there
      if (!(k in theirs) && k in b && same(mine[k], b[k])) continue;                       // deleted there, unchanged here
      const v = merge3(b[k], mine[k], theirs[k], path.concat(k)); if (v !== undefined) o[k] = v;
    }
    return o;
  }
  if (typeof mine === "number" && typeof theirs === "number") {
    if (Math.max(mine, theirs) > 1e11) return Math.max(mine, theirs);                      // dates
    if (path[0] === "openings" && key === "best") return Math.min(mine, theirs);           // fewest mistakes
    if (MAXED.has(key) || path.includes("stars") || path.includes("best")) return Math.max(mine, theirs);
    if (["v", "m", "box", "goal", "cleanRun"].includes(key)) return mine;
    return theirs + mine - (typeof base === "number" ? base : 0);
  }
  if (typeof mine === "boolean" && typeof theirs === "boolean") return mine || theirs;
  if (typeof mine === "string" && typeof theirs === "string" && /^\d{4}-/.test(mine + "") && /^\d{4}-/.test(theirs)) return mine > theirs ? mine : theirs;
  return clone(mine);
}
// Copy src into dst without replacing the objects a page already holds on to.
export function assignInPlace(dst, src) {
  for (const k of Object.keys(dst)) if (!(k in src)) delete dst[k];
  for (const k of Object.keys(src)) { if (isObj(dst[k]) && isObj(src[k])) assignInPlace(dst[k], src[k]); else dst[k] = src[k]; }
  return dst;
}
