// ChessDepth Originals: the puzzle file and the collections shown on /lab/originals/ and in the Tactics trainer.
const has = (...t) => (p) => t.some((x) => p.themes.includes(x));
// key: [name, icon, one line, which puzzles belong to it]
export const COLLECTIONS = {
  games: ["Missed in the game", "fa-search", "Full positions where one natural move went wrong. Find the punishment.", (p) => p.id.startsWith("cdg-")],
  mate1: ["Mate in one", "fa-crown", "Spot the finish at a glance.", has("mateIn1")],
  mate2: ["Mate in two and three", "fa-chess-king", "See the whole mating line before you move.", has("mateIn2", "mateIn3")],
  forks: ["Forks", "fa-code-branch", "One move, two targets.", has("fork")],
  lines: ["Pins and skewers", "fa-arrows-alt-h", "Use the pieces that stand on one line.", has("pin", "skewer")],
  discovered: ["Discovered attacks", "fa-unlock-alt", "Move one piece to open the line for another.", has("discoveredAttack", "doubleCheck")],
  sacrifice: ["Sacrifices", "fa-gift", "Give something up to get more back.", has("sacrifice")],
  quiet: ["Quiet moves", "fa-feather-alt", "The strongest move is not a check or a capture.", has("quietMove")],
  endgames: ["Endgames and promotion", "fa-chess-pawn", "Win with rooks, pawns and a new queen.", has("promotion", "rookEndgame", "pawnEndgame")],
  hard: ["The hard ones", "fa-mountain", "Rated 1700 and above. Take your time.", (p) => p.rating >= 1700],
};
let cache = null;
export function loadOriginals() {
  if (!cache) cache = fetch("/assets/lab/originals.json").then((r) => { if (!r.ok) throw new Error("originals " + r.status); return r.json(); })
    .then((d) => d.puzzles.map(([id, fen, moves, rating, themes, title]) => ({ id, fen, moves: moves.split(" "), rating, themes: themes.split(" "), title, opponentFirst: false })))
    .catch((e) => { cache = null; throw e; });
  return cache;
}
export const inCollection = (all, key) => (COLLECTIONS[key] ? all.filter(COLLECTIONS[key][3]).sort((a, b) => a.rating - b.rating) : all);
