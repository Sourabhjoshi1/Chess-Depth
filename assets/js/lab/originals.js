// ChessDepth Chess Lab - ChessDepth Originals: the collections, with the student's progress in each.
import { startLabPage, esc } from "./shell.js";
import { COLLECTIONS, loadOriginals, inCollection } from "./originals-data.js";

startLabPage({ toolName: "ChessDepth Originals", ready: run });

async function run(st, prog) {
  const list = document.getElementById("or-list"), sum = document.getElementById("or-sum");
  let all;
  try { all = await loadOriginals(); } catch (e) { list.innerHTML = `<p class="lab-sub">The puzzles could not be loaded. Check your internet connection, then refresh the page.</p>`; return; }
  const seen = new Set(prog.puzzle.seen || []), tried = (l) => l.filter((p) => seen.has(p.id)).length;
  sum.textContent = `You have tried ${tried(all)} of ${all.length} puzzles.`;
  list.innerHTML = Object.entries(COLLECTIONS).map(([key, [name, icon, text]]) => {
    const l = inCollection(all, key); if (!l.length) return "";
    const n = tried(l), pct = Math.round((100 * n) / l.length);
    return `<li><a class="or-card" href="/lab/tactics/?set=originals&amp;col=${key}">
      <i class="fas ${icon}" aria-hidden="true"></i>
      <span class="or-name">${esc(name)}</span><span class="or-text">${esc(text)}</span>
      <span class="or-meta">${l.length} puzzles, rated ${l[0].rating} to ${l[l.length - 1].rating}</span>
      <span class="or-bar" aria-hidden="true"><span style="width:${pct}%"></span></span>
      <span class="or-go">${n === 0 ? "Start" : n < l.length ? `Continue: ${n} of ${l.length} tried` : "All tried. Go again"}</span></a></li>`;
  }).join("");
}
