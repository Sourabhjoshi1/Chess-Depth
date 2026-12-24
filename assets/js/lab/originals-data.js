// ChessDepth Originals: the puzzle file and the collections shown on /lab/originals/ and in the Tactics trainer.
const has = (...t) => (p) => t.some((x) => p.themes.includes(x));
// key: [name, icon, one line, which puzzles belong to it]
export const COLLECTIONS = {
  games: ["Missed in the game", "fa-search", "Your opponent just made a mistake. Find the winning move.", (p) => p.id.startsWith("cdg-")],
  mate1: ["Mate in one", "fa-crown", "Find the move that ends the game.", has("mateIn1")],
  mate2: ["Mate in two and three", "fa-chess-king", "Checkmate in two or three moves.", has("mateIn2", "mateIn3")],
  forks: ["Forks", "fa-code-branch", "Attack two pieces with one move.", has("fork")],
  lines: ["Pins and skewers", "fa-arrows-alt-h", "Attack two pieces standing in a line.", has("pin", "skewer")],
  discovered: ["Discovered attacks", "fa-unlock-alt", "Move one piece so the piece behind it attacks.", has("discoveredAttack", "doubleCheck")],
  sacrifice: ["Sacrifices", "fa-gift", "Give up a piece to win something bigger.", has("sacrifice")],
  quiet: ["Quiet moves", "fa-feather-alt", "The best move is not a check or a capture.", has("quietMove")],
  endgames: ["Endgames and promotion", "fa-chess-pawn", "Win with few pieces left, or get a new queen.", has("promotion", "rookEndgame", "pawnEndgame")],
  hard: ["The hard ones", "fa-mountain", "For strong players. Take your time.", (p) => p.rating >= 1700],
};
let cache = null;
export function loadOriginals() {
  if (!cache) cache = fetch("/assets/lab/originals.json").then((r) => { if (!r.ok) throw new Error("originals " + r.status); return r.json(); })
    .then((d) => d.puzzles.map(([id, fen, moves, rating, themes, title]) => ({ id, fen, moves: moves.split(" "), rating, themes: themes.split(" "), title, opponentFirst: false })))
    .catch((e) => { cache = null; throw e; });
  return cache;
}
export const inCollection = (all, key) => (COLLECTIONS[key] ? all.filter(COLLECTIONS[key][3]).sort((a, b) => a.rating - b.rating) : all);
