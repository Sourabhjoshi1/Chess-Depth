// ChessDepth Chess Lab - Progress dashboard.
import { rankOf } from "../blindfold-meta.js";
import { startLabPage, esc } from "./shell.js";
import { levelFor, LEVELS, leaderboard, weekKey, resetDemoProgress, dayKey, firstName, checkPlan } from "./lab-core.js";
import { BADGES, checkBadges } from "./badges.js";
import * as TR from "./trainer.js";

const THEMES = { advantage: "Winning advantage", fork: "Fork", pin: "Pin", skewer: "Skewer", discoveredAttack: "Discovered attack", deflection: "Deflection", attraction: "Decoy", hangingPiece: "Hanging piece", sacrifice: "Sacrifice", mateIn1: "Mate in 1", mateIn2: "Mate in 2", mateIn3: "Mate in 3", backRankMate: "Back-rank mate", promotion: "Promotion", endgame: "Endgame", rookEndgame: "Rook endgame", pawnEndgame: "Pawn endgame", middlegame: "Middlegame", opening: "Opening", defensiveMove: "Defensive move", quietMove: "Quiet move", advancedPawn: "Advanced pawn", kingsideAttack: "Kingside attack", exposedKing: "Exposed king", intermezzo: "Zwischenzug", clearance: "Clearance", doubleCheck: "Double check", trappedPiece: "Trapped piece", capturingDefender: "Capture the defender", interference: "Interference", xRayAttack: "X-ray", smotheredMate: "Smothered mate" };

startLabPage({ toolName: "your Progress dashboard", ready: run });

async function run(st, prog) {
  const P = prog.puzzle, lv = levelFor(prog.points);
  const set = (id, html) => { const e = document.getElementById(id); if (e) e.innerHTML = html; };

  // Level
  set("pd-level", `<div class="pd-level-icon">${lv.icon}</div><div class="pd-level-body"><p class="pd-label">Level</p><p class="pd-big">${lv.name}</p>
    <div class="pd-bar" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="${lv.pct}"><span style="width:${lv.pct}%"></span></div>
    <p class="pd-small">${lv.next ? `${lv.toNext} points to ${lv.next.icon} ${lv.next.name}` : "Highest level reached!"}</p></div>`);
  set("pd-points", `<p class="pd-label">Total points</p><p class="pd-big">${prog.points}</p><p class="pd-small">${prog.week.points} this week</p>`);
  set("pd-streak", `<p class="pd-label">Day streak</p><p class="pd-big"><i class="fas fa-fire"></i> ${prog.streak.count || 0}</p><p class="pd-small">Best: ${prog.streak.best || 0} days</p>`);
  set("pd-rating", `<p class="pd-label">Puzzle rating</p><p class="pd-big">${Math.round(P.rating)}</p><p class="pd-small">${P.solved} solved · best run ${P.bestRun || 0}</p>`);

  const PS = prog.pstreak || { best: 0, runs: 0, last: 0 };
  set("pd-pstreak", `<p class="pd-label">Depth Dive best</p><p class="pd-big"><i class="fas fa-fire-alt"></i> ${PS.best}</p><p class="pd-small">${PS.runs ? `${PS.runs} runs · last ${PS.last}` : `<a href="/lab/streak/">Play your first streak</a>`}</p>`);

  const RU = prog.rush || {}, CO = (prog.coords || {}).best || {};
  set("pd-rush", `<p class="pd-label">Depth Sprint best</p><p class="pd-big"><i class="fas fa-stopwatch"></i> ${RU.best3 || 0} <small class="pd-unit">3 min</small></p><p class="pd-small">${RU.runs ? `5 min: ${RU.best5 || 0} · ${RU.runs} runs` : `<a href="/lab/rush/">Play your first rush</a>`}</p>`);
  const cf = Math.max(CO["find-w"] || 0, CO["find-b"] || 0, CO["find-r"] || 0), cn = Math.max(CO["name-w"] || 0, CO["name-b"] || 0, CO["name-r"] || 0);
  set("pd-coords", `<p class="pd-label">Coordinates best</p><p class="pd-big"><i class="fas fa-th"></i> ${cf}</p><p class="pd-small">${(prog.coords || {}).runs ? `Find the square · Name the square: ${cn}` : `<a href="/lab/coordinates/">Try the 30-second drill</a>`}</p>`);
  const BF = prog.blind || {};
  set("pd-blind", `<p class="pd-label">Blindfold rank</p><p class="pd-big"><i class="fas fa-eye-slash"></i> ${rankOf(BF.best || 0).title}</p><p class="pd-small">${BF.rounds ? `${BF.best || 0} of 30 medals · ${BF.rounds} ${BF.rounds === 1 ? "round" : "rounds"}` : `<a href="/blindfold/">Try your first drill</a>`}</p>`);
  const EG = prog.endgames || {}; let egPos = 0, egStars = 0; Object.values(EG).forEach((r) => Object.values(r.stars || {}).forEach((n) => { if (n) { egPos++; egStars += n; } }));
  set("pd-endgames", `<p class="pd-label">Endgames</p><p class="pd-big"><i class="fas fa-chess-king"></i> ${egPos} <small class="pd-unit">of 48</small></p><p class="pd-small">${egPos ? `${egStars} stars earned` : `<a href="/lab/endgames/">Start with the queen mate</a>`}</p>`);

  // Training calendar: points per day for the last 18 weeks (Monday to Sunday columns).
  const days = prog.days || {}, todayD = new Date(); todayD.setHours(0, 0, 0, 0);
  const startD = new Date(todayD); startD.setDate(startD.getDate() - ((startD.getDay() + 6) % 7) - 7 * 17);
  const cells = []; let active = 0, total = 0;
  for (let d = new Date(startD); d <= todayD; d.setDate(d.getDate() + 1)) {
    const k = d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0"), v = days[k] || 0;
    if (v) { active++; total += v; }
    const lvl = v === 0 ? 0 : v < 20 ? 1 : v < 50 ? 2 : v < 100 ? 3 : 4;
    cells.push(`<span class="pd-cal-d l${lvl}" title="${d.toLocaleDateString("en-GB", { day: "numeric", month: "short" })}: ${v} points"></span>`);
  }
  set("pd-calendar", `<div class="pd-cal" role="img" aria-label="Points per day for the last 18 weeks: ${active} active days">${cells.join("")}</div>
    <p class="pd-small">${active ? `${active} training day${active > 1 ? "s" : ""} and ${total} points in the last 18 weeks.` : "Each day you earn points, its square fills in."} <span class="pd-cal-key">Less <span class="pd-cal-d l0"></span><span class="pd-cal-d l1"></span><span class="pd-cal-d l2"></span><span class="pd-cal-d l3"></span><span class="pd-cal-d l4"></span> More</span></p>`);

  // Rating chart, with a range switch and a date axis.
  const fmtD = (t) => new Date(t).toLocaleDateString("en-GB", { day: "numeric", month: "short" });
  function drawChart(range) {
    const all = P.history, H = range ? all.filter((x) => x[0] >= Date.now() - range * 86400000) : all;
    if (H.length < 2) { set("pd-chart", all.length >= 2 ? `<p class="pd-empty">No rated puzzles in the last ${range} days. Try a longer range.</p>` : `<p class="pd-empty">Solve a few puzzles in the <a href="/lab/tactics/">Tactics trainer</a> to see your rating chart.</p>`); return; }
    const w = 560, h = 180, padL = 40, padR = 12, padT = 14, padB = 28, ys = H.map((x) => x[1]);
    const lo = Math.floor((Math.min(...ys) - 15) / 50) * 50, hi = Math.ceil((Math.max(...ys) + 15) / 50) * 50;
    const t0 = H[0][0], t1 = H[H.length - 1][0], byTime = t1 - t0 > 2 * 86400000;
    const X = (p, i) => padL + (byTime ? (p[0] - t0) / (t1 - t0) : i / (H.length - 1)) * (w - padL - padR), Y = (v) => h - padB - ((v - lo) * (h - padT - padB)) / (hi - lo || 1);
    const pts = H.map((p, i) => `${X(p, i).toFixed(1)},${Y(p[1]).toFixed(1)}`).join(" ");
    const area = `${X(H[0], 0).toFixed(1)},${h - padB} ${pts} ${X(H[H.length - 1], H.length - 1).toFixed(1)},${h - padB}`;
    const step = (hi - lo) > 300 ? 100 : 50, grid = []; for (let v = lo; v <= hi; v += step) grid.push(v);
    const ticks = byTime ? [0, .5, 1].map((f) => t0 + f * (t1 - t0)) : [t0, t1];
    const best = Math.max(...ys), change = ys[ys.length - 1] - ys[0];
    set("pd-chart", `<div class="pd-chart-stats"><span><b>${ys[ys.length - 1]}</b> now</span><span class="${change >= 0 ? "pd-up" : "pd-down"}"><b>${change >= 0 ? "+" : ""}${change}</b> in this range</span><span><b>${best}</b> best</span></div>
      <svg viewBox="0 0 ${w} ${h}" class="pd-svg" role="img" aria-label="Puzzle rating ${range ? `over the last ${range} days` : "over all your puzzles"}, from ${ys[0]} to ${ys[ys.length - 1]}">
      ${grid.map((v) => `<line x1="${padL}" x2="${w - padR}" y1="${Y(v)}" y2="${Y(v)}" class="pd-grid"/><text x="${padL - 6}" y="${Y(v) + 4}" text-anchor="end" class="pd-axis">${v}</text>`).join("")}
      ${ticks.map((t, i) => `<text x="${byTime ? padL + ((t - t0) / (t1 - t0 || 1)) * (w - padL - padR) : i ? w - padR : padL}" y="${h - 8}" text-anchor="${i === 0 ? "start" : i === ticks.length - 1 ? "end" : "middle"}" class="pd-axis">${fmtD(t)}</text>`).join("")}
      <polygon points="${area}" class="pd-area"/><polyline points="${pts}" class="pd-line"/><circle cx="${X(H[H.length - 1], H.length - 1)}" cy="${Y(ys[ys.length - 1])}" r="4" class="pd-dot"/></svg>
      <p class="pd-small">${H.length} rated puzzles, ${fmtD(t0)} to ${fmtD(t1)}</p>`);
  }
  let range = 30; drawChart(range);
  document.getElementById("pd-range")?.addEventListener("click", (e) => { const b = e.target.closest("[data-r]"); if (!b) return; range = Number(b.dataset.r); document.querySelectorAll("#pd-range button").forEach((x) => x.classList.toggle("is-active", x === b)); drawChart(range); });

  // Themes: strongest and the ones that need work (at least 3 tries), each linking to training.
  const th = Object.entries(P.byTheme).filter(([, r]) => r.a >= 3 && true).map(([t, r]) => ({ t, s: r.s, a: r.a, pct: Math.round((r.s / r.a) * 100) }));
  const strong = th.slice().sort((a, b) => b.pct - a.pct || b.a - a.a).slice(0, 4), weakList = th.slice().sort((a, b) => a.pct - b.pct || b.a - a.a).filter((r) => !strong.slice(0, 2).includes(r)).slice(0, 4);
  const row = (r, link) => `<div class="pd-theme"><span class="pd-theme-name">${link ? `<a href="/lab/tactics/?theme=${encodeURIComponent(r.t)}">${esc(THEMES[r.t] || r.t)}</a>` : esc(THEMES[r.t] || r.t)}</span><span class="pd-theme-bar"><span style="width:${r.pct}%" class="${r.pct >= 70 ? "good" : r.pct >= 40 ? "mid" : "low"}"></span></span><span class="pd-theme-pct">${r.pct}% <small>(${r.s}/${r.a})</small></span></div>`;
  // The trainer's estimate for each area, weakest first.
  function areas() {
    const s = TR.summary(P), rows = s.rows.filter((r) => r.known); if (!rows.length) return "";
    return `<h3 class="pd-h3 pd-h3-weak"><i class="fas fa-chart-bar"></i> Strength by area <small>${s.known} of ${s.total} measured, weakest first</small></h3><ul class="pd-list">${rows.map((r) => `<li><span><a href="/lab/tactics/?area=${r.g}">${esc(r.name)}</a></span><span>${r.rating} <small>(${r.s}/${r.a})</small></span></li>`).join("")}</ul>`;
  }
  set("pd-themes", th.length >= 2 ? `<h3 class="pd-h3"><i class="fas fa-arrow-up"></i> Strongest</h3>${strong.map((r) => row(r)).join("")}
      <h3 class="pd-h3 pd-h3-weak"><i class="fas fa-crosshairs"></i> Needs work <small>tap a theme to train it</small></h3>${weakList.map((r) => row(r, true)).join("")}
      ${weakList[0] ? `<a class="lab-btn-o pd-train" href="/lab/tactics/?theme=${encodeURIComponent(weakList[0].t)}"><i class="fas fa-bolt"></i>Train ${esc(THEMES[weakList[0].t] || weakList[0].t)} now</a>` : ""}`
    + areas() : areas() || `<p class="pd-empty">Solve at least 3 puzzles of a theme to see your strongest and weakest themes here.</p>`);

  // Openings
  const data = await fetch("/assets/lab/openings.json").then((r) => r.json()).catch(() => ({ courses: [] }));
  const rows = data.courses.map((c) => { const r = prog.openings[c.id]; const s = !r ? "Not started" : (r.whole >= 1 || r.perfect >= 2) ? "Mastered" : r.learned ? "Learned" : "Started"; return { c, r, s }; });
  const counts = { Mastered: 0, Learned: 0, Started: 0 }; rows.forEach((x) => { if (counts[x.s] != null) counts[x.s]++; });
  const begun = rows.filter((x) => x.s !== "Not started");
  set("pd-openings", !data.courses.length ? `<p class="pd-empty">The openings list couldn't load right now.</p>` : `<p class="pd-small">${counts.Mastered} mastered · ${counts.Learned} learned · ${data.courses.length - counts.Mastered - counts.Learned - counts.Started} not started</p>
    ${begun.length ? "" : `<p class="pd-empty">Openings you learn will appear here.</p>`}<ul class="pd-list">${begun.map((x) => `<li><span><a href="/lab/openings/#${x.c.id}">${esc(x.c.name)}</a></span><span class="pd-state pd-${x.s.replace(/\s/g, "").toLowerCase()}">${x.s}</span></li>`).join("")}</ul><p class="pd-small"><a href="/lab/openings/">${begun.length ? "Open the opening courses" : "Choose your first opening"}</a></p>`);

  // Activity
  set("pd-activity", prog.log.length ? `<ul class="pd-list">${prog.log.slice(0, 10).map((l) => `<li><span>${esc(l.why)}</span><span class="pd-pts">+${l.pts}</span></li>`).join("")}</ul>` : `<p class="pd-empty">Your recent points will appear here.</p>`);

  // Leaderboard
  try {
    const lb = await leaderboard();
    set("pd-leaderboard", `<p class="pd-small">Week ${weekKey().split("-W")[1]} · points earned this week${lb.sample ? " · sample players shown in demo mode" : ""}</p>
      <ol class="pd-lb">${lb.rows.slice(0, 10).map((r, i) => `<li class="${r.me ? "me" : ""}"><span class="pd-rank">${i + 1}</span><span class="pd-lb-name">${esc(r.name)}</span><span class="pd-lb-pts">${r.weeklyPoints}</span></li>`).join("")}</ol>`);
  } catch (e) { set("pd-leaderboard", `<p class="pd-empty">The leaderboard couldn't load right now.</p>`); }

  // Games against the computer
  const PL = prog.play || {}, bestWin = Math.max(0, ...Object.entries(PL.byLevel || {}).filter(([, r]) => r.w).map(([k]) => Number(k)));
  set("pd-games", `<p class="pd-label">Games vs computer</p><p class="pd-big"><i class="fas fa-chess"></i> ${PL.games || 0}</p><p class="pd-small">${PL.games ? `${PL.w} won · ${PL.d} drawn · ${PL.l} lost${bestWin ? ` · best win: level ${bestWin}` : ""}` : `<a href="/lab/play/">Play your first game</a>`}</p>`);

  // This week vs last week
  const W = weekStats(prog);
  const delta = (a, b) => { const d = a - b; return d === 0 ? `<small class="pd-same">same as last week</small>` : `<small class="${d > 0 ? "pd-up" : "pd-down"}">${d > 0 ? "+" : ""}${d} vs last week</small>`; };
  set("pd-week", `<div class="pd-week-head"><h2 class="pd-h2">This week</h2><p class="pd-small">${fmtD(W.start)} to today</p></div>
    <div class="pd-week-grid">
      <div><b>${W.cur.points}</b><span>points</span>${delta(W.cur.points, W.prev.points)}</div>
      <div><b>${W.cur.active}</b><span>training days</span>${delta(W.cur.active, W.prev.active)}</div>
      <div><b>${W.cur.puzzles}</b><span>puzzles solved</span>${delta(W.cur.puzzles, W.prev.puzzles)}</div>
      <div><b>${W.cur.games}</b><span>games played</span>${delta(W.cur.games, W.prev.games)}</div>
      <div><b>${W.cur.plans}</b><span>daily plans done</span>${delta(W.cur.plans, W.prev.plans)}</div>
      <div><b>${W.ratingChange >= 0 ? "+" : ""}${W.ratingChange}</b><span>puzzle rating</span><small>${W.rated ? "change this week" : "no rated puzzles this week"}</small></div>
    </div>${W.cur.active === 0 ? `<p class="pd-tip"><i class="fas fa-lightbulb"></i> A new week: <a href="/lab/">today's training plan</a> takes about 15 minutes.</p>` : ""}`);

  // Badges
  checkPlan(); checkBadges(prog);
  const earnedN = BADGES.filter((b) => prog.badges[b.id]).length;
  set("pd-badges", `<p class="pd-small">${earnedN} of ${BADGES.length} earned</p><div class="pd-badges">${BADGES.map((b) => { const t = prog.badges[b.id]; return `<div class="pd-badge${t ? " is-earned" : ""}"><span class="pd-badge-ic"><i class="fas ${t ? b.icon : "fa-lock"}"></i></span><span><b>${esc(b.name)}</b><small>${esc(b.desc)}${t ? ` · ${fmtD(t)}` : ""}</small></span></div>`; }).join("")}</div>`);

  // Report for parents and coaches
  document.getElementById("pd-report-btn")?.addEventListener("click", () => openReport(st, prog, W, strong, weakList, bestWin, earnedN));

  // Levels legend
  set("pd-levels", LEVELS.map((l) => `<span class="pd-lvl${l.name === lv.name ? " is-current" : ""}">${l.icon} ${l.name} <small>${l.min}+</small></span>`).join(""));

  const reset = document.getElementById("pd-reset");
  if (st.mode === "demo" && reset) { reset.classList.remove("hidden"); reset.addEventListener("click", () => { resetDemoProgress(); location.reload(); }); }
}

// ---------- weekly numbers ----------
const keyOf = (d) => dayKey(d);
function weekStats(prog) {
  const start = new Date(); start.setHours(0, 0, 0, 0); start.setDate(start.getDate() - ((start.getDay() + 6) % 7));
  const prevStart = new Date(start); prevStart.setDate(prevStart.getDate() - 7);
  const sum = (from, to) => {
    const o = { points: 0, active: 0, puzzles: 0, games: 0, plans: 0 };
    for (let d = new Date(from); d < to; d.setDate(d.getDate() + 1)) {
      const k = keyOf(d), v = (prog.days || {})[k] || 0; o.points += v; if (v) o.active++;
      o.puzzles += (((prog.puzzle.daily || {})[k]) || { s: 0 }).s; if ((prog.plans || {})[k]) o.plans++;
    }
    o.games = ((prog.play || {}).history || []).filter((h) => h[0] >= from.getTime() && h[0] < to.getTime()).length;
    return o;
  };
  const now = new Date(); now.setHours(24, 0, 0, 0);
  const H = prog.puzzle.history || [], before = H.filter((x) => x[0] < start.getTime()), inWeek = H.filter((x) => x[0] >= start.getTime());
  const ratingChange = inWeek.length ? inWeek[inWeek.length - 1][1] - (before.length ? before[before.length - 1][1] : inWeek[0][1]) : 0;
  return { start, rated: inWeek.length, cur: sum(start, now), prev: sum(prevStart, start), ratingChange };
}
function last30(prog) {
  const o = { points: 0, active: 0, puzzles: 0, tried: 0, games: 0, wins: 0 }, from = Date.now() - 30 * 86400000;
  for (let i = 0; i < 30; i++) { const d = new Date(Date.now() - i * 86400000), k = keyOf(d), v = (prog.days || {})[k] || 0; o.points += v; if (v) o.active++; const pz = (prog.puzzle.daily || {})[k]; if (pz) { o.puzzles += pz.s; o.tried += pz.a; } }
  const G = ((prog.play || {}).history || []).filter((h) => h[0] >= from); o.games = G.length; o.wins = G.filter((h) => h[2] === "w").length;
  const H = (prog.puzzle.history || []).filter((x) => x[0] >= from); o.rFrom = H.length ? H[0][1] : null; o.rTo = H.length ? H[H.length - 1][1] : null;
  return o;
}

// ---------- report ----------
function openReport(st, prog, W, strong, weak, bestWin, earnedN) {
  const box = document.getElementById("pd-report"), lv = levelFor(prog.points), M = last30(prog), name = (st.user && st.user.name) || firstName(st.user);
  const T = (t) => THEMES[t] || t, today = new Date().toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" });
  const eg = Object.values(prog.endgames || {}).reduce((n, r) => n + Object.values(r.stars || {}).filter(Boolean).length, 0);
  const op = Object.values(prog.openings || {}).filter((r) => r && (r.whole >= 1 || r.perfect >= 2)).length;
  const lessons = Object.values(prog.lessons || {}).reduce((n, r) => n + ((r && r.done) || []).length, 0);
  const advice = [];
  if (weak[0]) advice.push(`Practise ${T(weak[0].t).toLowerCase()} puzzles: ${weak[0].pct}% solved cleanly so far.`);
  if (M.active < 8) advice.push("Aim for 3 to 4 short sessions a week. Today's training plan takes about 15 minutes.");
  if (!M.games) advice.push("Play a few games against the computer to use the ideas in real positions.");
  if (eg < 5) advice.push("Learn the basic checkmates in the Endgame trainer.");
  if (!advice.length) advice.push("Keep the routine going and move up a computer level after two wins in a row.");
  const lines = [
    `ChessDepth Chess Lab progress report: ${name}`, `Date: ${today}`, "",
    `1. Level: ${lv.name}, ${prog.points} points in total`,
    `2. Last 30 days: ${M.active} training days, ${M.points} points`,
    `3. Puzzles: ${M.puzzles} solved cleanly out of ${M.tried} in the last 30 days. Puzzle rating ${Math.round(prog.puzzle.rating)}${M.rFrom != null ? ` (${M.rTo - M.rFrom >= 0 ? "+" : ""}${M.rTo - M.rFrom} in 30 days)` : ""}`,
    `4. Games vs computer: ${M.games} in the last 30 days, ${M.wins} won${bestWin ? `. Best win: level ${bestWin}` : ""}`,
    `5. Strongest themes: ${strong.slice(0, 3).map((r) => T(r.t)).join(", ") || "not enough puzzles yet"}`,
    `6. To work on: ${weak.slice(0, 3).map((r) => T(r.t)).join(", ") || "not enough puzzles yet"}`,
    `7. Day streak: ${prog.streak.count || 0} (best ${prog.streak.best || 0})`,
    `8. Next step: ${advice[0]}`,
  ];
  const text = lines.join("\n");
  box.innerHTML = `<div class="pd-rp">
    <div class="pd-rp-top"><img src="/assets/images/icon-192.png" alt="" width="44" height="44"><div><p class="pd-rp-kicker">ChessDepth Chess Lab</p><h2>Progress report: ${esc(name)}</h2><p class="pd-small">${esc(today)} · covers the last 30 days</p></div></div>
    <div class="pd-rp-grid">
      <div><b>${lv.icon} ${esc(lv.name)}</b><span>level · ${prog.points} points</span></div>
      <div><b>${M.active}</b><span>training days</span></div>
      <div><b>${Math.round(prog.puzzle.rating)}</b><span>puzzle rating${M.rFrom != null ? ` (${M.rTo - M.rFrom >= 0 ? "+" : ""}${M.rTo - M.rFrom})` : ""}</span></div>
      <div><b>${M.puzzles}</b><span>puzzles solved cleanly</span></div>
      <div><b>${M.games}</b><span>games vs computer · ${M.wins} won</span></div>
      <div><b>${prog.streak.best || 0}</b><span>best day streak</span></div>
    </div>
    <div class="pd-rp-cols">
      <div><h3>Strengths</h3><ul>${strong.slice(0, 3).map((r) => `<li>${esc(T(r.t))}: ${r.pct}% (${r.s}/${r.a})</li>`).join("") || "<li>Not enough puzzles yet</li>"}</ul></div>
      <div><h3>To work on</h3><ul>${weak.slice(0, 3).map((r) => `<li>${esc(T(r.t))}: ${r.pct}% (${r.s}/${r.a})</li>`).join("") || "<li>Not enough puzzles yet</li>"}</ul></div>
      <div><h3>Courses</h3><ul><li>${lessons} lessons completed</li><li>${op} opening course${op === 1 ? "" : "s"} mastered</li><li>${eg} of 48 endgame positions</li><li>${earnedN} badge${earnedN === 1 ? "" : "s"} earned</li></ul></div>
    </div>
    <h3>Coach's suggestions</h3><ol class="pd-rp-adv">${advice.slice(0, 3).map((a) => `<li>${esc(a)}</li>`).join("")}</ol>
    <p class="pd-rp-foot">ChessDepth Academy · chessdepth.in · info@chessdepth.in</p>
    <div class="pd-rp-act"><button type="button" class="lab-btn" data-rp="print"><i class="fas fa-print"></i>Print or save as PDF</button>
      <a class="lab-btn-o" data-rp="wa" href="https://wa.me/?text=${encodeURIComponent(text)}" target="_blank" rel="noopener"><i class="fab fa-whatsapp"></i>Send on WhatsApp</a>
      <button type="button" class="lab-btn-o" data-rp="copy"><i class="far fa-copy"></i>Copy as text</button>
      <button type="button" class="lab-btn-o" data-rp="close"><i class="fas fa-times"></i>Close</button></div></div>`;
  box.classList.remove("hidden"); box.scrollIntoView({ behavior: "smooth", block: "start" });
  box.onclick = async (e) => {
    const b = e.target.closest("[data-rp]"); if (!b) return;
    if (b.dataset.rp === "print") { document.documentElement.classList.add("pd-print-report"); window.print(); setTimeout(() => document.documentElement.classList.remove("pd-print-report"), 500); }
    if (b.dataset.rp === "copy") { try { await navigator.clipboard.writeText(text); b.innerHTML = '<i class="fas fa-check"></i>Copied'; } catch (err) { b.textContent = "Copy didn't work"; } }
    if (b.dataset.rp === "close") box.classList.add("hidden");
  };
}
