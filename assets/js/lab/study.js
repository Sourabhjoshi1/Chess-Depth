// ChessDepth Chess Lab - Studies (like Lichess studies): chapters with moves, variations, comments, arrows,
// PGN import/export, Stockfish analysis, interactive quiz chapters, and coach sharing by enrollment number.
import { startLabPage, toast, esc } from "./shell.js";
import { listMyStudies, listSharedStudies, getStudy, saveStudy, deleteStudy, shareStudy, newStudyId, adminListEnrollments, studyDone, markStudyDone, track } from "./lab-core.js";
import { makeBoard, Chess } from "./board.js";
import { mountEditor } from "./position-editor.js";
import { topLines } from "./engine.js";
import { START, NAG, newRoot, addMove, parsePgn, toPgn, findPath, strip, revive, nid } from "./pgn.js";

const $ = (id) => document.getElementById(id);
const MAX_BYTES = 900000;                 // Firestore documents are limited to 1 MB
let ST = null, board = null;
let S = null, trees = [], ci = 0, cur = null, editable = false, dirty = false, saveTimer = null;
let engineOn = false, engineTok = 0, quiz = null;

startLabPage({ toolName: "Studies", ready: async (st) => { ST = st; await init(); } });

// ---------------- list ----------------
async function init() {
  board = await makeBoard($("sd-board"), { onUserMove, canDrag: () => !!S && !quiz?.busy && !quiz?.done, continueHere: () => !!S && !quiz?.busy });
  const el = $("sd-board");
  // Save drawn arrows on the current move (right-button drawing, or the pencil on phones).
  const syncShapes = () => setTimeout(() => {
    if (!cur || !editable || quiz) return;
    const now = JSON.stringify(board.draw.shapes), was = JSON.stringify(cur.shapes || []);
    if (now !== was) { cur.shapes = board.draw.shapes; touch(); }
  }, 0);
  el.addEventListener("pointerup", (e) => { if (e.button === 2 || el.classList.contains("cd-pen-on")) syncShapes(); }, true);
  document.addEventListener("click", (e) => { if (e.target.closest(".cd-pen-clear")) syncShapes(); });
  wire();
  window.addEventListener("hashchange", route);
  await route();
}

async function route() {
  const id = location.hash.slice(1);
  if (id) { await openStudy(id); return; }
  if (dirty) await flush();
  S = null; quiz = null; $("sd-view").classList.add("hidden"); $("sd-home").classList.remove("hidden");
  await renderHome();
}

function card(s, shared) {
  const n = (s.chapters || []).length, when = s.updatedMs ? new Date(s.updatedMs).toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" }) : "";
  const quizN = (s.chapters || []).filter((c) => c.quiz).length;
  const doneN = shared ? (s.chapters || []).filter((c) => c.quiz && studyDone(s.id, c.id)).length : 0;
  return `<a class="sd-card" href="#${esc(s.id)}"><span class="sd-card-ic"><i class="fas fa-${shared ? "chalkboard-teacher" : "book"}"></i></span>
    <b>${esc(s.title || "Untitled study")}</b>
    <small>${n} chapter${n === 1 ? "" : "s"}${quizN ? ` · ${quizN} quiz${quizN === 1 ? "" : "zes"}` : ""}${shared ? ` · by ${esc(s.ownerName || "your coach")}` : ""}${when ? ` · ${when}` : ""}</small>
    ${shared && quizN ? `<span class="sd-card-done">${doneN} of ${quizN} quizzes done</span>` : ""}
    ${!shared && (s.sharedWith || []).length ? `<span class="sd-card-share"><i class="fas fa-share-alt"></i> Shared with ${s.sharedWith.length}</span>` : ""}</a>`;
}
async function renderHome() {
  $("sd-mine").innerHTML = $("sd-shared").innerHTML = `<p class="lab-loading"><i class="fas fa-circle-notch fa-spin"></i> Loading…</p>`;
  try {
    const [all, shared] = await Promise.all([listMyStudies(), listSharedStudies().catch(() => [])]);
    const mine = all.filter((s) => s.kind !== "tournament");   // Tournament Prep keeps its spaces in the same store
    $("sd-mine").innerHTML = mine.length ? mine.map((s) => card(s, false)).join("")
      : `<p class="sd-empty">No studies yet. Press <b>New study</b> to start one, or import a PGN of your own games.</p>`;
    $("sd-shared").innerHTML = shared.length ? shared.map((s) => card(s, true)).join("")
      : `<p class="sd-empty">${ST.academy ? "Your coach hasn't shared a study with you yet." : "Academy students see the studies their coach shares here. Link your enrollment number with <b>Academy student?</b> at the top."}</p>`;
  } catch (e) {
    console.error(e); $("sd-mine").innerHTML = `<p class="sd-empty">Couldn't load your studies. Please refresh the page.</p>`; $("sd-shared").innerHTML = "";
  }
}

// ---------------- open / save ----------------
async function openStudy(id) {
  if (dirty) await flush();
  let s = null; try { s = await getStudy(id); } catch (e) { console.error(e); }
  if (!s) { toast("That study couldn't be opened. It may have been deleted or not shared with you."); location.hash = ""; return; }
  S = s; S.chapters = S.chapters && S.chapters.length ? S.chapters : [{ id: nid(), title: "Chapter 1", orient: "w", quiz: false, data: JSON.stringify(strip(newRoot())) }];
  trees = S.chapters.map((c) => { try { return revive(JSON.parse(c.data)); } catch (e) { return newRoot(); } });
  const me = ST.user && ST.user.uid;
  editable = ST.mode === "demo" || S.owner === me;
  $("sd-home").classList.add("hidden"); $("sd-view").classList.remove("hidden");
  $("sd-title").value = S.title || ""; $("sd-title").readOnly = !editable;
  $("sd-owner").textContent = editable ? ((S.sharedWith || []).length ? `Shared with ${S.sharedWith.length} student${S.sharedWith.length === 1 ? "" : "s"}` : "Only you can see this study") : `Shared by ${S.ownerName || "your coach"}`;
  $("sd-addch").classList.toggle("hidden", !editable);
  $("sd-del").classList.toggle("hidden", !editable);
  $("sd-share").classList.toggle("hidden", !(editable && ST.admin && ST.mode === "firebase"));
  $("sd-copy").classList.toggle("hidden", editable);
  $("sd-edit").classList.toggle("hidden", !editable);
  $("sd-chset").classList.toggle("hidden", false);
  ["sd-chname", "sd-chblack", "sd-chquiz", "sd-delch"].forEach((x) => { $(x).disabled = !editable; });
  $("sd-editstart").classList.toggle("hidden", !editable);
  track("study_open", { shared: !editable });
  selectChapter(0);
}
function touch() { if (!editable) return; dirty = true; $("sd-save").textContent = "Saving…"; clearTimeout(saveTimer); saveTimer = setTimeout(flush, 1500); }
async function flush() {
  if (!S || !editable || !dirty) return;
  clearTimeout(saveTimer); dirty = false;
  S.chapters.forEach((c, i) => { c.data = JSON.stringify(strip(trees[i])); });
  const body = { title: ($("sd-title").value || "Untitled study").slice(0, 80), chapters: S.chapters };
  if (JSON.stringify(body).length > MAX_BYTES) { dirty = true; $("sd-save").textContent = "This study is too big to save. Split it into two studies."; return; }
  try { await saveStudy(S.id, body, false); $("sd-save").textContent = "All changes saved"; }
  catch (e) { console.error(e); dirty = true; $("sd-save").textContent = "Couldn't save. Check your connection; we'll try again."; saveTimer = setTimeout(flush, 5000); }
}
window.addEventListener("beforeunload", (e) => { if (dirty) { flush(); e.preventDefault(); e.returnValue = ""; } });

// ---------------- chapters ----------------
function chapterList() {
  $("sd-chlist").innerHTML = S.chapters.map((c, i) => {
    const done = !editable && c.quiz && studyDone(S.id, c.id);
    return `<li><button type="button" data-ch="${i}" class="${i === ci ? "is-cur" : ""}"><span class="sd-chn">${i + 1}</span><span>${esc(c.title || "Chapter " + (i + 1))}</span>${c.quiz ? `<i class="fas ${done ? "fa-check-circle sd-done" : "fa-question-circle"}" title="${done ? "Quiz completed" : "Interactive quiz"}"></i>` : ""}</button></li>`;
  }).join("");
}
function selectChapter(i) {
  ci = Math.max(0, Math.min(i, S.chapters.length - 1)); const c = S.chapters[ci];
  chapterList();
  $("sd-chtitle").textContent = c.title || "Chapter " + (ci + 1);
  $("sd-chname").value = c.title || ""; $("sd-chblack").checked = c.orient === "b"; $("sd-chquiz").checked = !!c.quiz;
  board.orient(c.orient === "b" ? "b" : "w");
  quiz = null;
  if (c.quiz && !editable) startQuiz(); else { renderQuizBar(); goto(trees[ci], true); }
}

// ---------------- moving around ----------------
function goto(node, hard) {
  if (!node) return;
  const prev = cur; cur = node;
  const isChild = prev && prev.children && prev.children.includes(node) && board.game.fen() === prev.fen;
  if (!hard && isChild) board.play(node.uci); else board.load(node.fen);
  board.draw.show(node.shapes || []);
  renderTree(); renderNode(); analyse();
}
function parentOf(node) { const p = findPath(trees[ci], node.id); return p && p.length > 1 ? p[p.length - 2] : null; }
function nav(dir) {
  if (!cur || quiz) return;
  if (dir === "prev") { const p = parentOf(cur); if (p) goto(p, true); }
  if (dir === "next" && cur.children[0]) goto(cur.children[0]);
  if (dir === "first") goto(trees[ci], true);
  if (dir === "last") { let n = cur; while (n.children[0]) n = n.children[0]; goto(n, true); }
  if (dir === "flip") board.orient($("sd-board").orientation === "white" ? "b" : "w");
}
function onUserMove(mv) {
  if (quiz) return quizMove(mv);
  const child = addMove(cur, { from: mv.from, to: mv.to, promotion: mv.promotion });
  if (!child) return false;
  board.game.move({ from: mv.from, to: mv.to, promotion: mv.promotion });
  cur = child; board.draw.show(child.shapes || []);
  if (editable) touch();
  renderTree(); renderNode(); analyse();
  return true;
}

// ---------------- tree ----------------
function moveNo(n, p, force) {
  const [, turn, , , , num] = p.fen.split(" ");
  return turn === "w" ? `${num}.` : force ? `${num}...` : "";
}
function mvSpan(n, p, force) {
  const no = moveNo(n, p, force);
  return `<span class="sd-mv${n.id === cur.id ? " is-cur" : ""}" data-id="${n.id}" role="button" tabindex="0">${no ? `<i>${no}</i>` : ""}${esc(n.san)}${n.nags && n.nags[0] ? `<em>${NAG[n.nags[0]]}</em>` : ""}</span>`;
}
const cmt = (n) => (n.comment ? `<span class="sd-cm">${esc(n.comment)}</span>` : "");
function lineHtml(p, force) {
  let h = ""; let node = p;
  while (node.children.length) {
    const [m, ...alts] = node.children;
    h += mvSpan(m, node, force) + cmt(m);
    if (alts.length) h += `<div class="sd-vars">${alts.map((a) => `<div class="sd-var">${mvSpan(a, node, true)}${cmt(a)}${lineHtml(a, false)}</div>`).join("")}</div>`;
    force = alts.length > 0 || !!m.comment; node = m;
  }
  return h;
}
function renderTree() {
  const root = trees[ci], t = $("sd-tree");
  if (quiz) { t.innerHTML = quizTree(); return; }
  t.innerHTML = (root.comment ? `<p class="sd-cm sd-cm-root">${esc(root.comment)}</p>` : "") +
    (root.children.length ? `<div class="sd-line">${lineHtml(root, true)}</div>` : `<p class="sd-empty">${editable ? "Make moves on the board to start this chapter. Each different move creates a variation." : "This chapter has no moves yet."}</p>`);
  const c = t.querySelector(".is-cur"); if (c) c.scrollIntoView({ block: "nearest" });
}
function renderNode() {
  const isRoot = cur === trees[ci];
  $("sd-comment").value = cur.comment || "";
  $("sd-comment").placeholder = isRoot ? "Introduce this chapter for your students…" : "Explain this move…";
  document.querySelectorAll("[data-nag]").forEach((b) => { b.disabled = isRoot; b.classList.toggle("is-on", !!(cur.nags && cur.nags[0] === Number(b.dataset.nag))); });
  $("sd-promote").disabled = isRoot || (parentOf(cur) || {}).children?.[0] === cur;
  $("sd-cut").disabled = isRoot;
  const v = $("sd-comment-view");
  v.classList.toggle("hidden", editable || !cur.comment); v.textContent = cur.comment || "";
}

// ---------------- engine ----------------
async function analyse() {
  const box = $("sd-eval"); box.classList.toggle("hidden", !engineOn || !!quiz);
  if (!engineOn || quiz || !cur) return;
  const tok = ++engineTok, fen = cur.fen; $("sd-eval-n").textContent = "…"; $("sd-eval-line").textContent = "";
  const g0 = new Chess(fen);
  if (g0.isGameOver()) { $("sd-eval-n").textContent = g0.isCheckmate() ? "Mate" : "½"; return; }
  try {
    const [r] = await topLines(fen, 900, 1); if (tok !== engineTok || !r) return;
    const white = fen.split(" ")[1] === "w", s = r.score || { cp: 0 };
    let txt; if (s.mate != null) { const m = white ? s.mate : -s.mate; txt = (m > 0 ? "#" : "#-") + Math.abs(m); } else { const v = (white ? s.cp : -s.cp) / 100; txt = (v > 0 ? "+" : "") + v.toFixed(1); }
    const g = new Chess(fen), sans = [];
    for (const u of (r.pv || []).slice(0, 8)) { try { const m = g.move({ from: u.slice(0, 2), to: u.slice(2, 4), promotion: u[4] }); if (!m) break; sans.push(m.san); } catch (e) { break; } }
    $("sd-eval-n").textContent = txt; $("sd-eval-line").textContent = sans.join(" ");
  } catch (e) { if (tok === engineTok) { $("sd-eval-n").textContent = "–"; $("sd-eval-line").textContent = "Stockfish couldn't start in this browser."; } }
}

// ---------------- quiz ----------------
function renderQuizBar() {
  const c = S.chapters[ci], bar = $("sd-quizbar");
  if (!c.quiz) { bar.classList.add("hidden"); bar.innerHTML = ""; return; }
  bar.classList.remove("hidden");
  if (quiz) {
    bar.innerHTML = quiz.done ? `<p class="sd-q-ok"><i class="fas fa-check-circle"></i> Chapter complete!${quiz.mistakes ? ` ${quiz.mistakes} mistake${quiz.mistakes === 1 ? "" : "s"}.` : " No mistakes."}</p><button type="button" class="sd-small-btn" data-q="restart"><i class="fas fa-redo"></i> Try again</button>${editable ? "" : ` <button type="button" class="sd-small-btn" data-q="explore"><i class="fas fa-search"></i> Explore the chapter</button>`}`
      : `<p class="sd-q-msg">${quiz.msg || "Find the best move."}</p><button type="button" class="sd-small-btn" data-q="hint"><i class="fas fa-lightbulb"></i> Hint</button> <button type="button" class="sd-small-btn" data-q="show"><i class="fas fa-eye"></i> Show move</button>${editable ? ` <button type="button" class="sd-small-btn" data-q="stop"><i class="fas fa-times"></i> Stop preview</button>` : ""}`;
  } else bar.innerHTML = `<p class="sd-q-msg"><i class="fas fa-question-circle"></i> Interactive chapter.</p><button type="button" class="lab-btn" data-q="restart"><i class="fas fa-play"></i>${editable ? "Preview as a student" : "Start the quiz"}</button>`;
}
function quizTree() {
  const path = findPath(trees[ci], cur.id) || [cur];
  const shown = path.slice(1).map((n, i) => mvSpan(n, path[i], i === 0) + cmt(n)).join("");
  return (trees[ci].comment ? `<p class="sd-cm sd-cm-root">${esc(trees[ci].comment)}</p>` : "") + `<div class="sd-line">${shown || `<span class="sd-empty">Your move.</span>`}</div>`;
}
function startQuiz() {
  const c = S.chapters[ci];
  quiz = { side: c.orient === "b" ? "b" : "w", mistakes: 0, done: false, busy: false, msg: "" };
  goto(trees[ci], true); renderQuizBar(); autoReply();
}
function quizTurn() { return cur.fen.split(" ")[1]; }
function autoReply() {
  if (!quiz) return;
  if (!cur.children.length) { finishQuiz(); return; }
  if (quizTurn() === quiz.side) { quiz.msg = cur.comment ? "" : "Your move: find the best continuation."; renderQuizBar(); return; }
  quiz.busy = true;
  const q = quiz;   // the chapter may be changed or restarted while the reply is on its way
  setTimeout(() => { if (quiz !== q) return; quiz.busy = false; goto(cur.children[0]); quiz.msg = ""; autoReply(); }, 650);
}
function quizMove(mv) {
  const uci = mv.from + mv.to + (mv.promotion || ""), want = cur.children[0];
  if (!want) return false;
  if (want.uci === uci) {
    board.game.move({ from: mv.from, to: mv.to, promotion: mv.promotion });
    cur = want; board.draw.show(want.shapes || []); renderTree(); renderNode();
    quiz.msg = `<i class="fas fa-check"></i> Correct: ${esc(want.san)}.`; renderQuizBar(); autoReply(); return true;
  }
  quiz.mistakes++;
  const alt = cur.children.find((c) => c.uci === uci);
  quiz.msg = alt ? `${esc(alt.san)} is in the analysis, but it isn't the main move here. Try again.` : "Not this move. Try again.";
  renderQuizBar(); return false;
}
function finishQuiz() {
  quiz.done = true; quiz.busy = false; renderQuizBar(); chapterList();
  if (!editable) {
    const r = markStudyDone(S.id, S.chapters[ci].id);
    toast(r ? `<b><i class="fas fa-check-circle"></i> Chapter complete!</b> +${r.added} points.` : `<b><i class="fas fa-check-circle"></i> Chapter complete!</b>`);
    chapterList(); track("study_quiz_done", { mistakes: quiz.mistakes });
  }
}

// ---------------- dialogs ----------------
function dialog(title, body, okText, after) {
  const d = $("sd-dlg"); $("sd-dlg-h").textContent = title; $("sd-dlg-body").innerHTML = body; $("sd-dlg-ok").textContent = okText || "OK";
  $("sd-dlg-ok").disabled = false;
  if (after) setTimeout(() => after($("sd-dlg-body")), 0);
  return new Promise((res) => { d.onclose = () => res(d.returnValue === "ok" ? d : null); d.returnValue = ""; d.showModal(); const f = d.querySelector("input,textarea"); if (f) f.focus(); });
}
async function newStudy() {
  const d = await dialog("New study", `<label class="sd-lab" for="dl-title">Name</label><input id="dl-title" maxlength="80" placeholder="For example: My Italian Game">
    <label class="sd-lab" for="dl-pgn">Start from a PGN (optional): each game becomes a chapter</label><textarea id="dl-pgn" rows="5" placeholder="Paste PGN here, or leave empty to start with an empty board"></textarea>`, "Create");
  if (!d) return;
  const title = (d.querySelector("#dl-title").value || "Untitled study").trim().slice(0, 80);
  const chs = chaptersFromPgn(d.querySelector("#dl-pgn").value);
  const chapters = chs.length ? chs : [{ id: nid(), title: "Chapter 1", orient: "w", quiz: false, data: JSON.stringify(strip(newRoot())) }];
  const id = newStudyId();
  try { await saveStudy(id, { title, chapters }, true); track("study_create", {}); location.hash = id; }
  catch (e) { console.error(e); toast("Couldn't create the study. Please try again."); }
}
function chaptersFromPgn(text) {
  if (!String(text || "").trim()) return [];
  return parsePgn(text).filter((g) => g.root.children.length || g.root.fen !== START).slice(0, 64).map((g, i) => {
    const h = g.headers, name = h.White && h.Black && h.White !== "?" ? `${h.White} – ${h.Black}` : h.Event && h.Event !== "?" ? h.Event : `Chapter ${i + 1}`;
    return { id: nid(), title: (h.ChapterName || name).slice(0, 80), orient: (h.Orientation || "").toLowerCase() === "black" ? "b" : "w", quiz: false, data: JSON.stringify(strip(g.root)) };
  });
}
async function addChapter() {
  const d = await dialog("Add a chapter", `<label class="sd-lab" for="dl-ch">Name</label><input id="dl-ch" maxlength="80" value="Chapter ${S.chapters.length + 1}">
    <details class="sd-setup" id="dl-setup"><summary><i class="fas fa-chess-board"></i> Set up the start position on a board</summary><div id="dl-editor"></div></details>
    <label class="sd-lab" for="dl-fen">Start position (FEN, optional)</label><input id="dl-fen" placeholder="Leave empty for the normal starting position">
    <label class="sd-lab" for="dl-pgn2">Or paste a PGN (optional): several games add several chapters</label><textarea id="dl-pgn2" rows="4"></textarea>
    <label class="sd-check"><input type="checkbox" id="dl-black"> Show from Black's side</label>
    <label class="sd-check"><input type="checkbox" id="dl-quiz"> Interactive quiz</label>`, "Add", wireSetup);
  if (!d) return;
  const black = d.querySelector("#dl-black").checked, q = d.querySelector("#dl-quiz").checked;
  let add = chaptersFromPgn(d.querySelector("#dl-pgn2").value);
  if (!add.length) {
    let fen = d.querySelector("#dl-fen").value.trim() || START;
    try { new Chess(fen); } catch (e) { toast("That FEN isn't a legal position. Please check it."); return; }
    add = [{ id: nid(), title: (d.querySelector("#dl-ch").value || `Chapter ${S.chapters.length + 1}`).slice(0, 80), data: JSON.stringify(strip(newRoot(fen))) }];
  }
  add.forEach((c) => { c.orient = black ? "b" : (c.orient || "w"); c.quiz = q; });
  if (S.chapters.length + add.length > 64) { toast("A study can have up to 64 chapters."); add = add.slice(0, 64 - S.chapters.length); }
  add.forEach((c) => { S.chapters.push(c); trees.push(revive(JSON.parse(c.data))); });
  touch(); selectChapter(S.chapters.length - add.length);
}
// "Set up the start position on a board" in the Add chapter dialog: the board and the FEN box stay in step.
function wireSetup(body) {
  const det = body.querySelector("#dl-setup"), fenIn = body.querySelector("#dl-fen"); let ed = null;
  det.addEventListener("toggle", async () => {
    if (!det.open || ed) return;
    let f = fenIn.value.trim(); try { new Chess(f); } catch (e) { f = START; }
    ed = await mountEditor(body.querySelector("#dl-editor"), f, (fen, prob) => { if (!prob) fenIn.value = fen === START ? "" : fen; });
    if (body.querySelector("#dl-black").checked) ed.setOrientation("b");
  });
  fenIn.addEventListener("change", () => { if (!ed) return; try { new Chess(fenIn.value.trim()); ed.load(fenIn.value.trim()); } catch (e) { /* typed FEN not legal yet */ } });
  body.querySelector("#dl-black").addEventListener("change", (e) => { if (ed) ed.setOrientation(e.target.checked ? "b" : "w"); });
}
// Chapter settings: change the chapter's start position on an editable board.
async function editStart() {
  const root = trees[ci]; let ed = null, bad = "";
  const warn = root.children.length ? `<p class="sd-small sd-warn"><i class="fas fa-exclamation-triangle"></i> This chapter already has moves. Changing the start position deletes them.</p>` : "";
  const d = await dialog("Edit the start position", `${warn}<div id="dl-editor"></div>`, "Use this position", async (body) => {
    ed = await mountEditor(body.querySelector("#dl-editor"), root.fen, (fen, prob) => { bad = prob; $("sd-dlg-ok").disabled = !!prob; });
    ed.setOrientation(S.chapters[ci].orient);
  });
  if (!d || !ed || bad) return;
  const fen = ed.fen(); if (fen === root.fen && !root.children.length) return;
  const keep = root.comment;
  trees[ci] = newRoot(fen); if (keep) trees[ci].comment = keep;
  touch(); selectChapter(ci); toast("Start position updated.");
}
async function share() {
  let rows = [];
  try { rows = await adminListEnrollments(); } catch (e) { toast("Couldn't load enrollment numbers."); return; }
  rows = rows.filter((r) => r.active !== false).sort((a, b) => a.no.localeCompare(b.no));
  const batches = {}; rows.forEach((r) => { const b = r.no.replace(/-\d+$/, ""); (batches[b] = batches[b] || []).push(r); });
  const on = new Set(S.sharedWith || []);
  const body = `<p class="sd-small">Choose students or whole batches. Students see the study once they've linked their enrollment number in the Chess Lab.</p><div class="sd-share-list">` +
    Object.entries(batches).map(([b, list]) => `<fieldset><legend><label><input type="checkbox" data-batch="${esc(b)}"${list.every((r) => on.has(r.no)) ? " checked" : ""}> <b>${esc(b)}</b></label></legend>` +
      list.map((r) => `<label class="sd-check"><input type="checkbox" data-no="${esc(r.no)}" data-of="${esc(b)}"${on.has(r.no) ? " checked" : ""}> ${esc(r.name || "")} <small>${esc(r.no)}</small></label>`).join("") + `</fieldset>`).join("") + `</div>`;
  const dP = dialog("Share with students", body, "Save sharing");
  $("sd-dlg-body").onchange = ((e) => { const b = e.target.dataset.batch; if (b) $("sd-dlg-body").querySelectorAll(`[data-of="${CSS.escape(b)}"]`).forEach((x) => { x.checked = e.target.checked; }); });
  const d = await dP; if (!d) return;
  const list = [...d.querySelectorAll("[data-no]:checked")].map((x) => x.dataset.no);
  try { S.sharedWith = await shareStudy(S.id, list); $("sd-owner").textContent = S.sharedWith.length ? `Shared with ${S.sharedWith.length} student${S.sharedWith.length === 1 ? "" : "s"}` : "Only you can see this study"; toast(`Shared with ${S.sharedWith.length} student${S.sharedWith.length === 1 ? "" : "s"}.`); track("study_share", { n: S.sharedWith.length }); }
  catch (e) { console.error(e); toast("Couldn't save sharing. Have the latest Firestore rules been published?"); }
}
function download(name, text) {
  const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([text], { type: "application/x-chess-pgn" }));
  a.download = name.replace(/[^\w\- ]+/g, "").trim().replace(/\s+/g, "-").toLowerCase() + ".pgn"; document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 2000);
}
const chPgn = (i) => toPgn(trees[i], { Event: S.title || "ChessDepth Study", ChapterName: S.chapters[i].title || "", Orientation: S.chapters[i].orient === "b" ? "black" : "white" });

// ---------------- wiring ----------------
function wire() {
  $("sd-new").onclick = newStudy;
  $("sd-back").onclick = (e) => { e.preventDefault(); location.hash = ""; };
  $("sd-chlist").onclick = (e) => { const b = e.target.closest("[data-ch]"); if (b) selectChapter(Number(b.dataset.ch)); };
  $("sd-tree").onclick = (e) => { const m = e.target.closest("[data-id]"); if (!m || quiz) return; const p = findPath(trees[ci], m.dataset.id); if (p) goto(p[p.length - 1], true); };
  $("sd-tree").onkeydown = (e) => { if (e.key === "Enter") e.target.click(); };
  document.querySelectorAll("[data-nav]").forEach((b) => { b.onclick = () => nav(b.dataset.nav); });
  document.addEventListener("keydown", (e) => {
    if (!S || $("sd-view").classList.contains("hidden") || /INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName) || $("sd-dlg").open) return;
    const k = { ArrowLeft: "prev", ArrowRight: "next", Home: "first", End: "last", f: "flip" }[e.key]; if (k) { e.preventDefault(); nav(k); }
  });
  $("sd-engine").onclick = () => { engineOn = !engineOn; $("sd-engine").setAttribute("aria-pressed", String(engineOn)); $("sd-engine").classList.toggle("is-on", engineOn); analyse(); };
  $("sd-title").oninput = () => touch();
  $("sd-comment").oninput = () => { if (!editable || !cur) return; cur.comment = $("sd-comment").value; touch(); clearTimeout($("sd-comment")._t); $("sd-comment")._t = setTimeout(renderTree, 500); };
  document.querySelectorAll("[data-nag]").forEach((b) => { b.onclick = () => { if (!editable || cur === trees[ci]) return; const n = Number(b.dataset.nag); cur.nags = cur.nags && cur.nags[0] === n ? [] : [n]; touch(); renderTree(); renderNode(); }; });
  $("sd-promote").onclick = () => { const p = parentOf(cur); if (!p) return; p.children = [cur, ...p.children.filter((c) => c !== cur)]; touch(); renderTree(); renderNode(); };
  $("sd-cut").onclick = () => { const p = parentOf(cur); if (!p) return; if (!confirm(`Delete ${cur.san} and every move after it?`)) return; p.children = p.children.filter((c) => c !== cur); touch(); goto(p, true); };
  $("sd-chname").oninput = () => { S.chapters[ci].title = $("sd-chname").value.slice(0, 80); $("sd-chtitle").textContent = S.chapters[ci].title; chapterList(); touch(); };
  $("sd-chblack").onchange = () => { S.chapters[ci].orient = $("sd-chblack").checked ? "b" : "w"; board.orient(S.chapters[ci].orient); touch(); };
  $("sd-chquiz").onchange = () => { S.chapters[ci].quiz = $("sd-chquiz").checked; quiz = null; renderQuizBar(); chapterList(); touch(); };
  $("sd-delch").onclick = () => {
    if (S.chapters.length < 2) { toast("A study needs at least one chapter."); return; }
    if (!confirm(`Delete the chapter "${S.chapters[ci].title}"? This can't be undone.`)) return;
    S.chapters.splice(ci, 1); trees.splice(ci, 1); touch(); selectChapter(Math.max(0, ci - 1));
  };
  $("sd-addch").onclick = addChapter;
  $("sd-editstart").onclick = editStart;
  $("sd-analyse").onclick = () => { const f = cur ? cur.fen : board.game.fen(); window.open("/lab/board/?fen=" + encodeURIComponent(f), "_blank", "noopener"); };
  $("sd-share").onclick = share;
  $("sd-del").onclick = async () => {
    if (!confirm(`Delete the study "${S.title}" and all its chapters? This can't be undone.`)) return;
    try { dirty = false; await deleteStudy(S.id); toast("Study deleted."); location.hash = ""; } catch (e) { toast("Couldn't delete the study."); }
  };
  $("sd-copy").onclick = async () => {
    const id = newStudyId();
    const chapters = S.chapters.map((c, i) => ({ id: c.id, title: c.title, orient: c.orient, quiz: c.quiz, data: JSON.stringify(strip(trees[i])) }));
    try { await saveStudy(id, { title: ((S.title || "Study") + " (my copy)").slice(0, 80), chapters }, true); toast("Copied to your studies."); location.hash = id; }
    catch (e) { console.error(e); toast("Couldn't copy the study."); }
  };
  $("sd-pgn-one").onclick = () => download(S.chapters[ci].title || "chapter", chPgn(ci));
  $("sd-pgn-all").onclick = () => download(S.title || "study", S.chapters.map((c, i) => chPgn(i)).join("\n"));
  $("sd-copypgn").onclick = async () => { try { await navigator.clipboard.writeText(chPgn(ci)); toast("PGN copied."); } catch (e) { toast("Couldn't copy. Use Download PGN instead."); } };
  $("sd-quizbar").onclick = (e) => {
    const b = e.target.closest("[data-q]"); if (!b) return; const q = b.dataset.q;
    if (q === "restart") startQuiz();
    if (q === "stop" || q === "explore") { quiz = null; renderQuizBar(); goto(trees[ci], true); }
    if (q === "hint" && quiz && cur.children[0]) { const u = cur.children[0].uci; board.draw.show([{ from: u.slice(0, 2), to: u.slice(0, 2), c: "g" }]); quiz.msg = "Hint: move the piece on the circled square."; renderQuizBar(); }
    if (q === "show" && quiz && cur.children[0]) { const u = cur.children[0].uci; board.draw.show([{ from: u.slice(0, 2), to: u.slice(2, 4), c: "r" }]); quiz.mistakes++; quiz.msg = `The move is ${esc(cur.children[0].san)}. Play it on the board.`; renderQuizBar(); }
  };
}
