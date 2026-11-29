// ChessDepth Chess Lab - achievements (badges). Each one is earned once and stored in progress.badges { id: timestamp }.
const solvedCount = (p) => (p.puzzle && p.puzzle.solved) || 0;
const egPositions = (p) => Object.values(p.endgames || {}).reduce((n, r) => n + Object.values(r.stars || {}).filter(Boolean).length, 0);
const openingsMastered = (p) => Object.values(p.openings || {}).filter((r) => r && (r.whole >= 1 || r.perfect >= 2)).length;
const coordsBest = (p) => Math.max(0, ...Object.values((p.coords || {}).best || {}).map(Number).filter((x) => !isNaN(x)));
const play = (p) => p.play || {};
const bestBeaten = (p) => Math.max(0, ...Object.entries(play(p).byLevel || {}).filter(([, r]) => r.w > 0).map(([lv]) => Number(lv)));
const plansDone = (p) => Object.keys(p.plans || {}).length;

export const BADGES = [
  { id: "first-points", icon: "fa-seedling", name: "First steps", desc: "Earn your first points", test: (p) => p.points > 0 },
  { id: "puzzles-10", icon: "fa-puzzle-piece", name: "Puzzle solver", desc: "Solve 10 puzzles", test: (p) => solvedCount(p) >= 10 },
  { id: "puzzles-100", icon: "fa-puzzle-piece", name: "Puzzle hunter", desc: "Solve 100 puzzles", test: (p) => solvedCount(p) >= 100 },
  { id: "puzzles-500", icon: "fa-crown", name: "Puzzle master", desc: "Solve 500 puzzles", test: (p) => solvedCount(p) >= 500 },
  { id: "clean-5", icon: "fa-bullseye", name: "Sharp eye", desc: "Solve 5 puzzles in a row without a mistake", test: (p) => (p.puzzle.bestRun || 0) >= 5 },
  { id: "clean-15", icon: "fa-bullseye", name: "Laser focus", desc: "Solve 15 puzzles in a row without a mistake", test: (p) => (p.puzzle.bestRun || 0) >= 15 },
  { id: "rating-1500", icon: "fa-chart-line", name: "Rising star", desc: "Reach a puzzle rating of 1500", test: (p) => (p.puzzle.rating || 0) >= 1500 },
  { id: "rating-2000", icon: "fa-star", name: "Tactician", desc: "Reach a puzzle rating of 2000", test: (p) => (p.puzzle.rating || 0) >= 2000 },
  { id: "streak-3", icon: "fa-fire", name: "On a roll", desc: "Train 3 days in a row", test: (p) => (p.streak.best || 0) >= 3 },
  { id: "streak-7", icon: "fa-fire", name: "Week warrior", desc: "Train 7 days in a row", test: (p) => (p.streak.best || 0) >= 7 },
  { id: "streak-30", icon: "fa-fire-alt", name: "Unstoppable", desc: "Train 30 days in a row", test: (p) => (p.streak.best || 0) >= 30 },
  { id: "plan-1", icon: "fa-clipboard-check", name: "Plan done", desc: "Finish a daily training plan", test: (p) => plansDone(p) >= 1 },
  { id: "plan-10", icon: "fa-clipboard-check", name: "Creature of habit", desc: "Finish 10 daily training plans", test: (p) => plansDone(p) >= 10 },
  { id: "dive-10", icon: "fa-fire-alt", name: "Deep diver", desc: "Reach 10 in Depth Dive", test: (p) => (p.pstreak.best || 0) >= 10 },
  { id: "dive-25", icon: "fa-water", name: "Abyss explorer", desc: "Reach 25 in Depth Dive", test: (p) => (p.pstreak.best || 0) >= 25 },
  { id: "sprint-15", icon: "fa-stopwatch", name: "Speedster", desc: "Solve 15 in a 3-minute Depth Sprint", test: (p) => (p.rush.best3 || 0) >= 15 },
  { id: "coords-20", icon: "fa-th", name: "Board vision", desc: "Score 20 in a Coordinates drill", test: (p) => coordsBest(p) >= 20 },
  { id: "game-1", icon: "fa-chess", name: "First game", desc: "Finish a game against the computer", test: (p) => (play(p).games || 0) >= 1 },
  { id: "win-1", icon: "fa-trophy", name: "First win", desc: "Beat the computer", test: (p) => (play(p).w || 0) >= 1 },
  { id: "win-l4", icon: "fa-trophy", name: "Club challenger", desc: "Beat the computer at level 4 or higher", test: (p) => bestBeaten(p) >= 4 },
  { id: "win-l6", icon: "fa-medal", name: "Expert slayer", desc: "Beat the computer at level 6 or higher", test: (p) => bestBeaten(p) >= 6 },
  { id: "eg-5", icon: "fa-chess-king", name: "Endgame apprentice", desc: "Complete 5 endgame positions", test: (p) => egPositions(p) >= 5 },
  { id: "eg-all", icon: "fa-chess-king", name: "Endgame expert", desc: "Complete all 22 endgame positions", test: (p) => egPositions(p) >= 22 },
  { id: "open-1", icon: "fa-book-open", name: "Opening scholar", desc: "Master an opening course", test: (p) => openingsMastered(p) >= 1 },
  { id: "open-5", icon: "fa-book", name: "Repertoire builder", desc: "Master 5 opening courses", test: (p) => openingsMastered(p) >= 5 },
  { id: "level-bishop", icon: "fa-chess-bishop", name: "Bishop level", desc: "Reach 600 points", test: (p) => p.points >= 600 },
  { id: "level-rook", icon: "fa-chess-rook", name: "Rook level", desc: "Reach 1,200 points", test: (p) => p.points >= 1200 },
  { id: "level-queen", icon: "fa-chess-queen", name: "Queen level", desc: "Reach 2,500 points", test: (p) => p.points >= 2500 },
];

// Adds any newly earned badges to p.badges and returns them.
export function checkBadges(p) {
  p.badges = p.badges || {}; const fresh = [];
  for (const b of BADGES) {
    if (p.badges[b.id]) continue;
    let ok = false; try { ok = b.test(p); } catch (e) { ok = false; }
    if (ok) { p.badges[b.id] = Date.now(); fresh.push(b); }
  }
  return fresh;
}
