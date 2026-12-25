// ChessDepth Chess Lab - page shell: access screens (gate), Lab bar (points/level), toasts.
import { CFG, initLab, onChange, signIn, signOut, unlockDemo, exitDemo, loadProgress, levelFor, track, promoActive, promoLabel, claimEnrollment } from "./lab-core.js";

const $ = (s, r = document) => r.querySelector(s);
const esc = (s) => String(s == null ? "" : s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

function enrollForm(compact) {
  return `<form class="lab-enroll${compact ? " lab-enroll-compact" : ""}" data-enroll>
    <label for="enroll-no-${compact ? "b" : "g"}"><i class="fas fa-graduation-cap"></i> <b>ChessDepth Academy student?</b> The Chess Lab is free forever for you. Enter your enrollment number:</label>
    <div class="lab-enroll-row"><input id="enroll-no-${compact ? "b" : "g"}" name="no" autocomplete="off" autocapitalize="characters" spellcheck="false" placeholder="Your enrollment number" required>
    <button type="submit" class="lab-btn">Unlock</button></div>
    <p class="lab-enroll-msg" role="status"></p></form>`;
}
function gateHTML(st, toolName) {
  const tool = esc(toolName || "the Chess Lab");
  const features = `<ul class="lab-gate-list">
      <li><i class="fas fa-graduation-cap"></i>Learn with short lessons, openings and endgames</li>
      <li><i class="fas fa-puzzle-piece"></i>Solve puzzles that match your level</li>
      <li><i class="fas fa-chess"></i>Play the computer at 8 levels</li>
      <li><i class="fas fa-chart-line"></i>See your progress and share a report</li></ul>`;
  if (st.offline) return problemCard("We couldn't reach the sign-in service", "Check your internet connection, then try again. Your progress is safe.");
  if (st.mode === "closed") {
    return `<div class="lab-gate-card"><p class="lab-gate-kicker">Opening soon</p><h2>The Chess Lab is almost ready</h2>
      <p>Student accounts open shortly. Leave your number on WhatsApp and we'll tell you the day it launches.</p>${promoActive() ? `<p class="lab-offer-note"><i class="fas fa-gift"></i> Launch offer: everything free until ${esc(promoLabel())}.</p>` : ""}${features}
      <a class="lab-btn" href="${esc(CFG.notifyUrl)}" target="_blank" rel="noopener noreferrer"><i class="fab fa-whatsapp"></i>Notify me at launch</a></div>`;
  }
  if (!st.user) {
    if (promoActive()) return `<div class="lab-gate-card"><p class="lab-gate-kicker"><i class="fas fa-gift"></i> Launch offer</p><h2>Free until ${esc(promoLabel())}</h2>
      <p>Every Chess Lab feature is free during our launch. Just sign in with Google to open ${tool}.</p>
      <button type="button" class="lab-btn lab-google" data-act="signin">${googleIcon()}${st.mode === "demo" ? "Sign in (demo)" : "Sign in with Google"}</button>${features}
      <p class="lab-gate-small" data-msg>No payment needed. After the offer, your progress stays saved.</p>
      <p class="lab-gate-academy"><i class="fas fa-graduation-cap"></i> ChessDepth Academy students: after signing in, link your enrollment number to keep the Lab free forever.</p></div>`;
    return `<div class="lab-gate-card"><p class="lab-gate-kicker"><i class="fas fa-lock"></i> Members only</p><h2>Sign in to open ${tool}</h2>
      <p>Sign in with Google to continue. ChessDepth Academy students unlock everything free with their enrollment number.</p>
      <button type="button" class="lab-btn lab-google" data-act="signin">${googleIcon()}${st.mode === "demo" ? "Sign in (demo)" : "Sign in with Google"}</button>
      <p class="lab-gate-small" data-msg></p></div>`;
  }
  const plans = CFG.priceMonth ? `<div class="lab-plans">
      <div class="lab-plan"><p class="lab-plan-name">Monthly</p><p class="lab-plan-price">US$${esc(CFG.priceMonth)}<small>/ month</small></p><p class="lab-plan-note">Cancel any time</p>
        ${planBtn(st, CFG.paymentLink, CFG.joinMonthUrl, "Choose monthly")}</div>
      <div class="lab-plan lab-plan-best"><p class="lab-plan-tag">2 months free</p><p class="lab-plan-name">Yearly</p><p class="lab-plan-price">US$${esc(CFG.priceYear)}<small>/ year</small></p><p class="lab-plan-note">Works out at US$${(CFG.priceYear / 12).toFixed(2)} a month</p>
        ${planBtn(st, CFG.paymentLinkYear, CFG.joinYearUrl, "Choose yearly")}</div></div>` : CFG.price ? `<p class="lab-price">${esc(CFG.price)}</p>` : `<p class="lab-price lab-price-soon">Pricing announced at launch</p>`;
  const price = plans;
  const pay = st.mode === "demo" ? `<button type="button" class="lab-btn" data-act="unlock"><i class="fas fa-unlock"></i>Unlock (demo, no payment)</button>`
    : CFG.priceMonth ? "" : CFG.paymentLink ? `<a class="lab-btn" data-act="pay" href="${esc(CFG.paymentLink)}" target="_blank" rel="noopener noreferrer"><i class="fas fa-crown"></i>Join the Chess Lab</a>`
      : `<a class="lab-btn" data-act="pay" href="${esc(CFG.joinUrl)}" target="_blank" rel="noopener noreferrer"><i class="fab fa-whatsapp"></i>Ask to join on WhatsApp</a>`;
  return `<div class="lab-gate-card lab-gate-upgrade"><p class="lab-gate-kicker"><i class="fas fa-crown"></i> Chess Lab membership</p>
    <h2>Unlock ${tool}</h2><p>Hi ${esc((st.user.name || "there").split(" ")[0])}! The Chess Lab includes:</p>${features}
    ${enrollForm(false)}
    <p class="lab-gate-or">Not an academy student yet? Join the Chess Lab membership:</p>${price}${pay}
    <p class="lab-gate-small">${st.mode === "demo" ? "This is a demo: nothing is charged." : "After you pay, your access is switched on, usually within a few hours. Signed in as " + esc(st.user.email) + "."}</p>
    <button type="button" class="lab-link" data-act="signout">Use a different account</button></div>`;
}
function problemCard(title, text) {
  return `<div class="lab-gate-card"><p class="lab-gate-kicker"><i class="fas fa-wifi"></i> Connection problem</p><h2>${esc(title)}</h2>
        <p>${esc(text)}</p><button type="button" class="lab-btn" data-act="reload"><i class="fas fa-redo"></i>Try again</button></div>`;
}
function googleIcon() {
  return `<svg width="18" height="18" viewBox="0 0 48 48" aria-hidden="true"><path fill="#FFC107" d="M43.6 20.5H42V20H24v8h11.3C33.7 32.7 29.2 36 24 36c-6.6 0-12-5.4-12-12s5.4-12 12-12c3.1 0 5.8 1.2 7.9 3.1l5.7-5.7C34 6.1 29.3 4 24 4 12.9 4 4 12.9 4 24s8.9 20 20 20 20-8.9 20-20c0-1.3-.1-2.4-.4-3.5z"/><path fill="#FF3D00" d="M6.3 14.7l6.6 4.8C14.7 15.1 19 12 24 12c3.1 0 5.8 1.2 7.9 3.1l5.7-5.7C34 6.1 29.3 4 24 4 16.3 4 9.7 8.3 6.3 14.7z"/><path fill="#4CAF50" d="M24 44c5.2 0 9.9-2 13.4-5.2l-6.2-5.2C29.2 35.1 26.7 36 24 36c-5.2 0-9.6-3.3-11.3-7.9l-6.5 5C9.5 39.6 16.2 44 24 44z"/><path fill="#1976D2" d="M43.6 20.5H42V20H24v8h11.3c-.8 2.2-2.2 4.2-4.1 5.6l6.2 5.2C37 39.2 44 34 44 24c0-1.3-.1-2.4-.4-3.5z"/></svg>`;
}

function planBtn(st, link, wa, label) {
  if (st.mode === "demo") return "";
  return link ? `<a class="lab-btn" data-act="pay" href="${esc(link)}" target="_blank" rel="noopener noreferrer"><i class="fas fa-crown"></i>${label}</a>`
    : `<a class="lab-btn" data-act="pay" href="${esc(wa)}" target="_blank" rel="noopener noreferrer"><i class="fab fa-whatsapp"></i>${label}</a>`;
}

// "How it works": three short steps for each tool. Open on the first visit, and always behind the Help button.
const HELP = {
  tactics: ["Look at who is to move. It is written next to the board.", "Drag a piece, or tap it and then tap a square.", "Stuck? Press Hint. Puzzles get easier or harder to match you."],
  originals: ["Pick a set, for example Mate in one.", "Solve the puzzles. Easy ones come first.", "Come back any time. We remember where you stopped."],
  streak: ["Press Start and solve the puzzle.", "Every puzzle is a little harder than the last.", "One wrong move ends the run. Try to beat your best."],
  rush: ["Choose 3 or 5 minutes and press Start.", "Solve as many puzzles as you can.", "Three mistakes end the run. You can try the missed ones again later."],
  openings: ["Pick an opening from the list.", "Learn: play the moves we show you and read why.", "Practice: play the same moves without help."],
  endgames: ["Pick a lesson and read the goal.", "Play against the computer until you win or draw as the goal says.", "Made a mistake? Press Take back and try again."],
  learn: ["Read the short text.", "Make the move on the board, or choose an answer.", "Press Next. You can stop and come back later."],
  coordinates: ["Press Start. You will see a square name, like e4.", "Tap that square on the board.", "Find as many as you can in 30 seconds."],
  play: ["Choose a level and a colour, then press Start.", "Drag a piece, or tap it and then tap a square. You can use Hint and Take back.", "After the game, press Review my game to see your mistakes."],
  board: ["Put the pieces on the board, or paste a position code (FEN).", "Press Analyse & play moves.", "See who is better and the best moves."],
  study: ["Make a new study, or paste a game (PGN).", "Play moves on the board and write notes.", "Share the link with your coach or friends."],
  tournament: ["Add your tournament. Choose your openings for White and Black, then practise them.", "Before a round, get ready for your opponent. After it, write the result and save your game.", "Open the report to practise your own mistakes and see what to work on next."],
  progress: ["Points and days show how much you train.", "Your puzzle rating goes up when you solve harder puzzles.", "Press the report button to share it with a parent or coach."],
};
const helpKey = () => { const k = location.pathname.split("/")[2] || ""; return HELP[k] ? k : null; };
function toggleHelp(open) {
  const box = $("#lab-help"), k = helpKey(); if (!box || !k) return;
  box.classList.toggle("hidden", !open);
  if (open) box.innerHTML = `<div class="cd-wrap"><h2>How it works</h2><ol>${HELP[k].map((t) => `<li>${esc(t)}</li>`).join("")}</ol><button type="button" class="lab-btn" data-act="help-close">Got it</button></div>`;
  const b = $("[data-act=help]"); if (b) b.setAttribute("aria-expanded", String(open));
}
function firstHelp() { const k = helpKey(); if (!k) return; let seen = true; try { seen = !!localStorage.getItem("cd-lab-help-" + k); } catch (e) { /* private window */ } if (!seen) toggleHelp(true); }

function renderBar(st, prog) {
  const bar = $("#lab-bar-status"); if (!bar) return;
  if (st.mode === "demo") $("#lab-demo-banner")?.classList.remove("hidden");
  const offer = $("#lab-offer-banner");
  if (offer) { const on = promoActive() && !st.paid && !st.academy && (!st.user || location.pathname === "/lab/"); offer.classList.toggle("hidden", !on); if (on) offer.innerHTML = `<i class="fas fa-gift"></i> <b>Launch offer:</b> every Chess Lab feature is free until ${esc(promoLabel())}${st.user ? "." : ". Just sign in."}`; }
  const panel = $("#lab-enroll-panel");
  if (panel && (!st.user || st.academy)) { panel.classList.add("hidden"); panel.innerHTML = ""; }
  if (!st.user) { bar.innerHTML = ""; return; }
  if (!st.access || !prog) { bar.innerHTML = `<span class="lab-chip">${esc((st.user.name || "").split(" ")[0])}</span>`; return; }
  const lv = levelFor(prog.points), days = prog.streak.count || 0;
  const nextTxt = lv.next ? `${lv.toNext} points to ${lv.next.name}` : "Top level reached";
  bar.innerHTML = `<div class="lab-me" title="${esc(nextTxt)}">
      <span class="lab-me-piece" aria-hidden="true">${lv.icon}</span>
      <span class="lab-me-lv"><b>${lv.name}</b><span class="lab-me-bar" role="progressbar" aria-label="Progress to the next level" aria-valuenow="${lv.pct}" aria-valuemin="0" aria-valuemax="100"><span style="width:${lv.pct}%"></span></span><small>${esc(nextTxt)}</small></span>
    </div>
    <span class="lab-stat lab-stat-pts" title="Total points"><i class="fas fa-star"></i><b data-points>${prog.points}</b><small>points</small></span>
    <span class="lab-stat lab-stat-fire${days ? "" : " is-cold"}" title="Days in a row"><i class="fas fa-fire"></i><b>${days}</b><small>${days === 1 ? "day" : "days"}</small></span>
    ${helpKey() ? `<button type="button" class="lab-chip lab-chip-help" data-act="help" aria-controls="lab-help" aria-expanded="${!$("#lab-help")?.classList.contains("hidden")}"><i class="fas fa-question-circle"></i>Help</button>` : ""}
    ${st.academy ? `<span class="lab-chip lab-chip-academy" title="Linked to enrollment ${esc(st.enrollment || "")}"><i class="fas fa-graduation-cap"></i>Academy</span>`
      : `<button type="button" class="lab-chip lab-chip-link${helpKey() ? " is-tool" : ""}" data-act="enroll-open"><i class="fas fa-graduation-cap"></i>Academy student?</button>`}`;
}

export function toast(html, kind) {
  let t = $("#lab-toast"); if (!t) { t = document.createElement("div"); t.id = "lab-toast"; t.setAttribute("role", "status"); t.setAttribute("aria-live", "polite"); document.body.appendChild(t); }
  t.className = "lab-toast " + (kind || ""); t.innerHTML = html; t.classList.add("show");
  clearTimeout(t._h); t._h = setTimeout(() => t.classList.remove("show"), 2600);
}

// Start a Lab page. `ready(state, progress)` runs once the visitor has access.
export async function startLabPage({ toolName, ready, publicPage }) {
  const gate = $("#lab-gate"), app = $("#lab-app");
  let st = await initLab(), started = false;
  async function render() {
    let prog = null, failed = false;
    if (st.user && st.access) { try { prog = await loadProgress(); } catch (e) { console.error(e); failed = true; } }
    if (st.user && !st.access && st.accessError) failed = true;
    renderBar(st, prog);
    if (publicPage) { publicPage(st, prog); return; }
    if (st.user && st.access && prog) {
      gate.innerHTML = ""; gate.classList.add("hidden"); app.classList.remove("hidden");
      if (!started) {
        started = true; firstHelp();
        // A tool that cannot load its puzzles or lessons says so, instead of staying half empty.
        Promise.resolve().then(() => ready(st, prog)).catch((e) => { console.error(e); app.classList.add("hidden"); gate.classList.remove("hidden"); gate.innerHTML = problemCard("This page couldn't load fully", "Check your internet connection, then try again. Your progress is safe."); });
      }
    } else {
      app.classList.add("hidden"); gate.classList.remove("hidden");
      gate.innerHTML = failed ? problemCard("We couldn't load your progress", "Your progress is safe. Check your internet connection, then try again.") : gateHTML(st, toolName);
    }
  }
  document.addEventListener("click", async (e) => {
    const b = e.target.closest("[data-act]"); if (!b) return;
    const act = b.dataset.act;
    if (act === "signin") { e.preventDefault(); track("lab_signin_click", { page_path: location.pathname }); try { await signIn(); } catch (err) { const m = $("[data-msg]"); if (m) m.textContent = "Sign-in didn't work. Please try again."; } }
    if (act === "help") { e.preventDefault(); toggleHelp($("#lab-help").classList.contains("hidden")); }
    if (act === "help-close") { e.preventDefault(); toggleHelp(false); try { localStorage.setItem("cd-lab-help-" + helpKey(), "1"); } catch (x) { /* private window */ } }
    if (act === "reload") { e.preventDefault(); location.reload(); }
    if (act === "signout") { e.preventDefault(); await signOut(); }
    if (act === "unlock") { e.preventDefault(); unlockDemo(); }
    if (act === "pay") track("lab_upgrade_click", { page_path: location.pathname, method: CFG.paymentLink ? "payment_link" : "whatsapp" });
    if (act === "exit-demo") { e.preventDefault(); exitDemo(); }
    if (act === "enroll-open") {
      e.preventDefault(); const panel = $("#lab-enroll-panel"); if (!panel) return;
      const open = panel.classList.contains("hidden"); panel.classList.toggle("hidden", !open);
      panel.innerHTML = open ? `<div class="cd-wrap">${enrollForm(true)}</div>` : "";
      if (open) panel.querySelector("input").focus();
    }
  });
  document.addEventListener("submit", async (e) => {
    const f = e.target.closest("[data-enroll]"); if (!f) return;
    e.preventDefault();
    const msg = f.querySelector(".lab-enroll-msg"), btn = f.querySelector("button");
    btn.disabled = true; msg.className = "lab-enroll-msg"; msg.textContent = "Checking…";
    try { const no = await claimEnrollment(f.no.value); msg.classList.add("ok"); msg.textContent = `Linked to ${no}. The Chess Lab is now free for you, forever.`; toast(`<b>🎓 Welcome, academy student!</b> Everything is unlocked.`); }
    catch (err) { msg.classList.add("bad"); msg.textContent = err.message; }
    finally { btn.disabled = false; }
  });
  let warned = false;
  document.addEventListener("cdlab:saved", (e) => {
    if (e.detail.ok) { if (warned) toast("<b>Saved.</b> Your progress is up to date."); warned = false; }
    else if (!warned) { warned = true; toast("<b>Not saved yet.</b> Your progress is kept on this device and we'll keep trying."); }
  });
  document.addEventListener("cdlab:points", (e) => {
    const p = e.detail.progress; renderBar(st, p);
    if (e.detail.levelUp) toast(`<b>${e.detail.levelUp.icon} Level up!</b> You're now a ${e.detail.levelUp.name}.`, "lab-toast-level");
  });
  document.addEventListener("cdlab:badges", (e) => { e.detail.badges.forEach((b, i) => setTimeout(() => toast(`<b><i class="fas ${b.icon}"></i> Badge earned: ${esc(b.name)}</b> ${esc(b.desc)}.`, "lab-toast-level"), 900 * (i + 1))); });
  document.addEventListener("cdlab:plan", () => toast(`<b><i class="fas fa-clipboard-check"></i> Today's training plan is complete!</b> +25 bonus points.`, "lab-toast-level"));
  const uidOf = (x) => (x.user ? x.user.uid : null) + ":" + x.access;
  let lastKey = uidOf(st);
  onChange(async (s) => {
    const k = uidOf(s);
    if (started && k !== lastKey) { location.reload(); return; }   // a different account: start fresh
    lastKey = k; st = s; await render();
  });
  await render();
}
export { esc };

// Phones: the row of tools scrolls sideways, so bring the open one into view.
{ const cur = document.querySelector(".lab-subnav [aria-current]"); if (cur) { const r = cur.parentElement; r.scrollLeft = cur.offsetLeft - r.offsetLeft - (r.clientWidth - cur.offsetWidth) / 2; } }
