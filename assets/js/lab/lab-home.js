// ChessDepth Chess Lab - public showcase page: show the right call to action for each visitor.
import { startLabPage, esc } from "./shell.js";
import { CFG, levelFor, promoActive, promoLabel, dayKey, firstName, planToday, checkPlan, setPlayerName } from "./lab-core.js";
import { BADGES, checkBadges } from "./badges.js";

const THEMES = { fork: "Fork", pin: "Pin", skewer: "Skewer", discoveredAttack: "Discovered attack", deflection: "Deflection", attraction: "Decoy", hangingPiece: "Hanging piece", sacrifice: "Sacrifice", mateIn1: "Mate in 1", mateIn2: "Mate in 2", mateIn3: "Mate in 3", backRankMate: "Back-rank mate", promotion: "Promotion", rookEndgame: "Rook endgame", pawnEndgame: "Pawn endgame", defensiveMove: "Defensive move", quietMove: "Quiet move", intermezzo: "Zwischenzug" };
// Members see a "today" panel: daily goal, streak and the most useful next steps.
async function today(st, prog) {
  const box = document.getElementById("lab-today"); if (!box) return;
  if (!(st.user && st.access && prog)) { box.classList.add("hidden"); return; }
  const goal = prog.goal || 50, got = (prog.days || {})[dayKey()] || 0, pct = Math.min(100, Math.round((got / goal) * 100));
  const P = prog.puzzle, missed = (P.missed || []).filter((m) => (m.due || 0) <= Date.now()).length;
  const steps = [];
  if (missed) steps.push([`/lab/tactics/?set=missed`, "fa-redo", `${missed} missed puzzle${missed > 1 ? "s" : ""} due for review`, "Solve them again so they stick."]);
  try {
    const data = await fetch("/assets/lab/openings.json").then((r) => r.json());
    const due = data.courses.filter((c) => { const r = prog.openings[c.id]; return r && r.learned && !(r.whole >= 1) && r.perfect < 2 && r.last && Date.now() - r.last > 3 * 86400000; });
    if (due.length) steps.push([`/lab/openings/#${due[0].id}`, "fa-bell", `${due.length} opening${due.length > 1 ? "s" : ""} due for review`, `Start with ${due[0].name}.`]);
  } catch (e) { /* openings list unavailable */ }
  const weak = Object.entries(P.byTheme || {}).filter(([t, r]) => r.a >= 4 && THEMES[t]).map(([t, r]) => [t, r.s / r.a]).sort((a, b) => a[1] - b[1])[0];
  steps.push(["/lab/tactics/?set=trainer", "fa-crosshairs", "Train my weaknesses", weak && weak[1] < .6 ? `Your weakest theme so far: ${THEMES[weak[0]]}, ${Math.round(weak[1] * 100)}% solved cleanly.` : "New: puzzles chosen for your weaker areas."]);
  const egDone = Object.values(prog.endgames || {}).reduce((n, r) => n + Object.values(r.stars || {}).filter(Boolean).length, 0);
  const ln = prog.lessons || {};
  if (!Object.keys(ln).length) steps.push(["/lab/learn/?c=cct", "fa-brain", "New lesson course: Checks, captures and threats", "Seven short lessons, about 12 minutes."]);
  if (egDone < 3) steps.push(["/lab/endgames/", "fa-chess-king", "Learn the queen checkmate", "The first lesson in the new Endgame trainer."]);
  if (!(prog.rush && prog.rush.runs)) steps.push(["/lab/rush/", "fa-stopwatch", "Try Depth Sprint", "How many can you solve in 3 minutes?"]);
  if (!(prog.coords && prog.coords.runs)) steps.push(["/lab/coordinates/", "fa-th", "Learn the board in 30 seconds", "The Coordinates trainer."]);
  steps.push(["/lab/tactics/", "fa-bolt", "Solve rated puzzles", `Your puzzle rating: ${Math.round(P.rating)}.`]);
  checkPlan(); checkBadges(prog);
  const plan = planToday(prog), done = plan.filter((t) => t.done).length, planDone = !!(prog.plans || {})[dayKey()];
  // Point the "learn" task at the most useful thing to learn today.
  const learnStep = steps.find((x) => /opening|lesson|endgame/i.test(x[2]));
  if (learnStep) { const t = plan.find((x) => x.id === "learn"); t.href = learnStep[0]; t.sub = learnStep[2]; }
  const days = prog.streak.count || 0, trainedToday = got > 0;
  const streakLine = trainedToday ? `<i class="fas fa-fire"></i> ${days}-day streak` : days ? `<i class="fas fa-fire"></i> Train today to keep your ${days}-day streak` : `<i class="fas fa-fire"></i> Start a streak today`;
  const earned = BADGES.filter((b) => prog.badges[b.id]), seen = new Set(), next = BADGES.filter((b) => { const fam = b.id.replace(/-[^-]+$/, ""); if (prog.badges[b.id] || seen.has(fam)) return false; seen.add(fam); return true; }).slice(0, 3);
  box.innerHTML = `<div class="lab-today-head"><div><p class="lab-hero-kicker">Today</p><h2 class="lab-h2">Welcome back, ${esc(firstName(st.user))}</h2>${nameLine(st)}</div>
      <div class="lab-today-goal"><div class="lab-ring" style="--p:${pct}"><span>${got}<small>/${goal}</small></span></div><div><b>${got >= goal ? "Daily goal reached!" : "Daily goal"}</b><p>${got >= goal ? "Great work. Anything more is a bonus." : `${goal - got} more points today`}</p><p class="lab-streak-line${!trainedToday && days ? " is-risk" : ""}">${streakLine}</p></div></div></div>
    <div class="lab-plan${planDone ? " is-done" : ""}">
      <div class="lab-plan-head"><h3><i class="fas fa-clipboard-list"></i> Today's training plan <small>about 15 minutes</small></h3><span class="lab-plan-count">${planDone ? '<i class="fas fa-check-circle"></i> Done! +25 bonus' : `${done} of 4 done · finish all for +25 bonus points`}</span></div>
      <div class="lab-plan-bar" role="progressbar" aria-label="Plan progress" aria-valuenow="${done}" aria-valuemin="0" aria-valuemax="4"><span style="width:${done * 25}%"></span></div>
      <ol class="lab-plan-list">${plan.map((t) => `<li class="${t.done ? "is-done" : ""}"><a href="${t.href}"><span class="lab-plan-check" aria-hidden="true">${t.done ? '<i class="fas fa-check"></i>' : `<i class="fas ${t.icon}"></i>`}</span><span><b>${esc(t.title)}</b><small>${esc(t.sub)}</small></span><span class="sr-only">${t.done ? "(done)" : ""}</span></a></li>`).join("")}</ol>
    </div>
    <h3 class="lab-h3">Also suggested for you</h3>
    <div class="lab-next">${steps.slice(0, 4).map(([href, ic, t, sub]) => `<a class="lab-next-item" href="${href}"><i class="fas ${ic}"></i><span><b>${esc(t)}</b><small>${esc(sub)}</small></span><i class="fas fa-chevron-right lab-next-go"></i></a>`).join("")}</div>
    <div class="lab-badges-strip"><div><h3 class="lab-h3"><i class="fas fa-medal"></i> Badges <small>${earned.length} of ${BADGES.length}</small></h3>
      <p>${earned.length ? earned.slice(-6).reverse().map((b) => `<span class="lab-badge" title="${esc(b.desc)}"><i class="fas ${b.icon}"></i>${esc(b.name)}</span>`).join("") : "Earn your first badge by solving a puzzle."}</p></div>
      ${next.length ? `<div class="lab-badges-next"><small>Next to earn</small>${next.map((b) => `<span class="lab-badge is-locked" title="${esc(b.desc)}"><i class="fas ${b.icon}"></i>${esc(b.desc)}</span>`).join("")}</div>` : ""}
      <a class="lab-tool-link" href="/lab/progress/#badges">See all badges</a></div>`;
  box.classList.remove("hidden");
  wireName(st);
}

// The player's name. Many children sign in with a parent's Google account, so the Lab lets them set their own name.
function nameKey(st) { return "cd-lab-name-ok-" + (st.user && st.user.uid); }
function nameOk(st) { try { return localStorage.getItem(nameKey(st)); } catch (e) { return null; } }
function nameLine(st) {
  const u = st.user, ask = u.nameSource === "google" && !nameOk(st);
  const form = `<form class="lab-name-form" data-name-form hidden><label for="lab-player-name">Player's name</label><div><input id="lab-player-name" maxlength="30" autocomplete="off" placeholder="e.g. Aarav" value="${esc(u.playerName || "")}"><button type="submit">Save</button><button type="button" data-name-cancel class="lab-name-cancel">Cancel</button></div><p class="lab-name-msg" role="status"></p></form>`;
  if (ask) return `<div class="lab-name-ask" data-name-ask><p><i class="fas fa-user-edit" aria-hidden="true"></i> <b>Who is training?</b> This account shows the name from Google (${esc(u.googleName || "no name")}). If a child is using a parent's account, enter the player's own name. It is used on your progress, badges and the leaderboards.</p><div class="lab-name-ask-btns"><button type="button" data-name-edit>Enter the player's name</button><button type="button" data-name-ok class="lab-name-cancel">${esc(firstName(u))} is right</button></div></div>${form}`;
  const src = u.nameSource === "enrollment" ? "from your academy enrollment" : u.nameSource === "player" ? "" : "from your Google account";
  return `<p class="lab-name-line">Training as <b>${esc(u.name || "Student")}</b>${src ? ` <small>(${src})</small>` : ""} · <button type="button" data-name-edit class="lab-link-btn">Change name</button></p>${form}`;
}
function wireName(st) {
  const box = document.getElementById("lab-today"); if (!box) return;
  const form = box.querySelector("[data-name-form]"); if (!form) return;
  const input = form.querySelector("input"), msg = form.querySelector(".lab-name-msg"), ask = box.querySelector("[data-name-ask]");
  box.querySelectorAll("[data-name-edit]").forEach((b) => b.addEventListener("click", () => { form.hidden = false; if (ask) ask.hidden = true; input.focus(); input.select(); }));
  box.querySelector("[data-name-ok]")?.addEventListener("click", () => { try { localStorage.setItem(nameKey(st), "1"); } catch (e) {} ask.remove(); });
  form.querySelector("[data-name-cancel]").addEventListener("click", () => { form.hidden = true; if (ask) ask.hidden = false; });
  form.addEventListener("submit", async (e) => {
    e.preventDefault(); msg.textContent = "Saving…";
    try { await setPlayerName(input.value); try { localStorage.setItem(nameKey(st), "1"); } catch (x) {} msg.textContent = "Saved."; }
    catch (err) { msg.textContent = err.message || "Couldn't save the name. Please try again."; }
  });
}

startLabPage({
  publicPage(st, prog) {
    today(st, prog);
    const cta = document.getElementById("lab-hero-cta"), price = document.getElementById("lab-price-line");
    const unlocked = st.user && st.access;
    document.querySelectorAll("[data-lock]").forEach((e) => { e.innerHTML = unlocked ? '<i class="fas fa-unlock"></i> Unlocked' : promoActive() ? '<i class="fas fa-gift"></i> Free now' : '<i class="fas fa-lock"></i> Members'; e.classList.toggle("is-open", !!unlocked || promoActive()); });
    price.innerHTML = (promoActive() ? `<b>Launch offer:</b> every feature is free until ${esc(promoLabel())}, just sign in. ` : "") + `<b>ChessDepth Academy students: free forever</b> with your enrollment number. ` + (CFG.priceMonth ? `Membership for everyone else${promoActive() ? " after the offer" : ""}: <b>US$${esc(CFG.priceMonth)} a month</b>, or <b>US$${esc(CFG.priceYear)} a year</b> (2 months free).` : CFG.price ? `Membership for everyone else: <b>${esc(CFG.price)}</b>` : "Membership pricing for everyone else will be announced soon.");
    if (st.offline) {
      cta.innerHTML = `<button type="button" class="lab-btn" data-act="reload"><i class="fas fa-redo"></i>Try again</button><span class="lab-hero-note">We couldn't reach the sign-in service. Check your internet connection.</span>`;
    } else if (st.mode === "closed") {
      cta.innerHTML = `<a class="lab-btn" href="${esc(CFG.notifyUrl)}" target="_blank" rel="noopener noreferrer"><i class="fab fa-whatsapp"></i>Notify me at launch</a><span class="lab-hero-note">Opening soon</span>`;
    } else if (!st.user) {
      cta.innerHTML = promoActive()
        ? `<button type="button" class="lab-btn" data-act="signin"><i class="fas fa-gift"></i>Sign in free</button><span class="lab-hero-note">Launch offer: everything free until ${esc(promoLabel())}</span>`
        : `<button type="button" class="lab-btn" data-act="signin"><i class="fas fa-sign-in-alt"></i>Sign in to get started</button>`;
    } else if (!st.access) {
      cta.innerHTML = `<a class="lab-btn" href="/lab/tactics/"><i class="fas fa-crown"></i>Join the Chess Lab</a><span class="lab-hero-note">Signed in as ${esc(st.user.email)}</span>`;
    } else {
      const lv = levelFor(prog ? prog.points : 0);
      cta.innerHTML = `<a class="lab-btn" href="/lab/tactics/"><i class="fas fa-bolt"></i>Continue training</a><span class="lab-hero-note">${lv.icon} ${lv.name} · ${prog ? prog.points : 0} points</span>`;
    }
  },
});
