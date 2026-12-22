// node multi.mjs DIR SITE -> how many diagrams findBoards finds on pages with several diagrams
import fs from 'fs'; import { decodeImage } from './sim.mjs'; import { pathToFileURL } from 'url';
const [dir, site] = process.argv.slice(2);
const det = await import(pathToFileURL(site + '/assets/js/ai/detect.js').href);
const cases = JSON.parse(fs.readFileSync(dir + '/cases.json')); let tot = 0, hit = 0, extra = 0, pages = 0;
for (const c of cases) {
  const im = decodeImage(dir + '/' + c.img), sc = Math.min(1, 900 / Math.max(im.w, im.h));
  // nearest-neighbour downscale is enough to test detection
  const cw = Math.round(im.w * sc), ch = Math.round(im.h * sc), g = new Float32Array(cw * ch);
  for (let y = 0; y < ch; y++) for (let x = 0; x < cw; x++) { const i = (Math.min(im.h - 1, Math.floor(y / sc)) * im.w + Math.min(im.w - 1, Math.floor(x / sc))) * 3; g[y * cw + x] = 0.299 * im.rgb[i] + 0.587 * im.rgb[i + 1] + 0.114 * im.rgb[i + 2]; }
  const found = det.findBoards(g, cw, ch).map((f) => ({ x: f.x / sc, y: f.y / sc, size: f.size / sc }));
  let h = 0; for (const b of c.boards) if (found.some((f) => Math.max(Math.abs(f.x - b.x), Math.abs(f.y - b.y), Math.abs(f.size - b.size)) < 0.3 * b.size / 8)) h++;
  tot += c.boards.length; hit += h; extra += Math.max(0, found.length - h); if (h === c.boards.length && found.length === h) pages++;
}
console.log(JSON.stringify({ pages: cases.length, allFound: pages, boards: tot, found: hit, extra }));
