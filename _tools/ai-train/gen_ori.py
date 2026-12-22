# Training data for DepthVision's orientation reader: the four corner squares of a board (64x64 grey each,
# cropped exactly like the site) -> 0 = no coordinates, 1 = White at the bottom, 2 = Black at the bottom.
# Coordinates are drawn in the styles apps use (chess.com, Lichess and others), with pieces, highlights and textures.
# Usage: python3 gen_ori.py OUT.npz N SEED [held]
import sys, io, os, json, glob, random
import numpy as np, chess, cairosvg
from PIL import Image, ImageDraw, ImageFont
OUT, N, SEED = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); HELDONLY = len(sys.argv) > 4
random.seed(SEED); np.random.seed(SEED)
LILA = '/home/claude/ai/dl/lila/public/piece/'
HELD = ['celtic', 'riohacha', 'fantasy', 'reillycraig', 'mpchess', 'chessnut']
SETS = HELD if HELDONLY else sorted(s for s in os.listdir(LILA) if s not in set(HELD) | {'disguised', 'letter', 'mono', 'monarchy'})
TD = '/home/claude/ai/dl/lila/public/images/board/'
TEX = [TD + f for f in sorted(os.listdir(TD)) if f.endswith(('.jpg', '.png')) and '.thumbnail' not in f and '.orig' not in f and not f.startswith('horsey.')]
FONTS = ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf', '/usr/share/fonts/truetype/freefont/FreeSansBoldOblique.ttf',
         '/usr/share/fonts/truetype/google-fonts/Poppins-MediumItalic.ttf', '/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf',
         '/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf', '/usr/share/fonts/truetype/google-fonts/ofl/firasans/FiraSans-SemiBold.ttf', '/usr/share/fonts/truetype/freefont/FreeMono.ttf']
if HELDONLY: FONTS = ['/usr/share/fonts/truetype/google-fonts/ofl/opensans/OpenSans[wdth,wght].ttf', '/usr/share/texmf/fonts/opentype/public/tex-gyre/texgyreheros-bold.otf']
PAL = [((240, 217, 181), (181, 136, 99)), ((222, 227, 230), (140, 162, 173)), ((238, 238, 210), (118, 150, 86)), ((234, 233, 210), (75, 115, 153)),
       ((240, 241, 240), (196, 216, 228)), ((232, 235, 239), (125, 135, 150)), ((245, 222, 179), (210, 140, 70)), ((235, 209, 166), (165, 117, 81))]
_c = {}
def piece(s, p, px):
    k = (s, p, px)
    if k not in _c:
        if len(_c) > 3000: _c.clear()
        f = LILA + s + '/' + ('w' if p.isupper() else 'b') + p.upper() + '.svg'
        _c[k] = Image.open(io.BytesIO(cairosvg.svg2png(url=f, output_width=px, output_height=px))).convert('RGBA')
    return _c[k]
POS = []
for f in sorted(glob.glob('/home/claude/site/repo/assets/lab/puzzles/shards/r*.json')): POS += [p[1] for p in json.load(open(f))['puzzles']]
def board_str(fen):
    B = chess.Board(fen); return ''.join(('.' if p is None else p.symbol()) for p in (B.piece_at(chess.square(c, 7 - r)) for r in range(8) for c in range(8)))

def board(b, S, wb, style):
    sq = S / 8
    if random.random() < 0.3:
        img = Image.open(random.choice(TEX)).convert('RGB').resize((S, S), Image.BILINEAR); a = np.asarray(img, np.float32)
        lt = tuple(int(v) for v in a[:int(sq), :int(sq)].reshape(-1, 3).mean(0)); dk = tuple(int(v) for v in a[:int(sq), int(sq):int(2 * sq)].reshape(-1, 3).mean(0))
    else:
        if random.random() < 0.7: lt, dk = random.choice(PAL)
        else: lt = tuple(random.randint(150, 255) for _ in range(3)); dk = tuple(max(0, v - random.randint(40, 130)) for v in lt)
        img = Image.new('RGB', (S, S), lt); d0 = ImageDraw.Draw(img)
        for r in range(8):
            for c in range(8):
                if (r + c) % 2: d0.rectangle([round(c * sq), round(r * sq), round((c + 1) * sq) - 1, round((r + 1) * sq) - 1], fill=dk)
    d = ImageDraw.Draw(img)
    for _ in range(random.choice([0, 1, 2])):
        r, c = random.randrange(8), random.randrange(8); hc = random.choice([(205, 210, 106), (247, 247, 105), (170, 162, 58)]); base = lt if (r + c) % 2 == 0 else dk
        d.rectangle([round(c * sq), round(r * sq), round((c + 1) * sq) - 1, round((r + 1) * sq) - 1], fill=tuple(int(base[k] * .5 + hc[k] * .5) for k in range(3)))
    if style:
        f = ImageFont.truetype(random.choice(FONTS), max(6, int(sq * random.uniform(0.14, 0.26))))
        files = 'abcdefgh' if wb else 'hgfedcba'; ranks = [str(8 - r) if wb else str(r + 1) for r in range(8)]
        fixed = random.random() < 0.25; fc = random.choice([(255, 255, 255), (30, 30, 30), (120, 120, 120)])
        col = lambda light: fc if fixed else (dk if light else lt)
        m = max(1, int(sq * random.uniform(0.02, 0.07)))
        for c in range(8):   # file letters along the bottom row
            light = (7 + c) % 2 == 0; x0, x1, y1 = c * sq, (c + 1) * sq, S
            if style == 1: d.text((x1 - m, y1 - m), files[c], font=f, anchor='rd', fill=col(light))
            elif style == 2: d.text((x0 + m, y1 - m), files[c], font=f, anchor='ld', fill=col(light))
            else: d.text(((x0 + x1) / 2, y1 - m), files[c], font=f, anchor='md', fill=col(light))
        for r in range(8):   # rank numbers along the left or right column
            if style == 2: light = (r + 7) % 2 == 0; d.text((S - m, r * sq + m), ranks[r], font=f, anchor='rt', fill=col(light))
            elif style == 1: light = r % 2 == 0; d.text((m, r * sq + m), ranks[r], font=f, anchor='lt', fill=col(light))
            else: light = r % 2 == 0; d.text((m, (r + 0.5) * sq), ranks[r], font=f, anchor='lm', fill=col(light))
    img = img.convert('RGBA'); shown = b if wb else b[::-1]; sc = random.uniform(0.82, 1.0)
    for i, p in enumerate(shown):
        if p == '.': continue
        r, c = divmod(i, 8); ps = int(sq * sc); img.alpha_composite(piece(random.choice(SETS) if False else PSET, p, ps), (int(c * sq + (sq - ps) / 2), int(r * sq + (sq - ps) / 2)))
    img = img.convert('RGB')
    if random.random() < 0.3:
        bio = io.BytesIO(); img.save(bio, 'JPEG', quality=random.randint(45, 90)); img = Image.open(bio).convert('RGB')
    return img

def corners(img, S):
    sq = S / 8; j, k = random.uniform(-.06, .06) * sq, random.uniform(-.06, .06) * sq; s = S * random.uniform(0.97, 1.03)
    m = int(S * .15) + 2; pg = Image.new('RGB', (S + 2 * m, S + 2 * m), (136, 136, 136)); pg.paste(img, (m, m))
    bx, by = m + j - (s - S) / 2, m + k - (s - S) / 2
    a = np.asarray(pg.resize((512, 512), Image.BOX, box=(bx, by, bx + s, by + s)).convert('L'), np.uint8)
    sqs = a.reshape(8, 64, 8, 64).transpose(0, 2, 1, 3)   # v0.9: full 64x64 squares, so small coordinate labels stay readable
    return np.stack([sqs[0, 0], sqs[0, 7], sqs[7, 0], sqs[7, 7]])   # top-left, top-right, bottom-left, bottom-right

X, Y = [], []
for n in range(N):
    b = board_str(POS[(SEED * 104729 + n * 7) % len(POS)]); wb = random.random() < 0.5; style = random.choice([0, 1, 1, 2, 2, 3])
    PSET = random.choice(SETS); S = 8 * random.randint(24, 80)
    X.append(corners(board(b, S, wb, style), S)); Y.append(0 if style == 0 else (1 if wb else 2))
X = np.stack(X); Y = np.array(Y, np.uint8); np.savez_compressed(OUT, X=X, Y=Y); print(OUT, X.shape, np.bincount(Y))
