# Harder screen test for DepthVision: boards as they look in real screenshots. Board textures, last-move
# highlights, coordinates, arrows, circles, move dots, check glow, sometimes Black at the bottom, app clutter
# around the board, phone-style downscaling and JPEG. Writes OUT/<name>.png|jpg and OUT/cases.json
# [{img, x, y, size, board, set, wb}] where board is always from White's side (as the bench expects).
# Usage: python3 gen_test_rich.py OUT N SEED [held]
import sys, os, io, json, glob, random
import numpy as np, chess, cairosvg
from PIL import Image, ImageDraw, ImageFont

OUT, N, SEED = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); HELDONLY = len(sys.argv) > 4
random.seed(SEED); np.random.seed(SEED); os.makedirs(OUT, exist_ok=True)
LILA = '/home/claude/ai/dl/lila/public/piece/'
HELD = ['celtic', 'riohacha', 'fantasy', 'reillycraig', 'mpchess', 'chessnut']
SKIP = {'disguised', 'letter', 'mono', 'monarchy'}
SETS = HELD if HELDONLY else sorted(s for s in os.listdir(LILA) if s not in set(HELD) | SKIP)
TD = '/home/claude/ai/dl/lila/public/images/board/'
TEX = [TD + f for f in sorted(os.listdir(TD)) if f.endswith(('.jpg', '.png')) and '.thumbnail' not in f and '.orig' not in f and not f.startswith('horsey.')]
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
PAL = [((240, 217, 181), (181, 136, 99)), ((222, 227, 230), (140, 162, 173)), ((238, 238, 210), (118, 150, 86)), ((234, 233, 210), (75, 115, 153)),
       ((240, 241, 240), (196, 216, 228)), ((232, 235, 239), (125, 135, 150)), ((245, 222, 179), (210, 140, 70)), ((235, 209, 166), (165, 117, 81)),
       ((112, 102, 119), (204, 183, 174)), ((200, 200, 200), (100, 100, 100))]
ACOL = [(21, 120, 27), (136, 32, 32), (0, 48, 136), (230, 143, 0), (255, 170, 0)]
_c = {}
def piece(s, p, px):
    k = (s, p, px)
    if k not in _c:
        f = LILA + s + '/' + ('w' if p.isupper() else 'b') + p.upper() + '.svg'
        _c[k] = Image.open(io.BytesIO(cairosvg.svg2png(url=f, output_width=px, output_height=px))).convert('RGBA')
    return _c[k]
POS = []
for f in sorted(glob.glob('/home/claude/site/repo/assets/lab/puzzles/shards/r*.json')): POS += [p[1] for p in json.load(open(f))['puzzles']]
random.shuffle(POS)
def board_str(fen):
    B = chess.Board(fen); return ''.join(('.' if p is None else p.symbol()) for p in (B.piece_at(chess.square(c, 7 - r)) for r in range(8) for c in range(8)))

def draw(b, S, pset, wb):
    sq = S / 8; shown = b if wb else b[::-1]
    if random.random() < 0.35:
        img = Image.open(random.choice(TEX)).convert('RGB').resize((S, S), Image.BILINEAR); a = np.asarray(img, np.float32)
        lt = tuple(int(v) for v in a[:int(sq), :int(sq)].reshape(-1, 3).mean(0)); dk = tuple(int(v) for v in a[:int(sq), int(sq):int(2 * sq)].reshape(-1, 3).mean(0))
    else:
        lt, dk = random.choice(PAL); img = Image.new('RGB', (S, S), lt); d0 = ImageDraw.Draw(img)
        for r in range(8):
            for c in range(8):
                if (r + c) % 2: d0.rectangle([round(c * sq), round(r * sq), round((c + 1) * sq) - 1, round((r + 1) * sq) - 1], fill=dk)
    d = ImageDraw.Draw(img)
    if random.random() < 0.8:   # last move
        hc = random.choice([(205, 210, 106), (247, 247, 105), (170, 162, 58), (155, 199, 0)])
        for _ in range(2):
            r, c = random.randrange(8), random.randrange(8); base = lt if (r + c) % 2 == 0 else dk; al = random.uniform(0.4, 0.7)
            d.rectangle([round(c * sq), round(r * sq), round((c + 1) * sq) - 1, round((r + 1) * sq) - 1], fill=tuple(int(base[k] * (1 - al) + hc[k] * al) for k in range(3)))
    if random.random() < 0.7:   # coordinates, in the right order for the side at the bottom
        f = ImageFont.truetype(FONT, max(6, int(sq * random.uniform(0.15, 0.22))))
        files = 'abcdefgh' if wb else 'hgfedcba'
        for c in range(8): d.text((round((c + 1) * sq) - 2, S - 2), files[c], font=f, anchor='rd', fill=lt if c % 2 == 0 else dk)
        for r in range(8): d.text((2, round(r * sq) + 1), str(8 - r if wb else r + 1), font=f, anchor='lt', fill=dk if r % 2 == 0 else lt)
    img = img.convert('RGBA')
    if random.random() < 0.15:
        ks = [i for i, p in enumerate(shown) if p in 'Kk']; r, c = divmod(random.choice(ks), 8)
        gl = Image.new('RGBA', (int(sq), int(sq)), (0, 0, 0, 0)); gd = ImageDraw.Draw(gl)
        for t in range(10, 0, -1): gd.ellipse([sq / 2 - t * sq / 20, sq / 2 - t * sq / 20, sq / 2 + t * sq / 20, sq / 2 + t * sq / 20], fill=(255, 0, 0, int(25 * (11 - t))))
        img.alpha_composite(gl, (int(c * sq), int(r * sq)))
    sc = random.uniform(0.85, 1.0)
    for i, p in enumerate(shown):
        if p == '.': continue
        r, c = divmod(i, 8); ps = int(sq * sc); img.alpha_composite(piece(pset, p, ps), (int(c * sq + (sq - ps) / 2), int(r * sq + (sq - ps) / 2)))
    if random.random() < 0.4:
        ov = Image.new('RGBA', img.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov); cen = lambda i: ((i % 8 + .5) * sq, (i // 8 + .5) * sq)
        for _ in range(random.choice([1, 1, 2])):
            a, z = random.sample(range(64), 2); (x0, y0), (x1, y1) = cen(a), cen(z); col = random.choice(ACOL) + (160,)
            L = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** .5; ux, uy = (x1 - x0) / L, (y1 - y0) / L; bx, by = x1 - ux * sq * .42, y1 - uy * sq * .42
            od.line([(x0, y0), (bx, by)], fill=col, width=max(2, int(sq * .17))); od.polygon([(x1, y1), (bx - uy * sq * .3, by + ux * sq * .3), (bx + uy * sq * .3, by - ux * sq * .3)], fill=col)
        if random.random() < 0.5:
            for i in random.sample(range(64), random.randint(2, 8)):
                x, y = cen(i)
                if shown[i] == '.': od.ellipse([x - sq * .16, y - sq * .16, x + sq * .16, y + sq * .16], fill=(20, 85, 30, 90))
        img = Image.alpha_composite(img, ov)
    return img.convert('RGB')

cases = []
for k in range(N):
    b = board_str(POS[k]); wb = random.random() > 0.35; S = 8 * random.randint(30, 90); pset = SETS[k % len(SETS)]
    img = draw(b, S, pset, wb)
    W, H = S + random.randint(0, 500), S + random.randint(0, 400); x, y = random.randint(0, W - S), random.randint(0, H - S)
    bg = random.choice([(255, 255, 255), (38, 36, 33), (22, 21, 18), (245, 245, 245), (49, 46, 43)])
    page = Image.new('RGB', (W, H), bg); pd = ImageDraw.Draw(page)
    for _ in range(random.randint(0, 6)):   # app clutter: panels and text bars around the board
        a0, b0 = random.randint(0, W), random.randint(0, H); pd.rectangle([a0, b0, a0 + random.randint(20, 200), b0 + random.randint(6, 40)], fill=tuple(random.randint(0, 255) for _ in range(3)))
    page.paste(img, (x, y))
    if random.random() < 0.5:   # phone screenshot, downscaled
        f = random.uniform(0.45, 0.9); page = page.resize((int(W * f), int(H * f)), Image.BILINEAR); x, y, S = x * f, y * f, S * f
    name = f'r{k:03d}.' + ('jpg' if random.random() < 0.4 else 'png')
    if name.endswith('jpg'): page.save(f'{OUT}/{name}', quality=random.randint(55, 90))
    else: page.save(f'{OUT}/{name}')
    cases.append(dict(img=name, x=x, y=y, size=S, board=b, set=pset, wb=wb))
json.dump(cases, open(f'{OUT}/cases.json', 'w'))
print(OUT, len(cases), 'black at bottom:', sum(not c['wb'] for c in cases))
