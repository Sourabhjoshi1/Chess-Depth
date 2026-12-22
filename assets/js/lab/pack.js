// ChessDepth Chess Lab - make progress safe to store in Firestore.
// Firestore refuses a list inside a list, for example history: [[time, rating], ...], and undefined values.
// pack() wraps each inner list as { _l: [...] }; unpack() turns it back, so the rest of the Lab can keep using plain lists.
export function pack(v, inList = false) {
  if (Array.isArray(v)) { const a = v.map((x) => (x === undefined ? null : pack(x, true))); return inList ? { _l: a } : a; }
  if (v && typeof v === "object") { const o = {}; for (const k of Object.keys(v)) if (v[k] !== undefined) o[k] = pack(v[k]); return o; }
  return typeof v === "number" && !Number.isFinite(v) ? null : v;
}
export function unpack(v) {
  if (Array.isArray(v)) return v.map(unpack);
  if (v && typeof v === "object") {
    if (Array.isArray(v._l)) return v._l.map(unpack);
    if (Object.getPrototypeOf(v) !== Object.prototype) return v;   // timestamps and other database types stay as they are
    const o = {}; for (const k of Object.keys(v)) o[k] = unpack(v[k]); return o;
  }
  return v;
}
