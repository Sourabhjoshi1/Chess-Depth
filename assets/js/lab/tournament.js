// ChessDepth Chess Lab - Tournament Prep: one private space for each tournament, with a repertoire for White and Black,
// the rounds, the games, a checklist and a report. Stored next to the Studies: studies/{id} with kind "tournament";
// chapters = the two repertoire trees and the games, info = everything else (as JSON text).
import { startLabPage, toast, esc } from "./shell.js";
import { listMyStudies, getStudy, saveStudy, deleteStudy, newStudyId, award, saveProgress, dayKey, firstName, track } from "./lab-core.js";
import { makeBoard, Chess } from "./board.js";
import { bestMove } from "./engine.js";
import { START, NAG, newRoot, addMove, parsePgn, toPgn, findPath, mainline, strip, revive, nid } from "./pgn.js";
import * as M from "./tournament-model.js";
import { RULES, RESET, parentCard } from "./tournament-help.js";

const $ = (id) => document.getElementById(id);
const MAX_BYTES = 900000, MAX_ROUNDS = 30;
const SIDE = { w: "White", b: "Black" };
let ST = null, PR = null, board = null;
let S = null, I = null, trees = {}, tab = "info", rid = "", side = "w";      // the open tournament, its info, its trees by chapter id
let ctx = null, cur = null, drill = null, checking = 0, fix = null, quiz = null, wanted = null;                      // ctx: { kind: "rep" | "game", id } = what is on the board
let dirty = false, saveTimer = null, COURSES = null, routeNo = 0;

startLabPage({ toolName: "Tournament prep", ready: async (st, prog) => { ST = st; PR = prog; await init(); } });

async function init() {
  board = await makeBoard($("tp-board"), { onUserMove, canDrag: () => !!ctx && !(drill && (drill.busy || drill.done)) && !(fix && (fix.busy || fix.ok)) });
  wire(); window.addEventListener("hashchange", route); await route();
}
const plural = (n, w) => `${n} ${w}${n === 1 ? "" : "s"}`;
const go = (t, r) => { const h = `#${S.id}/${t}${r ? "/" + r : ""}`; if (location.hash === h) route(); else location.hash = h; };
async function route() {
  const my = ++routeNo, [id, t, r] = location.hash.slice(1).split("/");
  checking++; drill = null; fix = null; quiz = null;
  if (dirty) await flush();
  if (my !== routeNo) return;
  if (!id) { S = null; ctx = null; $("tp-view").classList.add("hidden"); $("tp-home").classList.remove("hidden"); return renderHome(); }
  if (!S || S.id !== id) {
    let s = null; try { s = await getStudy(id); } catch (e) { console.error(e); }
    if (my !== routeNo) return;
    if (!s || s.kind !== "tournament") { toast("That tournament couldn't be opened."); location.hash = ""; return; }
    s.id = id; open(s);
  }
  tab = ["info", "openings", "rounds", "checklist", "report"].includes(t) ? t : "info"; rid = r || "";
  $("tp-home").classList.add("hidden"); $("tp-view").classList.remove("hidden"); render();
  scrollTo({ top: 0 });
}
function open(s) {
  S = s; const blank = M.newInfo(); let i = {}; try { i = JSON.parse(s.info || "{}"); } catch (e) { i = {}; }
  I = { ...blank, ...i, rounds: Array.isArray(i.rounds) ? i.rounds : blank.rounds, drill: i.drill || {} };
  trees = {}; (S.chapters || []).forEach((c) => { try { trees[c.id] = revive(JSON.parse(c.data)); } catch (e) { trees[c.id] = newRoot(); } });
  ["w", "b"].forEach((x) => { trees["rep-" + x] = trees["rep-" + x] || newRoot(); });
  $("tp-save").textContent = ""; track("tournament_open", {});
}

// ---------------- saving ----------------
const body = () => {
  const ch = (id, title, orient) => ({ id, title: title.slice(0, 80), orient, quiz: false, data: JSON.stringify(strip(trees[id])) });
  return { kind: "tournament", title: (S.title || "Tournament").slice(0, 80), info: JSON.stringify(I),
    chapters: [ch("rep-w", "Repertoire for White", "w"), ch("rep-b", "Repertoire for Black", "b"),
      ...I.rounds.filter((r) => r.game && trees[r.game]).map((r) => ch(r.game, `Round ${r.no}: ${r.opp || "Opponent"}`, r.color === "b" ? "b" : "w"))] };
};
function touch() { dirty = true; $("tp-save").textContent = "Saving…"; clearTimeout(saveTimer); saveTimer = setTimeout(flush, 1200); }
async function flush() {
  if (!S || !dirty) return true; clearTimeout(saveTimer); dirty = false; const b = body(), id = S.id;
  if (new Blob([JSON.stringify(b)]).size > MAX_BYTES) { dirty = true; $("tp-save").textContent = "This tournament is too big to save. Delete some opening lines or long notes."; return false; }
  try { await saveStudy(id, b, false); if (!dirty) $("tp-save").textContent = "All changes saved"; return true; }
  catch (e) { console.error(e); if (S && S.id === id) { dirty = true; $("tp-save").textContent = "Not saved yet. Check your connection; we'll keep trying."; saveTimer = setTimeout(flush, 5000); } return false; }
}
window.addEventListener("beforeunload", (e) => { if (dirty) { flush(); e.preventDefault(); e.returnValue = ""; } });
document.addEventListener("visibilitychange", () => { if (document.visibilityState === "hidden") flush(); });

// ---------------- dialogs ----------------
function dialog(title, html, ok = "OK", after) {
  const d = $("tp-dlg"); $("tp-dlg-h").textContent = title; $("tp-dlg-body").innerHTML = html; $("tp-dlg-ok").innerHTML = ok; if (after) after($("tp-dlg-body"));
  return new Promise((res) => { d.onclose = () => res(d.returnValue === "ok" ? d : null); d.returnValue = ""; d.showModal(); const f = d.querySelector("input,textarea,select"); if (f) f.focus(); });
}
const val = (d, s) => (d.querySelector(s) ? d.querySelector(s).value.trim() : "");
const field = (id, label, v, attrs = "") => `<div><label class="sd-lab" for="${id}">${label}</label><input id="${id}" value="${esc(v || "")}" ${attrs}></div>`;

// ---------------- all tournaments ----------------
async function allMine() { return (await listMyStudies()).filter((s) => s.kind === "tournament").map((s) => { let i = {}; try { i = JSON.parse(s.info || "{}"); } catch (e) { /* unreadable */ } return { ...s, i }; }); }
function countdown(i) {
  const a = M.daysTo(i.start), z = M.daysTo(i.end || i.start); if (a == null) return "";
  return a > 1 ? `In ${a} days` : a === 1 ? "Tomorrow" : z >= 0 ? (a === 0 && z === 0 ? "Today" : "On now") : "Finished";
}
function card(s) {
  const i = s.i, sc = M.score(i.rounds || []), when = M.fmtDates(i.start, i.end), c = countdown(i);
  return `<a class="sd-card" href="#${esc(s.id)}/info"><span class="sd-card-ic"><i class="fas fa-trophy"></i></span><b>${esc(s.title || "Tournament")}</b>
    <small>${[when, i.place].filter(Boolean).map(esc).join(" · ") || "No date yet"}</small>
    <span class="tp-card-row">${c ? `<span class="tp-chip${c === "Finished" ? "" : " is-on"}">${c}</span>` : ""}${sc.done ? `<span class="tp-chip">${M.fmtPts(sc.pts)} from ${sc.done}</span>` : ""}</span></a>`;
}
async function renderHome() {
  const L = $("tp-list"); L.innerHTML = `<p class="lab-loading"><i class="fas fa-circle-notch fa-spin"></i> Loading…</p>`;
  let all; try { all = await allMine(); } catch (e) { console.error(e); L.innerHTML = `<p class="sd-empty">Couldn't load your tournaments. Please refresh the page.</p>`; return; }
  if (!all.length) {
    L.innerHTML = `<div class="tp-empty"><h2>Plan your next tournament</h2><ol class="tp-steps">
      <li><b>Before</b><span>Build your openings for White and Black, then practise them until you make no mistakes.</span></li>
      <li><b>During</b><span>Write down who you play and save each game after the round.</span></li>
      <li><b>After</b><span>See where you left your openings, find your mistakes and get a report for your coach.</span></li></ol>
      <button type="button" class="lab-btn" data-do="new"><i class="fas fa-plus"></i>Add my first tournament</button></div>`; return;
  }
  const past = all.filter((s) => countdown(s.i) === "Finished").sort((a, b) => (a.i.start < b.i.start ? 1 : -1)), next = all.filter((s) => !past.includes(s)).sort((a, b) => ((a.i.start || "9") > (b.i.start || "9") ? 1 : -1));
  const sec = (h, list) => (list.length ? `<h2 class="sd-h2">${h}</h2><div class="sd-grid">${list.map(card).join("")}</div>` : "");
  const P = M.patterns(all.map((s) => s.i));
  L.innerHTML = sec("Coming up", next) + sec("Finished", past) + (P.out.length ? `<h2 class="sd-h2">What your tournaments show</h2><p class="sd-small">From ${plural(P.games, "game")}. ${P.games < 20 ? "That is still a small number, so see it as a hint." : ""}</p><ul class="tp-patterns">${P.out.slice(0, 4).map(([h, t]) => `<li><b>${esc(h)}</b><span>${esc(t)}</span></li>`).join("")}</ul>` : P.games ? `<p class="sd-small tp-link">After five games you also see your patterns here, for example how you play after a loss.</p>` : "");
}
async function newTournament() {
  let old = []; try { old = await allMine(); } catch (e) { /* the list is only needed for copying openings */ }
  old = old.filter((s) => (s.chapters || []).some((c) => /^rep-/.test(c.id) && (c.data || "").includes('"san"')));
  const d = await dialog("New tournament", `${field("n-title", "Name", "", 'maxlength="80" required placeholder="For example: City Under-12 Open"')}
    <div class="tp-form2">${field("n-start", "First day", "", 'type="date"')}${field("n-end", "Last day", "", 'type="date"')}
    ${field("n-rounds", "Number of rounds", "5", 'type="number" min="1" max="20" inputmode="numeric"')}${field("n-tc", "Time control", "", 'maxlength="60" placeholder="60 min + 30 sec"')}</div>
    ${field("n-place", "Place", "", 'maxlength="120" placeholder="City or online"')}
    ${old.length ? `<label class="sd-lab" for="n-copy">Openings</label><select id="n-copy"><option value="">Start with an empty repertoire</option>${old.map((s, k) => `<option value="${k}"${k === 0 ? " selected" : ""}>Copy from ${esc(s.title)}</option>`).join("")}</select>` : ""}`, "Create");
  if (!d) return;
  const start = val(d, "#n-start"), end = val(d, "#n-end"), from = old[val(d, "#n-copy") === "" ? -1 : Number(val(d, "#n-copy"))];
  S = { id: newStudyId(), title: val(d, "#n-title").slice(0, 80) || "My tournament" };
  I = M.newInfo({ start, end: end && end >= start ? end : "", rounds: val(d, "#n-rounds"), tc: val(d, "#n-tc"), place: val(d, "#n-place") });
  trees = { "rep-w": newRoot(), "rep-b": newRoot() };
  if (from) { from.chapters.filter((c) => c.id in trees).forEach((c) => { try { trees[c.id] = revive(JSON.parse(c.data)); } catch (e) { /* keep empty */ } }); I.drill = from.i.drill || {}; }
  const id = S.id;
  try { await saveStudy(id, body(), true); track("tournament_create", { copied: !!from }); S = null; location.hash = `${id}/info`; }
  catch (e) { console.error(e); S = null; toast("Couldn't create the tournament. Please check your connection and try again."); }
}

// ---------------- one tournament ----------------
function header() {
  const sc = M.score(I.rounds), c = countdown(I);
  $("tp-title").textContent = S.title; document.title = `${S.title} | Tournament Prep`;
  $("tp-sub").textContent = [M.fmtDates(I.start, I.end), I.place, I.tc].filter(Boolean).join(" · ");
  $("tp-chips").innerHTML = (c ? `<span class="tp-chip${c === "Finished" ? "" : " is-on"}">${c}</span>` : "") + (sc.done ? `<span class="tp-chip"><b>${M.fmtPts(sc.pts)}</b> from ${sc.done}</span>` : "");
}
function render() {
  header();
  $("tp-tabs").querySelectorAll("[data-tab]").forEach((a) => { a.href = `#${S.id}/${a.dataset.tab}`; if (a.dataset.tab === tab) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current"); });
  const R = tab === "rounds" && rid ? I.rounds.find((r) => r.id === rid) : null;
  const F = tab === "report" && rid === "mistakes", onBoard = tab === "openings" || !!R || F;
  $("tp-work").classList.toggle("hidden", !onBoard); $("tp-panel").classList.toggle("hidden", onBoard);
  ctx = null; cur = null; showWork();
  if (tab === "openings") { if (rid === "w" || rid === "b") side = rid; showOpenings(); const w = wanted; wanted = null; if (w && w.side === side) startDrill(w.ids, w.back); return; }
  if (R) return showRound(R);
  if (F) return startFix();
  if (tab === "checklist" && rid === "rules") return startQuiz();
  ({ info: showInfo, rounds: showRounds, checklist: showChecklist, report: showReport })[tab]();
}

// ---------------- overview ----------------
const ready = (x) => { const L = M.lines(trees["rep-" + x]); return { all: L.length, ok: L.filter((p) => (I.drill[p[p.length - 1].id] || {}).ok).length }; };
const hasMoves = (r) => !!(r.game && trees[r.game] && trees[r.game].children.length);
const lines2 = (x) => (x ? [x] : ["w", "b"]).flatMap((s) => M.lines(trees["rep-" + s]).map((p) => I.drill[p[p.length - 1].id] || {}));
const lastPlayed = () => [...I.rounds].reverse().find((r) => r.result);
const live = () => { const a = M.daysTo(I.start); return a != null && a <= 0 && countdown(I) !== "Finished" && I.rounds.some((r) => !r.result); };
function nextStep() {
  const w = ready("w"), b = ready("b"), days = M.daysTo(I.start), over = countdown(I) === "Finished";
  const noGame = I.rounds.find((r) => ["1", "=", "0"].includes(r.result) && !hasMoves(r)), open = I.rounds.find((r) => !r.result);
  const noLesson = I.rounds.find((r) => r.game && r.result && !r.lesson);
  const started = days != null && days <= 0, last = lastPlayed(), old = lines2().filter((x) => x.ok && Date.now() - x.t > 3 * 864e5).length;
  if (!over && open && last && last.result === "0" && (last.reset || []).length < RESET.length && Date.now() - (last.at || 0) < 4 * 36e5) return [`Take a break before round ${open.no}`, "That game is finished. A short break now helps you more than looking at your mistakes.", `rounds/${last.id}`, "Start the break"];
  if (!started && !w.all) return ["Choose your openings for White", "Add a ready-made opening or play your own moves on the board.", "openings/w", "Build my White openings"];
  if (!started && !b.all) return ["Choose your openings for Black", "You need an answer to 1.e4 and to 1.d4.", "openings/b", "Build my Black openings"];
  if (!started && (w.ok < w.all || b.ok < b.all)) return ["Practise your openings", `You know ${w.ok + b.ok} of ${plural(w.all + b.all, "line")} by heart.`, `openings/${w.ok < w.all ? "w" : "b"}`, "Practise now"];
  if (!started && days != null && days <= 3 && old) return ["Refresh your openings", `You last practised ${plural(old, "line")} more than three days ago.`, `openings/${lines2("w").some((x) => x.ok && Date.now() - x.t > 3 * 864e5) ? "w" : "b"}`, "Practise now"];
  if (over && open) return [`Add your result for round ${open.no}`, "Your report is complete when every round has a result. Delete rounds that were not played.", `rounds/${open.id}`, `Open round ${open.no}`];
  if (noGame) return [`Save your round ${noGame.no} game`, "Enter the moves from your score sheet while you still remember the game.", `rounds/${noGame.id}`, "Add the game"];
  if (started && open) return [`Get ready for round ${open.no}`, open.opp ? `You play ${open.opp}.` : "Add your opponent and colour when the pairings are out.", `rounds/${open.id}`, `Open round ${open.no}`];
  if (noLesson) return [`What did you learn in round ${noLesson.no}?`, "One sentence is enough. Your report uses it.", `rounds/${noLesson.id}`, "Write it down"];
  if (over && !open) return ["See your report", "Your score, your openings and what to work on next.", "report", "Open the report"];
  if (I.prep.some((x) => !x.d)) return ["Work through your checklist", `${I.prep.filter((x) => !x.d).length} things left to do before the tournament.`, "checklist", "Open the checklist"];
  return ["You are ready", "Your openings are practised and your checklist is done. Play some practice games and rest well.", "checklist", "Look at the checklist"];
}
function showInfo() {
  const [h, t, to, btn] = nextStep(), w = ready("w"), b = ready("b"), sc = M.score(I.rounds);
  const bar = (x, r) => `<a class="tp-ready" href="#${S.id}/openings/${x}"><span class="pl-dot pl-dot-${x}"></span><b>${SIDE[x]}</b><span>${r.all ? `${r.ok} of ${plural(r.all, "line")} known` : "No openings yet"}</span><span class="tp-bar"><span style="width:${r.all ? Math.round((r.ok / r.all) * 100) : 0}%"></span></span></a>`;
  const F = [["title", "Name", 'maxlength="80"', S.title], ["start", "First day", 'type="date"'], ["end", "Last day", 'type="date"'], ["place", "Place", 'maxlength="120" placeholder="City, hall and address"'], ["tc", "Time control", 'maxlength="60" placeholder="60 min + 30 sec"'],
    ["section", "Section", 'maxlength="60" placeholder="Under 12, or below 1600"'], ["rating", "My rating", 'inputmode="numeric" maxlength="4"'], ["link", "Tournament link", 'type="url" maxlength="300" placeholder="Pairings or website"'], ["goal", "My goal", 'maxlength="140" placeholder="For example: write down every move"']];
  $("tp-panel").innerHTML = `<section class="tp-next"><div><h2>${esc(h)}</h2><p>${esc(t)}</p></div><a class="lab-btn" href="#${S.id}/${to}">${esc(btn)}<i class="fas fa-arrow-right"></i></a></section>
    <div class="tp-cols"><section><h2 class="sd-h2">Tournament details</h2><div class="tp-form2" id="tp-details">${F.map(([k, l, a, v]) => field("i-" + k, l, v === undefined ? I[k] : v, a)).join("")}</div>
      <p class="tp-link${safeUrl(I.link) ? "" : " hidden"}" id="i-openlink"><a href="${esc(safeUrl(I.link) || "#")}" target="_blank" rel="noopener noreferrer"><i class="fas fa-external-link-alt"></i> Open the tournament link</a></p>
      <label class="sd-lab" for="i-notes">Notes</label><textarea id="i-notes" class="tp-ta" rows="6" maxlength="8000" placeholder="Travel, hotel, entry fee, phone numbers, prizes, anything you want to keep">${esc(I.notes)}</textarea></section>
    <section><h2 class="sd-h2">My openings</h2>${bar("w", w)}${bar("b", b)}
      <h2 class="sd-h2">My clock plan</h2><div id="tp-clock">${clockHtml()}</div>
      <h2 class="sd-h2">My score</h2>${sc.done ? `<p class="tp-score"><b>${M.fmtPts(sc.pts)}</b> from ${plural(sc.done, "round")}</p><p class="sd-small">${sc.w} won, ${sc.d} drawn, ${sc.l} lost</p>` : `<p class="sd-empty">Your score appears here after round 1.</p>`}
      <button type="button" class="sd-small-btn sd-danger tp-del" data-do="delete"><i class="fas fa-trash"></i> Delete this tournament</button></section></div>`;
}
function clockHtml() {
  const c = M.clockPlan(I.tc);
  if (!c) return `<p class="sd-empty">${I.tc ? "Write the time control like this: 60 min + 30 sec." : "Add the time control and you will see how much time to have left at each stage of the game."}</p>`;
  if (c.fast) return `<p class="sd-small">In very fast games, play your openings from memory and keep a few seconds for the end.</p>`;
  return `<table class="tp-clock"><tr><th scope="row">After move</th>${c.at.map((x) => `<td>${x.m}</td>`).join("")}</tr><tr><th scope="row">Minutes left</th>${c.at.map((x) => `<td><b>${x.left}</b></td>`).join("")}</tr></table><p class="sd-small">Learn the four numbers by heart, because you can't use notes during a game. It is a guide, so spend more time when the position is difficult.</p>`;
}
const safeUrl = (u) => { const s = String(u || "").trim(); if (!s) return ""; try { const x = new URL(/^https?:\/\//i.test(s) ? s : "https://" + s); return /^https?:$/.test(x.protocol) && x.hostname.includes(".") ? x.href : ""; } catch (e) { return ""; } };

// ---------------- rounds ----------------
const resOpts = (v) => `<option value="">Not played yet</option>` + Object.entries(M.RESULT).map(([k, l]) => `<option value="${k}"${v === k ? " selected" : ""}>${l}</option>`).join("");
function showRounds() {
  const sc = M.score(I.rounds);
  $("tp-panel").innerHTML = `<div class="tp-rounds-head"><p class="tp-score"><b>${M.fmtPts(sc.pts)}</b> from ${plural(sc.done, "round")}</p><button type="button" class="sd-small-btn" data-do="add-round"><i class="fas fa-plus"></i> Add a round</button></div>
    <ol class="tp-rounds">${I.rounds.map((r) => {
    const res = r.result ? (r.result in M.PTS ? M.fmtPts(M.PTS[r.result]) : "") : "", cls = r.result ? (M.PTS[r.result] === 1 ? "w" : M.PTS[r.result] === .5 ? "d" : "l") : "";
    const need = ["1", "=", "0"].includes(r.result) && !hasMoves(r);
    return `<li><a href="#${S.id}/rounds/${r.id}"><span class="tp-rno">${r.no}</span>${r.color ? `<span class="pl-dot pl-dot-${r.color}" title="${SIDE[r.color]}"></span>` : `<span class="tp-nodot"></span>`}
      <span class="tp-ropp"><b>${esc(r.opp || (/^bye/.test(r.result) ? "Bye" : "Opponent not known yet"))}</b><small>${[r.oppRating && `Rated ${esc(r.oppRating)}`, r.color && `I play ${SIDE[r.color]}`, r.date && M.fmtDates(r.date), r.time && esc(r.time)].filter(Boolean).join(" · ")}</small></span>
      ${hasMoves(r) ? `<span class="tp-chip"><i class="fas fa-check"></i> Game saved</span>` : need ? `<span class="tp-chip is-warn">Add the game</span>` : ""}
      ${res ? `<span class="tp-res tp-res-${cls}" aria-label="${esc(M.RESULT[r.result])}">${res}</span>` : ""}<i class="fas fa-chevron-right" aria-hidden="true"></i></a></li>`;
  }).join("")}</ol>`;
}
function addRound() { if (I.rounds.length >= MAX_ROUNDS) { toast(`A tournament can have up to ${MAX_ROUNDS} rounds.`); return; } I.rounds.push(M.newInfo({ rounds: 1 }).rounds[0]); renumber(); touch(); showRounds(); }
const renumber = () => I.rounds.forEach((r, i) => { r.no = i + 1; });

function showRound(r) {
  const seg = (v, l) => `<button type="button" data-color="${v}" aria-pressed="${r.color === v}"><span class="pl-dot pl-dot-${v}"></span> ${l}</button>`;
  $("tp-workhead").innerHTML = `<div class="tp-rounds-head"><p><a class="sd-back" href="#${S.id}/rounds"><i class="fas fa-arrow-left"></i> All rounds</a></p><button type="button" class="sd-small-btn sd-danger" data-do="del-round"><i class="fas fa-trash"></i> Delete round</button></div>
    <h2 class="tp-h2">Round ${r.no}</h2>
    <div class="tp-form4" id="tp-round">${field("r-opp", "Opponent", r.opp, 'maxlength="60" placeholder="Name"')}${field("r-oppRating", "Opponent's rating", r.oppRating, 'inputmode="numeric" maxlength="4" placeholder="If you know it"')}
      <div><span class="sd-lab" id="r-cl">I play</span><div class="tp-seg" role="group" aria-labelledby="r-cl">${seg("w", "White")}${seg("b", "Black")}</div></div>
      <div><label class="sd-lab" for="r-result">Result</label><select id="r-result">${resOpts(r.result)}</select></div>
      ${field("r-date", "Date", r.date, 'type="date"')}${field("r-time", "Start time", r.time, 'type="time"')}${field("r-board", "Board number", r.board, 'inputmode="numeric" maxlength="5"')}</div><div id="tp-reset"></div>`;
  if (r.game && !trees[r.game]) r.game = "";
  if (!r.game) { r.game = ""; trees["draft-" + r.id] = trees["draft-" + r.id] || newRoot(); }
  ctx = { kind: "game", id: r.game || "draft-" + r.id, r };
  $("tp-extra").innerHTML = `<div class="sd-node-tools"><button type="button" class="sd-small-btn" data-do="paste-game"><i class="fas fa-paste"></i> Paste the game (PGN)</button><button type="button" class="sd-small-btn" data-do="check-game"><i class="fas fa-search"></i> Find my mistakes</button><button type="button" class="sd-small-btn" data-do="dl-game"><i class="fas fa-download"></i> Download</button></div>`;
  $("tp-below").innerHTML = `<div class="tp-cols"><section><h3 class="sd-h2">Before the game</h3><div id="tp-likely"></div><label class="sd-lab" for="r-before">My plan for this opponent</label><textarea id="r-before" class="tp-ta" rows="3" maxlength="3000" placeholder="Which opening will I play? What does this opponent like?">${esc(r.before)}</textarea>
      <div id="tp-opp"></div><button type="button" class="sd-small-btn" data-do="paste-opp"><i class="fas fa-user-secret"></i> Look at this opponent's old games</button></section>
    <section><h3 class="sd-h2">After the game</h3><p class="sd-lab" id="r-cc">What decided the game?</p><div class="tp-causes" role="group" aria-labelledby="r-cc">${Object.entries(M.CAUSES).map(([k, l]) => `<button type="button" data-cause="${k}" aria-pressed="${(r.causes || []).includes(k)}">${l}</button>`).join("")}</div>
      <p class="sd-lab" id="r-kc">My clock at the end</p><div class="tp-causes" role="group" aria-labelledby="r-kc">${Object.entries(M.CLOCK).map(([k, l]) => `<button type="button" data-clock="${k}" aria-pressed="${r.clock === k}">${l}</button>`).join("")}</div>
      <label class="sd-lab" for="r-lesson">What did I learn?</label><textarea id="r-lesson" class="tp-ta" rows="3" maxlength="3000" placeholder="One sentence is enough">${esc(r.lesson)}</textarea></section></div>
    <p class="sd-small tp-fair"><i class="fas fa-info-circle"></i> Use this page before and after your games. Using a phone or computer for help during a game is against the rules of chess.</p>`;
  renderOpp(r); renderReset(r); board.orient(r.color === "b" ? "b" : "w"); goto(tree(), true); renderMsg();
}
const tree = () => trees[ctx.id];
// The first move turns the draft into a saved game.
function keepGame() {
  if (ctx.kind !== "game" || ctx.r.game) return; const id = "g" + nid(); trees[id] = trees[ctx.id]; delete trees[ctx.id]; ctx.id = id; ctx.r.game = id;
}
function renderOpp(r) {
  renderLikely(r); const o = r.stats, box = $("tp-opp"); if (!o) { box.innerHTML = ""; return; }
  const list = (h, L) => (L && L.length ? `<div><b>${h}</b><ul>${L.map((x) => `<li><span>${esc(x.m)}</span><small>${plural(x.n, "game")}${(x.s == null ? x.n : x.s) ? `, scored ${Math.round((x.p / (x.s == null ? x.n : x.s)) * 100)}%` : ""}</small></li>`).join("")}</ul></div>` : "");
  const asW = list("With White", o.white), asB = list("Against 1.e4", o.e4) + list("Against 1.d4", o.d4) + list("Against other first moves", o.other);
  box.innerHTML = `<div class="tp-oppbox"><p>${esc(o.name)}, from ${plural(o.n, "game")}</p>${r.color === "w" ? asB + asW : asW + asB}</div>`;
}

// Which of my lines will this opponent probably play? One tap practises only those.
function renderLikely(r) {
  const box = $("tp-likely"); if (r.result || !r.color) { box.innerHTML = r.result ? "" : `<p class="sd-small">Choose your colour above and you can practise the right openings for this round.</p>`; return; }
  const rep = trees["rep-" + r.color], L = M.likely(r.stats, rep, r.color), all = M.lines(rep).length;
  box.innerHTML = `<div class="tp-likely"><b>${L.length ? `${esc(r.opp || "This opponent")} will probably play` : "Ten minutes before the round"}</b>${L.length ? `<ul>${L.map((x, i) => `<li><span><b>${esc(x.name)}</b><small>${x.n} of ${plural(x.all, "game")}</small></span>${x.ids.length ? `<button type="button" class="sd-small-btn" data-do="drill-likely" data-i="${i}">Practise ${plural(x.ids.length, "line")}</button>` : `<a class="tp-warn" href="#${S.id}/openings/${r.color}">Not in your openings</a>`}</li>`).join("")}</ul>` : `<p>${all ? "Go through your openings once, then put the phone away. Don't learn anything new now." : `You have no openings for ${SIDE[r.color]} yet.`}</p>${all ? `<button type="button" class="sd-small-btn" data-do="drill-likely"><i class="fas fa-dumbbell"></i> Practise my ${SIDE[r.color]} openings</button>` : ""}`}</div>`;
  likelyNow = L;
}
let likelyNow = [];
// The break after a loss, while there are rounds left to play.
function renderReset(r) {
  const box = $("tp-reset"), next = I.rounds.find((x) => !x.result), done = r.reset || [];
  if (r.result !== "0" || !next || countdown(I) === "Finished") { box.innerHTML = ""; return; }
  box.innerHTML = `<section class="tp-reset"><h3>Your break before round ${next.no}</h3><p>${done.length === RESET.length ? `Well done. Round ${next.no} starts from zero for both players.` : "Losing hurts, and every player knows the feeling. Do these four things before the next game."}</p>
    <ul class="tp-checks">${RESET.map((t, i) => `<li><label><input type="checkbox" data-reset="${i}"${done.includes(i) ? " checked" : ""}><span>${t}</span></label></li>`).join("")}</ul>${done.length === RESET.length ? `<a class="lab-btn" href="#${S.id}/rounds/${next.id}">Go to round ${next.no}<i class="fas fa-arrow-right"></i></a>` : ""}</section>`;
}

// ---------------- the opening check on a round page, and mistakes ----------------
function renderMsg() {
  const box = $("tp-msg"); if (!ctx) { box.innerHTML = ""; return; }
  if (ctx.kind === "rep") return renderRepMsg();
  const r = ctx.r, t = tree();
  if (!t.children.length) { box.innerHTML = `<div class="op-status">Play the moves from your score sheet on the board, or paste the game as PGN.</div>`; return; }
  if (!r.color) { box.innerHTML = `<div class="op-status">Choose your colour above to compare this game with your openings.</div>`; return; }
  const c = M.compareGame(t, trees["rep-" + r.color], r.color), at = c.at && M.moveText(c.at, "").replace(/\.+$/, "");
  const jump = (n) => `<button type="button" class="sd-small-btn" data-goto="${n.id}">Show me</button>`;
  const msg = {
    none: ["", "This game starts from a different position, so it can't be compared with your openings."],
    norep: ["", `You have no openings for ${SIDE[r.color]} yet. <a href="#${S.id}/openings/${r.color}">Add some</a> and this page will compare them with your game.`],
    me: ["bad", () => `<b>You left your openings on move ${at}.</b> You played ${esc(c.played.san)}. Your prepared move was ${esc(c.want.san)}. ${jump(c.played)}`],
    opp: ["bad", () => `<b>Your opponent surprised you on move ${at}.</b> ${esc(M.moveText(c.at, c.played.san))} isn't in your openings yet. ${jump(c.played)} <button type="button" class="sd-small-btn" data-do="add-novelty"><i class="fas fa-plus"></i> Add it to my openings</button>`],
    end: ["ok", () => `<b>You followed your openings until move ${at}.</b> That is where your prepared line ends.`],
    all: ["ok", "<b>You followed your openings all the way.</b>"], off: ["", "This opening isn't in your repertoire."],
  }[c.kind];
  box.innerHTML = `<div class="op-status ${msg[0]}">${typeof msg[1] === "function" ? msg[1]() : msg[1]}</div>`; ctx.cmp = c;
}
async function addNovelty() {
  const c = ctx.cmp, x = ctx.r.color; if (!c || c.kind !== "opp") return;
  const n = addMove(c.node, { from: c.played.uci.slice(0, 2), to: c.played.uci.slice(2, 4), promotion: c.played.uci[4] }); if (!n) return;
  touch(); jumpTo = n.id; go("openings", x); toast(`<b>Added.</b> Now choose your answer to ${esc(c.played.san)}.`);
}
let jumpTo = null;
async function checkGame(btn) {
  const r = ctx.r, t = tree(), ml = mainline(t); if (ml.length < 2) { toast("Add the moves of the game first."); return; }
  const ok = await dialog("Find my mistakes", `${live() ? `<p class="sd-small sd-warn"><i class="fas fa-moon"></i> You still have rounds to play. It is better to save this for the evening.</p>` : ""}<p>Look at the game yourself first and mark the moves you are not sure about. You learn more that way.</p><p>Then let the computer check it. This takes about ${Math.max(10, Math.round(ml.length * .35 / 5) * 5)} seconds.</p>`, "Check the game"); if (!ok) return;
  const my = ++checking, old = btn.innerHTML; btn.disabled = true; let before = null, bestU = "", n = 0;
  const white = (fen, s) => { const k = fen.split(" ")[1] === "w" ? 1 : -1; return k * (s.mate != null ? (s.mate > 0 ? 1000 : -1000) : s.cp); };
  try {
    for (const node of [t, ...ml]) {
      btn.textContent = `Checking move ${Math.max(1, Math.ceil(n / 2))} of ${Math.ceil(ml.length / 2)}`;
      const g = new Chess(node.fen); let v, mv = "";
      if (g.isCheckmate()) v = g.turn() === "w" ? -1000 : 1000; else if (g.isGameOver()) v = 0;
      else { const b = await bestMove(node.fen, 300); if (my !== checking) return; v = white(node.fen, b.score || { cp: 0 }); mv = b.move; }
      if (before != null) {
        const mover = M.turnOf(node) === "w" ? "b" : "w", j = M.judge(before, v, mover);
        node.nags = j && bestU !== node.uci ? [j] : (node.nags || []).filter((x) => ![2, 4, 6].includes(x)); node.best = ""; node.comment = (node.comment || "").replace(/ ?Better was \S+\.$/, "");
        if (node.nags[0] === j && j) { const p = findPath(t, node.id), par = p[p.length - 2]; try { const m = new Chess(par.fen).move({ from: bestU.slice(0, 2), to: bestU.slice(2, 4), promotion: bestU[4] }); node.best = m ? m.san : ""; } catch (e) { node.best = ""; }
          if (node.best && !/Better was/.test(node.comment || "")) node.comment = `${node.comment ? node.comment + " " : ""}Better was ${node.best}.`; }
      }
      before = v; bestU = mv; n++;
    }
    const bad = ml.filter((x) => (x.nags || []).some((k) => [2, 4].includes(k))), mine = r.color ? bad.filter((x) => M.turnOf(x) !== r.color) : bad;
    r.checked = { n: mine.length }; touch(); if (my !== checking) return;
    renderTree(); renderNode(); track("tournament_check", { n: mine.length });
    if (mine[0]) { goto(mine[0], true); toast(`<b>${r.color ? `You made ${plural(mine.length, "big mistake")}.` : `${plural(mine.length, "big mistake")} in this game.`}</b> They are marked with ? and ??. Here is the first one.`); if (r.color) renderMsg(); }
    else toast("<b>No big mistakes found.</b> Well played!");
  } catch (e) { console.error(e); toast("The computer check couldn't finish in this browser."); }
  finally { btn.disabled = false; btn.innerHTML = old; }
}

// ---------------- openings ----------------
function showOpenings() {
  const seg = (x) => `<button type="button" data-side="${x}" aria-pressed="${side === x}"><span class="pl-dot pl-dot-${x}"></span> I play ${SIDE[x]}</button>`;
  $("tp-workhead").innerHTML = `<div class="tp-ophead"><div class="tp-seg" role="group" aria-label="Colour">${seg("w")}${seg("b")}</div>
    <div class="sd-node-tools"><button type="button" class="lab-btn" data-do="drill"><i class="fas fa-dumbbell"></i>Practise</button><button type="button" class="sd-small-btn" data-do="courses"><i class="fas fa-book"></i> Add a ready-made opening</button><button type="button" class="sd-small-btn" data-do="paste-rep"><i class="fas fa-paste"></i> Paste PGN</button><button type="button" class="sd-small-btn" data-do="dl-rep"><i class="fas fa-download"></i> Download</button></div></div>`;
  $("tp-extra").innerHTML = ""; ctx = { kind: "rep", id: "rep-" + side }; board.orient(side);
  const p = jumpTo && findPath(tree(), jumpTo); jumpTo = null; goto(p ? p[p.length - 1] : tree(), true); renderMsg(); renderBelow();
}
function renderRepMsg() {
  const t = tree(), c = $("tp-msg");
  if (!t.children.length) { c.innerHTML = `<div class="op-status"><b>Start your ${SIDE[side]} repertoire.</b> Add a ready-made opening above, or play the moves you want on the board. Play ${side === "w" ? "your own move, then every reply Black might choose" : "White's move first, then your answer"}.</div>`; return; }
  const n = cur || t, mine = M.turnOf(n) === side;
  c.innerHTML = `<div class="op-status">${n.children.length ? (mine ? `Your move here: <b>${esc(n.children[0].san)}</b>${n.children.length > 1 ? `, or ${n.children.slice(1).map((x) => esc(x.san)).join(", ")}` : ""}` : `You are ready for ${n.children.map((x) => `<b>${esc(x.san)}</b>`).join(", ")}`) : mine ? "<b>What do you play here?</b> Make your move on the board." : "This line ends here. Play the next move to make it longer."}</div>`;
}
function renderBelow() {
  if (!ctx || ctx.kind !== "rep") return; const t = tree(), g = M.gaps(t, side), L = M.lines(t);
  if (g.empty) { $("tp-below").innerHTML = ""; return; }
  const known = (p) => (I.drill[p[p.length - 1].id] || {}).ok, end = (p) => p[p.length - 1];
  const gap = [...g.missing.map((x) => `<li><button type="button" data-gap="${x.node.id}" data-san="${x.san}">No answer to <b>${esc(x.name)}</b></button></li>`),
    ...g.open.map((x) => `<li><button type="button" data-goto="${x.node.id}">You have no move after <b>${esc(M.moveText(x.path[x.path.length - 2], x.node.san))}</b><small>${esc(M.lineName(x.path, 8))}</small></button></li>`),
    ...g.double.map((x) => `<li><button type="button" data-goto="${x.node.id}">You have two moves here: <b>${x.node.children.map((c) => esc(c.san)).join(" or ")}</b>. Choose one.<small>${esc(M.lineName(x.path, 8))}</small></button></li>`)];
  $("tp-below").innerHTML = `<div class="tp-cols"><section><h2 class="sd-h2">Holes in your openings</h2>${gap.length ? `<ul class="tp-gaps">${gap.slice(0, 12).join("")}</ul>${gap.length > 12 ? `<p class="sd-small">And ${gap.length - 12} more.</p>` : ""}` : `<p class="tp-ok"><i class="fas fa-check-circle"></i> No holes. You have an answer to every common move.</p>`}</section>
    <section><h2 class="sd-h2">Your lines <small>${L.filter(known).length} of ${L.length} known</small></h2><ul class="tp-lines">${L.slice(0, 60).map((p) => `<li><button type="button" data-goto="${end(p).id}">${known(p) ? '<i class="fas fa-check-circle" title="Practised without a mistake"></i>' : '<i class="far fa-circle" title="Not practised yet"></i>'}<span>${esc(M.lineName(p, 14))}</span></button></li>`).join("")}</ul>${L.length > 60 ? `<p class="sd-small">Showing 60 of ${L.length} lines. All of them are in the practice.</p>` : ""}</section></div>`;
}
async function addCourse() {
  if (!COURSES) { try { COURSES = (await fetch("/assets/lab/openings.json").then((r) => r.json())).courses; } catch (e) { toast("Couldn't load the opening courses. Check your connection."); return; } }
  const L = COURSES.filter((c) => c.side === side), G = side === "w" ? [["white", ""]] : [["black_e4", "Against 1.e4"], ["black_d4", "Against 1.d4"]], my = side;
  const d = await dialog(`Add an opening for ${SIDE[side]}`, `<p class="sd-small">Choose one or more. You can change every move later.</p><div class="tp-courses">${G.map(([g, h]) => (h ? `<p class="op-group">${h}</p>` : "") + L.filter((c) => c.group === g).map((c) => `<label class="tp-course"><input type="checkbox" value="${esc(c.id)}"><span><b>${esc(c.name)}</b><small>${esc(c.level)}, ${plural((c.variations || [1]).length, "line")}</small></span></label>`).join("")).join("")}</div>`, "Add to my openings");
  if (!d || !S) return; let n = 0; d.querySelectorAll(".tp-courses input:checked").forEach((x) => { n += M.mergeTree(trees["rep-" + my], M.courseTree(COURSES.find((c) => c.id === x.value))); });
  if (!n) { toast("Nothing new was added."); return; }
  touch(); showOpenings(); toast(`<b>Added.</b> ${plural(n, "new move")} in your ${SIDE[my]} openings.`); track("tournament_course", { side: my });
}
async function pasteRep() {
  const d = await dialog(`Paste openings for ${SIDE[side]}`, `<p class="sd-small">Copy a PGN from your study or from your coach. Variations and comments are kept, and several games are joined into one set of openings.</p><label class="sd-lab" for="p-pgn">PGN</label><textarea id="p-pgn" rows="8"></textarea>`, "Add"); if (!d) return;
  let n = 0; parsePgn(d.querySelector("#p-pgn").value).filter((g) => g.root.fen === START).forEach((g) => { n += M.mergeTree(tree(), g.root); });
  if (!n) { toast("No new moves were found in that text."); return; } touch(); showOpenings(); toast(`<b>Added.</b> ${plural(n, "new move")}.`);
}

// ---------------- practice ----------------
function startDrill(ids, back) {
  const t = tree(), L = M.lines(t).filter((p) => !ids || ids.includes(p[p.length - 1].id)).filter((p) => p.some((n, i) => i > 0 && M.turnOf(p[i - 1]) === side)); if (!L.length) { toast("Add some opening moves first."); return; }
  const ok = (p) => ((I.drill[p[p.length - 1].id] || {}).ok ? 1 : 0), last = (p) => (I.drill[p[p.length - 1].id] || {}).t || 0;
  const q = L.map((p) => [ok(p), last(p) + Math.random(), p]).sort((a, b) => a[0] - b[0] || a[1] - b[1]).map((x) => x[2]).slice(0, 10);   // new lines first, then the ones practised longest ago
  drill = { q, i: 0, clean: 0, wrong: 0, tries: 0, busy: false, done: false, ids, back }; $("tp-moves").classList.add("hidden"); $("tp-below").classList.add("hidden"); $("tp-nav").classList.add("hidden"); track("tournament_drill", { n: q.length });
  startLine(); board.reveal();
}
function drillMsg(html, kind = "") {
  const d = drill; $("tp-msg").innerHTML = `<div class="op-status ${kind}">${html}</div><p class="sd-small">Line ${Math.min(d.i + 1, d.q.length)} of ${d.q.length}</p><div class="sd-node-tools">${d.done ? `<button type="button" class="lab-btn" data-do="drill">Practise again</button>` : `<button type="button" class="sd-small-btn" data-do="drill-show"><i class="fas fa-eye"></i> Show the move</button>`}<button type="button" class="sd-small-btn" data-do="drill-stop">${d.back ? "Back to the round" : "Back to my openings"}</button></div>`;
}
function startLine() { const d = drill; d.path = d.q[d.i]; d.at = 0; d.wrong = 0; d.tries = 0; d.busy = false; board.orient(side); board.load(START); step("Play your opening from memory."); }
function step(msg, kind) {
  const d = drill, n = d.path[d.at]; if (d.at === d.path.length - 1) return lineDone();
  if (M.turnOf(n) === side) { d.busy = false; drillMsg(`${msg ? msg + " " : ""}<b>Your move.</b>`, kind); return; }
  d.busy = true; if (msg) drillMsg(msg, kind);
  setTimeout(() => { if (drill !== d || d.path[d.at] !== n) return; d.at++; board.play(d.path[d.at].uci); d.busy = false; step(d.at === 1 && side === "b" ? `White starts with ${esc(d.path[1].san)}.` : `Your opponent played ${esc(d.path[d.at].san)}.`); }, msg && msg.length > 40 ? 1700 : 550);
}
function drillMove(mv) {
  const d = drill, n = d.path[d.at]; if (d.busy || d.done || M.turnOf(n) !== side) return false;
  const uci = mv.from + mv.to + (mv.promotion || ""), want = d.path[d.at + 1];
  if (uci !== want.uci) {
    const alt = n.children.find((c) => c.uci === uci);
    if (!alt) { d.tries++; d.wrong++; if (d.tries > 1) board.draw.show([{ from: want.uci.slice(0, 2), to: want.uci.slice(2, 4), c: "g" }]); drillMsg(d.tries > 1 ? `Your move here is <b>${esc(want.san)}</b>. Play it now.` : `${esc(mv.san)} isn't your prepared move. Try again.`, "bad"); return false; }
    let p = d.path.slice(0, d.at + 1), k = alt; p.push(k); while (k.children.length) { k = k.children[0]; p.push(k); } d.path = p;      // another move from the same repertoire is fine
  }
  board.game.move({ from: mv.from, to: mv.to, promotion: mv.promotion }); d.at++; d.tries = 0; const c = d.path[d.at];
  setTimeout(() => { if (drill === d) step(`Correct: ${esc(c.san)}.${c.comment ? " " + esc(c.comment) : ""}`, "ok"); }, 0); return true;
}
function lineDone() {
  const d = drill, id = d.path[d.path.length - 1].id, clean = !d.wrong, r = I.drill[id] || {}; d.busy = true;
  I.drill[id] = { ok: clean ? (r.ok || 0) + 1 : 0, t: Date.now() }; if (clean) d.clean++; touch();
  if (d.i === d.q.length - 1) return drillDone();
  drillMsg(clean ? "<b>Perfect line!</b> Here comes the next one." : `Line finished with ${plural(d.wrong, "mistake")}. Here comes the next one.`, clean ? "ok" : "");
  setTimeout(() => { if (drill !== d) return; d.i++; startLine(); }, 1600);
}
function drillDone() {
  const d = drill; d.done = true; const day = dayKey(), T = (PR.tourn = PR.tourn || {}); if (T.day !== day) { T.day = day; T.pts = 0; }
  const pts = Math.min(5 * d.clean, Math.max(0, 30 - (T.pts || 0))); T.pts = (T.pts || 0) + pts;          // at most 30 points a day
  if (pts) award(pts, "Tournament opening practice"); else saveProgress();
  const L = M.lines(tree()).filter((p) => !d.ids || d.ids.includes(p[p.length - 1].id)), left = L.filter((p) => !(I.drill[p[p.length - 1].id] || {}).ok).length;
  drillMsg(`<b>${d.clean} of ${d.q.length} lines without a mistake.</b>${pts ? ` +${pts} points.` : ""} ${left ? `${plural(left, "line")} still to learn.` : d.ids ? "You know these lines!" : "You know all your lines!"}`, d.clean === d.q.length ? "ok" : "");
}
function stopDrill() { const b = drill && drill.back; drill = null; showWork(); if (b) go("rounds", b); else showOpenings(); }
const showWork = () => ["tp-moves", "tp-below", "tp-nav"].forEach((x) => $(x).classList.remove("hidden"));

// ---------------- my own mistakes as puzzles ----------------
async function allMistakes() {
  let out = M.mistakes(I.rounds, trees, S.title);
  try { (await allMine()).filter((s) => s.id !== S.id).forEach((s) => { const t = {}; (s.chapters || []).forEach((c) => { if (/^rep-/.test(c.id)) return; try { t[c.id] = revive(JSON.parse(c.data)); } catch (e) { /* skip a broken game */ } }); out = out.concat(M.mistakes(s.i.rounds || [], t, s.title)); }); } catch (e) { /* offline: this tournament only */ }
  return out;
}
async function startFix() {
  const my = routeNo; $("tp-workhead").innerHTML = `<p><a class="sd-back" href="#${S.id}/report"><i class="fas fa-arrow-left"></i> Back to the report</a></p><h2 class="tp-h2">My mistakes</h2>`;
  ["tp-moves", "tp-below", "tp-nav"].forEach((x) => $(x).classList.add("hidden")); $("tp-extra").innerHTML = ""; $("tp-msg").innerHTML = `<p class="lab-loading"><i class="fas fa-circle-notch fa-spin"></i> Loading…</p>`; board.load(START);
  const L = await allMistakes(); if (my !== routeNo || !S) return; const F = (I.fixed = I.fixed || {});
  if (!L.length) { $("tp-msg").innerHTML = `<div class="op-status"><b>No mistakes to practise yet.</b> Open a round, save the game, choose your colour and press Find my mistakes. Your mistakes then become puzzles here.</div><div class="sd-node-tools"><a class="sd-small-btn" href="#${S.id}/rounds">Go to my rounds</a></div>`; return; }
  const q = L.map((x) => [F[x.id] || 0, x.bad ? 0 : 1, Math.random(), x]).sort((a, b) => a[0] - b[0] || a[1] - b[1] || a[2] - b[2]).map((x) => x[3]).slice(0, 10);
  fix = { q, i: 0, right: 0, all: L.length }; ctx = { kind: "fix" }; fixShow(); track("tournament_mistakes", { n: q.length });
}
function fixMsg(html, kind = "") {
  const f = fix, last = f.i === f.q.length - 1;
  $("tp-msg").innerHTML = `<div class="op-status ${kind}">${html}</div><p class="sd-small">Position ${f.i + 1} of ${f.q.length}</p><div class="sd-node-tools">${f.ok ? (last ? `<a class="lab-btn" href="#${S.id}/report">Finish</a>` : `<button type="button" class="lab-btn" data-do="fix-next">Next position</button>`) : `<button type="button" class="sd-small-btn" data-do="fix-show"><i class="fas fa-eye"></i> Show the best move</button>`}</div>`;
}
function fixShow() {
  const f = fix, x = f.q[f.i]; f.tries = 0; f.ok = false; f.busy = false; board.orient(x.side); board.load(x.fen); board.draw.show([]); board.reveal();
  fixMsg(`<b>${SIDE[x.side]} to move. Find a better move than ${esc(x.played)}.</b><br>${esc([`Round ${x.no}`, x.opp && `against ${x.opp}`, `move ${x.move}`].filter(Boolean).join(", "))}${x.title && x.title !== S.title ? `<br>${esc(x.title)}` : ""}`);
}
function fixMove(mv) {
  const f = fix, x = f.q[f.i]; if (f.busy || f.ok) return false; let m; const g = new Chess(x.fen); try { m = g.move({ from: mv.from, to: mv.to, promotion: mv.promotion }); } catch (e) { return false; } if (!m) return false;
  if (m.san === x.played) { f.tries++; fixMsg(`That is the move you played in the game. Look for something better.`, "bad"); return false; }
  board.game.move({ from: mv.from, to: mv.to, promotion: mv.promotion });
  if (m.san === x.best || g.isCheckmate()) { setTimeout(() => { if (fix === f) fixRight(`<b>Correct! ${esc(m.san)} is the move.</b>`); }, 0); return true; }
  f.busy = true; fixMsg("Checking your move…");
  (async () => {
    const side = x.side, k = side === "w" ? 1 : -1, v = (s, sign) => sign * (s.mate != null ? (s.mate > 0 ? 1000 : -1000) : s.cp); let good = false, failed = false;
    try { const a = await bestMove(x.fen, 400), z = g.isGameOver() ? { score: { cp: 0 } } : await bestMove(g.fen(), 400); good = a.score && z.score && !M.judge(v(a.score, k), v(z.score, -k), side); } catch (e) { console.error(e); failed = true; }
    if (fix !== f || f.q[f.i] !== x) return; f.busy = false;
    if (good) return fixRight(`<b>${esc(m.san)} is a good move too.</b> The computer's first choice was ${esc(x.best)}.`);
    f.tries++; board.load(x.fen); fixMsg(failed ? `This browser couldn't check ${esc(m.san)}. The best move is a different one.` : `${esc(m.san)} isn't good enough. ${f.tries > 1 ? "Look at checks, captures and threats, for both players." : "Try again."}`, "bad");
  })();
  return true;
}
function fixRight(html) { const f = fix; f.busy = false; f.ok = true; const x = f.q[f.i]; if (!f.shown) { f.right++; I.fixed[x.id] = (I.fixed[x.id] || 0) + 1; touch(); } f.shown = false; const end = f.i === f.q.length - 1; fixMsg(`${html}${end ? `<br>You solved ${f.right} of ${f.q.length} by yourself.` : ""}`, "ok"); }

// ---------------- what to do at the board: a short quiz ----------------
function startQuiz() { const mix = (a) => a.map((x) => [Math.random(), x]).sort((x, y) => x[0] - y[0]).map((x) => x[1]); quiz = { q: mix(RULES).slice(0, 6).map((r) => ({ ...r, o: mix(r.a) })), i: 0, right: 0, pick: null }; showQuiz(); }
function showQuiz() {
  const z = quiz, x = z.q[z.i], end = z.i === z.q.length - 1, ok = z.pick === x.a[0];
  $("tp-panel").innerHTML = `<section class="tp-quiz"><p><a class="sd-back" href="#${S.id}/checklist"><i class="fas fa-arrow-left"></i> Back to the checklist</a></p><p class="sd-small">Question ${z.i + 1} of ${z.q.length}</p><h2 class="tp-h2" tabindex="-1">${esc(x.q)}</h2>
    <div class="tp-opts">${x.o.map((o, k) => `<button type="button" data-pick="${k}"${z.pick ? " disabled" : ""} class="${z.pick ? (o === x.a[0] ? "is-right" : o === z.pick ? "is-wrong" : "") : ""}">${esc(o)}</button>`).join("")}</div>
    ${z.pick ? `<div class="op-status ${ok ? "ok" : "bad"}" role="status"><b>${ok ? "Correct." : "Not quite."}</b> ${esc(x.why)}</div>${end ? `<p class="tp-score"><b>${z.right}</b> of ${z.q.length} correct</p><button type="button" class="lab-btn" data-do="quiz-again">Try six more</button>` : `<button type="button" class="lab-btn" data-do="quiz-next">Next question</button>`}` : ""}</section>`;
}

// ---------------- moves on the board ----------------
function goto(node, hard) {
  if (!node) return; const prev = cur; cur = node;
  if (!drill) showWork();
  if (!hard && prev && prev.children.includes(node) && board.game.fen() === prev.fen) board.play(node.uci); else board.load(node.fen);
  board.draw.show(node.shapes || []); renderTree(); renderNode(); if (ctx.kind === "rep") renderRepMsg();
}
const parentOf = (n) => { const p = findPath(tree(), n.id); return p && p.length > 1 ? p[p.length - 2] : null; };
function nav(d) {
  if (!cur || !ctx || drill || fix) return; let n = cur;
  if (d === "prev") { n = parentOf(cur); if (n) goto(n, true); } if (d === "next" && cur.children[0]) goto(cur.children[0]); if (d === "first") goto(tree(), true);
  if (d === "last") { while (n.children[0]) n = n.children[0]; goto(n, true); } if (d === "flip") board.orient($("tp-board").orientation === "white" ? "b" : "w");
  if (d === "analyse") window.open("/lab/board/?fen=" + encodeURIComponent(cur.fen), "_blank", "noopener");
}
function onUserMove(mv) {
  if (fix) return fixMove(mv); if (!ctx || !cur) return false; if (drill) return drillMove(mv);
  const had = cur.children.length, n = addMove(cur, { from: mv.from, to: mv.to, promotion: mv.promotion }); if (!n) return false;
  const fresh = cur.children.length > had; board.game.move({ from: mv.from, to: mv.to, promotion: mv.promotion }); cur = n; board.draw.show(n.shapes || []);
  if (fresh) { keepGame(); touch(); }
  renderTree(); renderNode(); renderMsg(); if (fresh) renderBelow(); return true;
}
function mv(n, p, force) {
  const no = p.fen.split(" ")[1] === "w" || force ? M.plyNo(p.fen) : "";
  return `<span class="sd-mv${n.id === cur.id ? " is-cur" : ""}" data-goto="${n.id}" role="button" tabindex="0">${no ? `<i>${no}</i>` : ""}${esc(n.san)}${n.nags && n.nags[0] ? `<em>${NAG[n.nags[0]]}</em>` : ""}</span>`;
}
const cm = (n) => (n.comment ? `<span class="sd-cm">${esc(n.comment)}</span>` : "");
function lineHtml(p, force) {
  let h = "", node = p;
  while (node.children.length) {
    const [m, ...alts] = node.children; h += mv(m, node, force) + cm(m);
    if (alts.length) h += `<div class="sd-vars">${alts.map((a) => `<div class="sd-var">${mv(a, node, true)}${cm(a)}${lineHtml(a, false)}</div>`).join("")}</div>`;
    force = alts.length > 0 || !!m.comment; node = m;
  }
  return h;
}
function renderTree() {
  const t = tree(), box = $("tp-tree"); box.classList.toggle("hidden", !t.children.length); document.querySelector(".tp-note").classList.toggle("hidden", !t.children.length);
  box.innerHTML = t.children.length ? `<div class="sd-line">${lineHtml(t, true)}</div>` : ""; const c = box.querySelector(".is-cur"); if (c) box.scrollTop = Math.max(0, c.offsetTop - box.offsetTop - box.clientHeight / 2);
}
function renderNode() {
  const root = cur === tree(), p = root ? null : parentOf(cur); $("tp-comment").value = cur.comment || ""; $("tp-comment").disabled = root;
  $("tp-comment").placeholder = root ? "Choose a move first" : ctx.kind === "rep" ? "Why do I play this?" : "What was I thinking here?";
  $("tp-main").classList.toggle("hidden", root || p.children[0] === cur); $("tp-cut").classList.toggle("hidden", root);
}
async function cut() {
  const p = parentOf(cur); if (!p) return; if (!(await dialog("Delete moves", `<p>Delete ${esc(cur.san)} and every move after it?</p>`, "Delete"))) return;
  p.children = p.children.filter((c) => c !== cur); touch(); goto(p, true); renderMsg(); renderBelow();
}

// ---------------- games: paste and download ----------------
async function pasteGame() {
  const has = tree().children.length;
  const d = await dialog("Paste your game", `${has ? '<p class="sd-small sd-warn"><i class="fas fa-exclamation-triangle"></i> This replaces the moves you have saved for this round.</p>' : ""}<label class="sd-lab" for="p-pgn">PGN</label><textarea id="p-pgn" rows="8" placeholder="1. e4 e5 2. Nf3 …"></textarea>`, "Save the game"); if (!d) return;
  const g = parsePgn(d.querySelector("#p-pgn").value)[0]; if (!g || !g.root.children.length) { toast("No moves were found in that text."); return; }
  const r = ctx.r, h = g.headers; trees[ctx.id] = g.root; keepGame();
  const me = [I.me, ST.user && ST.user.name].filter(Boolean).map((x) => x.toLowerCase().split(/\s+/)[0]), mine = (x) => x && me.some((m) => m.length > 2 && x.toLowerCase().includes(m));
  if (!r.color) r.color = mine(h.White) && !mine(h.Black) ? "w" : mine(h.Black) && !mine(h.White) ? "b" : "";
  if (r.color) { const o = r.color === "w" ? ["Black", "BlackElo"] : ["White", "WhiteElo"]; if (!r.opp && h[o[0]] && h[o[0]] !== "?") r.opp = h[o[0]].slice(0, 60); if (!r.oppRating && /^\d{3,4}$/.test(h[o[1]] || "")) r.oppRating = h[o[1]];
    if (!r.result && /^(1-0|0-1|1\/2-1\/2)$/.test(h.Result || "")) r.result = h.Result === "1/2-1/2" ? "=" : (h.Result === "1-0") === (r.color === "w") ? "1" : "0"; }
  touch(); render(); toast("<b>Game saved.</b>");
}
async function pasteOpp() {
  const r = ctx.r; if (!r.opp) { toast("Write your opponent's name first."); $("r-opp").focus(); return; }
  const d = await dialog(`Games of ${r.opp}`, `<p class="sd-small">Paste PGN games of this player from a tournament website or database. You will see what they usually play.</p><label class="sd-lab" for="p-pgn">PGN games</label><textarea id="p-pgn" rows="8"></textarea>`, "Show their openings"); if (!d) return;
  const s = M.opponentStats(parsePgn(d.querySelector("#p-pgn").value).slice(0, 300), r.opp); if (!s) { toast("No games of this player were found in that text."); return; }
  r.stats = s; touch(); renderOpp(r);
}
function gamePgn(r) {
  const me = I.me || (ST.user && ST.user.name) || firstName(ST.user), w = r.color === "b" ? r.opp || "?" : me, b = r.color === "b" ? me : r.opp || "?";
  const res = r.result === "=" ? "1/2-1/2" : r.result === "1" || r.result === "0" ? ((r.result === "1") === (r.color !== "b") ? "1-0" : "0-1") : "*";
  const h = { Event: S.title, Site: I.place || "?", Date: (r.date || I.start || "????-??-??").replace(/-/g, "."), Round: String(r.no), White: w, Black: b, Result: res };
  if (r.oppRating) h[r.color === "b" ? "WhiteElo" : "BlackElo"] = r.oppRating; if (I.rating) h[r.color === "b" ? "BlackElo" : "WhiteElo"] = I.rating;
  return toPgn(trees[r.game], h);
}
function download(name, text) {
  const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([text], { type: "application/x-chess-pgn" })); a.download = (name.replace(/[^\w\- ]+/g, "").trim().replace(/\s+/g, "-").toLowerCase() || "chess") + ".pgn";
  document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 2000);
}

// ---------------- checklist ----------------
function showChecklist() {
  const list = (k, h, sub) => `<section><h2 class="sd-h2">${h} <small>${I[k].filter((x) => x.d).length} of ${I[k].length} done</small></h2><p class="sd-small">${sub}</p><ul class="tp-checks">${I[k].map((x) => `<li><label><input type="checkbox" data-check="${k}" data-id="${esc(x.id)}"${x.d ? " checked" : ""}><span>${esc(x.t)}</span></label><button type="button" data-uncheck="${k}" data-id="${esc(x.id)}" aria-label="Remove: ${esc(x.t)}"><i class="fas fa-times"></i></button></li>`).join("")}</ul>
    <form class="tp-add" data-add="${k}"><label class="sr-only" for="a-${k}">Add something</label><input id="a-${k}" maxlength="140" placeholder="Add something"><button class="sd-small-btn">Add</button></form></section>`;
  $("tp-panel").innerHTML = `<div class="tp-cols">${list("prep", "Before the tournament", "Things to do in the days before round 1.")}${list("pack", "In my bag", "Check this the evening before.")}</div><p class="tp-link"><a href="/lab/resources/"><i class="fas fa-print"></i> Print a score sheet from our free guides</a></p>
    <div class="tp-cols"><section><h2 class="sd-h2">What do I do if…?</h2><p class="sd-small">Problems at the board, from the FIDE Laws of Chess. Some tournaments have their own rules, so when in doubt, raise your hand and ask the arbiter.</p><button type="button" class="lab-btn tp-quizbtn" data-do="quiz"><i class="fas fa-question-circle"></i>Test myself</button>
      <div class="tp-rules">${RULES.map((r) => `<details><summary>${esc(r.q)}</summary><p><b>${esc(r.a[0])}.</b> ${esc(r.why)}</p></details>`).join("")}</div></section>
    <section><h2 class="sd-h2">For my parents</h2><p class="sd-small">Send this to your parents before the tournament. It tells them what helps you.</p><div class="tp-parent">${esc(parentCard(S.title, I, M.fmtDates(I.start, I.end))).replace(/\n+/g, "<br>")}</div><div class="sd-node-tools"><button type="button" class="sd-small-btn" data-do="copy-parent"><i class="fas fa-copy"></i> Copy the message</button></div></section></div>`;
}

// ---------------- report ----------------
const FIX = { opening: ["Practise your openings again", (x) => `#${x}/openings`], tactics: ["Solve tactics puzzles every day", () => "/lab/tactics/"], endgame: ["Train the basic endgames", () => "/lab/endgames/"], time: ["Practise deciding faster with Depth Sprint", () => "/lab/rush/"], plan: ["Learn how to make a plan", () => "/lab/positional/"], fast: ["Use more of your time on difficult moves", () => "/lab/play/"], focus: ["Play longer practice games without a break", () => "/lab/play/"] };
const CNAME = (k) => (k === "fast" ? "Played too fast" : M.CAUSES[k]);
function reportData() {
  const s = M.score(I.rounds), n = {}; I.rounds.forEach((r) => (r.causes || []).forEach((c) => { n[c] = (n[c] || 0) + 1; }));
  I.rounds.forEach((r) => { if (r.clock === "low" && !(r.causes || []).includes("time")) n.time = (n.time || 0) + 1; if (r.clock === "high" && ["=", "0"].includes(r.result)) n.fast = (n.fast || 0) + 1; });
  const op = I.rounds.filter((r) => hasMoves(r) && r.color).map((r) => ({ r, c: M.compareGame(trees[r.game], trees["rep-" + r.color], r.color) }));
  op.filter((x) => x.c.kind === "me").forEach(() => { n.openingAuto = (n.openingAuto || 0) + 1; });
  const work = Object.keys(FIX).filter((k) => n[k] || (k === "opening" && n.openingAuto)).sort((a, b) => (n[b] || 0) - (n[a] || 0)).slice(0, 3);
  return { s, n, op, work, lessons: I.rounds.filter((r) => r.lesson) };
}
const OPTXT = { me: (c) => `Left my openings on move ${M.plyNo(c.at.fen).replace(/\.+$/, "")}: played ${c.played.san}, prepared ${c.want.san}`, opp: (c) => `Surprised by ${M.moveText(c.at, c.played.san)}`, end: (c) => `Followed my openings until move ${M.plyNo(c.at.fen).replace(/\.+$/, "")}`, all: () => "Followed my openings all the way", off: () => "Not in my openings", norep: () => "No openings prepared", none: () => "" };
function showReport() {
  const { s, n, op, work, lessons } = reportData(), mist = M.mistakes(I.rounds, trees).length;
  if (!s.done) { $("tp-panel").innerHTML = `<div class="tp-empty"><h2>Your report starts after round 1</h2><p>Add your results and games in Rounds. The report then shows your score, your openings and what to work on.</p><a class="lab-btn" href="#${S.id}/rounds">Go to my rounds</a></div>`; return; }
  const box = (v, l) => `<div><dt>${l}</dt><dd>${v}</dd></div>`, co = (c) => (c.n ? `${M.fmtPts(c.p)} from ${c.n}` : "–");
  $("tp-panel").innerHTML = `<div class="tp-report" id="tp-report"><p class="tp-print-h"><b>${esc(S.title)}</b> ${esc([M.fmtDates(I.start, I.end), I.place].filter(Boolean).join(", "))}</p>
    <dl class="tp-stats">${box(`${M.fmtPts(s.pts)} <small>from ${s.done}</small>`, "Score")}${box(`${s.w} / ${s.d} / ${s.l}`, "Won / drawn / lost")}${box(co(s.white), "With White")}${box(co(s.black), "With Black")}${s.avg ? box(s.avg, "Average opponent") : ""}${s.rated >= 3 ? box(`about ${s.perf}`, "Performance") : ""}</dl>
    <div class="tp-cols"><section><h2 class="sd-h2">What to work on next</h2>${work.length ? `<ol class="tp-work-list">${work.map((k) => `<li><a href="${esc(FIX[k][1](S.id))}">${FIX[k][0]}</a><small>${k === "opening" && !n.opening ? `You left your openings in ${plural(n.openingAuto, "game")}` : `${CNAME(k)} in ${plural(n[k], "game")}`}</small></li>`).join("")}</ol>` : `<p class="sd-empty">Open each round and choose what decided the game. Your next steps appear here.</p>`}
      <h2 class="sd-h2">My mistakes</h2>${mist ? `<p>${plural(mist, "position")} from your own games ${mist === 1 ? "is" : "are"} ready to practise.</p>` : `<p class="sd-empty">Press Find my mistakes in a round. Your mistakes then become puzzles.</p>`}<div class="sd-node-tools tp-noprint"><a class="sd-small-btn" href="#${S.id}/report/mistakes"><i class="fas fa-redo"></i> Practise my mistakes</a></div>
      <h2 class="sd-h2">What I learned</h2>${lessons.length ? `<ul class="tp-lessons">${lessons.map((r) => `<li><b>Round ${r.no}:</b> ${esc(r.lesson)}</li>`).join("")}</ul>` : `<p class="sd-empty">Nothing written yet.</p>`}</section>
    <section><h2 class="sd-h2">My openings in this tournament</h2>${op.length ? `<ul class="tp-lessons">${op.map(({ r, c }) => `<li><b>Round ${r.no}, ${SIDE[r.color]}:</b> ${esc(M.lineName([trees[r.game], ...mainline(trees[r.game])], 6))}<small>${esc(OPTXT[c.kind](c))}</small></li>`).join("")}</ul>` : `<p class="sd-empty">Save your games to see how your openings went.</p>`}</section></div></div>
    <div class="sd-node-tools tp-noprint"><button type="button" class="lab-btn" data-do="copy-report"><i class="fas fa-copy"></i>Copy for my coach</button><button type="button" class="sd-small-btn" data-do="dl-all"><i class="fas fa-download"></i> Download all games (PGN)</button><button type="button" class="sd-small-btn" data-do="print"><i class="fas fa-print"></i> Print</button></div>`;
}
function reportText() {
  const { s, op, work, lessons } = reportData();
  return [S.title, [M.fmtDates(I.start, I.end), I.place].filter(Boolean).join(", "), "", `Score: ${M.fmtPts(s.pts)} from ${s.done} (${s.w} won, ${s.d} drawn, ${s.l} lost)`, s.avg ? `Average opponent: ${s.avg}` : "", "", "Rounds:",
    ...I.rounds.filter((r) => r.result).map((r) => `${r.no}. ${r.color ? SIDE[r.color] + " against " : ""}${r.opp || "opponent"}${r.oppRating ? ` (${r.oppRating})` : ""}: ${M.RESULT[r.result]}`),
    ...(op.length ? ["", "Openings:", ...op.map(({ r, c }) => `Round ${r.no}: ${OPTXT[c.kind](c)}`)] : []), ...(lessons.length ? ["", "What I learned:", ...lessons.map((r) => `Round ${r.no}: ${r.lesson}`)] : []),
    ...(work.length ? ["", "To work on: " + work.map((k) => CNAME(k).toLowerCase()).join(", ")] : []), "", "Made with ChessDepth Tournament Prep: www.chessdepth.in/lab/tournament"].filter((x, i, a) => !(x === "" && a[i - 1] === "")).join("\n");
}

// ---------------- wiring ----------------
const DO = {
  new: newTournament, "add-round": addRound, drill: () => startDrill(drill && drill.ids, drill && drill.back), courses: addCourse, "paste-rep": pasteRep, "paste-game": pasteGame, "paste-opp": pasteOpp, "check-game": checkGame, "add-novelty": addNovelty, "drill-stop": stopDrill,
  "drill-show": () => { const d = drill; if (!d || d.busy) return; const w = d.path[d.at + 1]; if (!w) return; d.wrong++; d.tries = 2; board.draw.show([{ from: w.uci.slice(0, 2), to: w.uci.slice(2, 4), c: "g" }]); drillMsg(`Your move here is <b>${esc(w.san)}</b>.${w.comment ? " " + esc(w.comment) : ""} Play it now.`); },
  "drill-likely": (b) => { const x = likelyNow[b.dataset.i], r = ctx.r; wanted = { side: r.color, ids: x && x.ids, back: r.id }; go("openings", r.color); },
  "fix-next": () => { fix.i++; fixShow(); }, "fix-show": () => { const f = fix; if (!f || f.busy) return; const x = f.q[f.i]; f.shown = true; let m = null; try { m = new Chess(x.fen).move(x.best); } catch (e) { /* old note */ } if (m) board.play(m.from + m.to + (m.promotion || "")); fixRight(`The best move was <b>${esc(x.best)}</b>. This position comes back later.`); },
  quiz: () => go("checklist", "rules"), "quiz-again": startQuiz, "quiz-next": () => { quiz.i++; quiz.pick = null; showQuiz(); $("tp-panel").querySelector("h2").focus(); },
  "copy-parent": async () => { try { await navigator.clipboard.writeText(parentCard(S.title, I, M.fmtDates(I.start, I.end))); toast("<b>Copied.</b> Paste it into a message to your parents."); } catch (e) { toast("Couldn't copy. Select the text and copy it yourself."); } },
  "dl-rep": () => { if (!tree().children.length) return toast("There are no moves to download yet."); download(`${S.title} ${SIDE[side]} openings`, toPgn(tree(), { Event: `${S.title}: ${SIDE[side]} openings`, Orientation: side === "b" ? "black" : "white" })); },
  "dl-game": () => { if (!ctx.r.game) return toast("Add the moves of the game first."); download(`${S.title} round ${ctx.r.no}`, gamePgn(ctx.r)); },
  "dl-all": () => { const g = I.rounds.filter((r) => r.game); if (!g.length) return toast("There are no saved games yet."); download(S.title, g.map(gamePgn).join("\n")); },
  "copy-report": async () => { try { await navigator.clipboard.writeText(reportText()); toast("<b>Copied.</b> Paste it into a message to your coach."); } catch (e) { toast("Couldn't copy. Use Print instead."); } },
  print: () => window.print(),
  "del-round": async () => {
    const r = ctx.r; if (!(await dialog(`Delete round ${r.no}`, `<p>This deletes the round${r.game ? ", its game" : ""} and your notes. You can't undo it.</p>`, "Delete"))) return;
    I.rounds = I.rounds.filter((x) => x !== r); if (r.game) delete trees[r.game]; renumber(); touch(); go("rounds");
  },
  delete: async () => {
    if (!(await dialog("Delete this tournament", `<p>This deletes <b>${esc(S.title)}</b> with its openings, games and notes. You can't undo it.</p>`, "Delete"))) return;
    clearTimeout(saveTimer); dirty = false; try { await deleteStudy(S.id); toast("Tournament deleted."); location.hash = ""; } catch (e) { console.error(e); toast("Couldn't delete the tournament."); }
  },
};
function wire() {
  $("tp-new").onclick = newTournament; $("tp-dlg-no").onclick = () => $("tp-dlg").close("");
  const root = $("lab-app");
  root.addEventListener("click", (e) => {
    const t = e.target, b = t.closest("[data-do]"); if (b) { DO[b.dataset.do](b); return; }
    const g = t.closest("[data-goto]"); if (g && ctx && !drill) { const p = findPath(tree(), g.dataset.goto); if (p) { goto(p[p.length - 1], true); if (!g.closest("#tp-tree")) board.reveal(); } return; }
    const m = t.closest("[data-gap]"); if (m && ctx) { const p = findPath(tree(), m.dataset.gap); if (!p) return; const n = addMove(p[p.length - 1], m.dataset.san); if (!n) return; touch(); goto(n, true); renderBelow(); board.reveal(); toast("Now choose your answer on the board."); return; }
    const s = t.closest("[data-side]"); if (s) { go("openings", s.dataset.side); return; }
    const c = t.closest("[data-color]"); if (c && ctx) { ctx.r.color = c.dataset.color; root.querySelectorAll("[data-color]").forEach((x) => x.setAttribute("aria-pressed", String(x === c))); touch(); board.orient(ctx.r.color); renderMsg(); renderOpp(ctx.r); return; }
    const k = t.closest("[data-cause]"); if (k && ctx) { const L = (ctx.r.causes = ctx.r.causes || []), i = L.indexOf(k.dataset.cause); if (i < 0) L.push(k.dataset.cause); else L.splice(i, 1); k.setAttribute("aria-pressed", String(i < 0)); touch(); return; }
    const pk = t.closest("[data-pick]"); if (pk && quiz && !quiz.pick) { const x = quiz.q[quiz.i]; quiz.pick = x.o[pk.dataset.pick]; if (quiz.pick === x.a[0]) quiz.right++; showQuiz(); return; }
    const ck = t.closest("[data-clock]"); if (ck && ctx) { ctx.r.clock = ctx.r.clock === ck.dataset.clock ? "" : ck.dataset.clock; root.querySelectorAll("[data-clock]").forEach((x) => x.setAttribute("aria-pressed", String(x.dataset.clock === ctx.r.clock))); touch(); return; }
    const u = t.closest("[data-uncheck]"); if (u) { I[u.dataset.uncheck] = I[u.dataset.uncheck].filter((x) => x.id !== u.dataset.id); touch(); showChecklist(); return; }
    const v = t.closest("[data-nav]"); if (v) nav(v.dataset.nav);
  });
  root.addEventListener("submit", (e) => { const f = e.target.closest("[data-add]"); if (!f) return; e.preventDefault(); const x = f.querySelector("input").value.trim(), k = f.dataset.add; if (!x || I[k].length >= 60) return; I[k].push({ id: M.uid(), t: x, d: false }); touch(); showChecklist(); $("a-" + k).focus(); });
  root.addEventListener("input", (e) => {
    const x = e.target; if (!S) return;
    if (x.id === "tp-comment" && cur && ctx) { cur.comment = x.value; touch(); clearTimeout(x._t); x._t = setTimeout(() => { if (ctx) renderTree(); }, 500); return; }
    if (x.id.startsWith("i-")) { const k = x.id.slice(2), v = x.value; if (k === "title") { S.title = v.slice(0, 80) || "My tournament"; $("tp-title").textContent = S.title; } else I[k] = v; touch(); return; }
    if (x.id.startsWith("r-") && ctx && ctx.r) { ctx.r[x.id.slice(2)] = x.value; touch(); }
  });
  root.addEventListener("change", (e) => {
    const x = e.target; if (x.dataset.reset && ctx && ctx.r) { const k = Number(x.dataset.reset), D = (ctx.r.reset || []).filter((y) => y !== k); if (x.checked) D.push(k); ctx.r.reset = D; touch(); renderReset(ctx.r); const again = root.querySelector(`[data-reset="${k}"]`); if (again) again.focus(); return; }
    if (x.dataset.check) { const it = I[x.dataset.check].find((y) => y.id === x.dataset.id); if (it) { it.d = x.checked; touch(); showChecklist(); const again = root.querySelector(`[data-check][data-id="${CSS.escape(it.id)}"]`); if (again) again.focus(); } return; }
    if (/^i-(start|end|place|tc|link)$/.test(x.id)) { if (x.id === "i-end" && I.start && I.end && I.end < I.start) toast("The last day is before the first day. Please check the dates."); header(); if (x.id === "i-tc") $("tp-clock").innerHTML = clockHtml(); const u = safeUrl(I.link), p = $("i-openlink"); if (p) { p.classList.toggle("hidden", !u); p.querySelector("a").href = u || "#"; } }
    if (x.id === "r-result" && ctx) { ctx.r.at = Date.now(); header(); renderReset(ctx.r); renderLikely(ctx.r); touch(); }
  });
  root.addEventListener("keydown", (e) => { if ((e.key === "Enter" || e.key === " ") && e.target.matches(".sd-mv")) { e.preventDefault(); e.target.click(); } });
  $("tp-main").onclick = () => { const p = parentOf(cur); if (!p) return; p.children = [cur, ...p.children.filter((c) => c !== cur)]; touch(); goto(cur, true); renderMsg(); renderBelow(); }; $("tp-cut").onclick = cut;
  const shapes = () => setTimeout(() => { if (!cur || !ctx || drill) return; const n = JSON.stringify(board.draw.shapes); if (n !== JSON.stringify(cur.shapes || [])) { cur.shapes = JSON.parse(n); touch(); } }, 0);
  $("tp-board").addEventListener("pointerup", (e) => { if (e.button === 2 || $("tp-board").classList.contains("cd-pen-on")) shapes(); }, true);
  document.addEventListener("keydown", (e) => {
    if (!ctx || drill || $("tp-dlg").open || /INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName)) return;
    const k = { ArrowLeft: "prev", ArrowRight: "next", Home: "first", End: "last" }[e.key]; if (k) { e.preventDefault(); nav(k); }
  });
}
