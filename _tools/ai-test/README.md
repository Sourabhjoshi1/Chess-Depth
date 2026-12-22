# DepthVision test kit

Offline copy of the browser pipeline (`sim.mjs`, follows assets/js/ai/app.js) and benchmarks.

    npm i pngjs jpeg-js                       # in this folder, with "type": "module" in package.json
    node real.mjs [detect.js]                 # the real images (site examples + uploads) with known answers
    python3 gen_test.py book btest 60 7       # needs lila/public/piece (git sparse checkout) and the puzzle shards
    python3 gen_test.py screen stest 60 8
    node bench.mjs ../btest [detect.js|-] [guard|-] tag [fine]

v0.5 results (60 boards each): book diagrams 33 perfect (v0.4: 31), board found correctly 47 (45);
screen boards 48 perfect (48), 99.2% of squares (98.6%); all six real test images perfect.

v0.9 Knight (22 Dec 2026). New tests: `gen_test_rich.py OUT N SEED [held]` (real-looking screenshots: textures, highlights,
coordinates, arrows, move dots, check glow, Black at the bottom, app clutter, phone downscaling, JPEG) and
`gen_multi.py OUT N SEED` + `node multi.mjs DIR SITE` (pages with 2 to 6 book diagrams). bench.mjs now also counts
wbOk (side at the bottom read correctly). Perfect boards, v0.8 Pawn -> v0.9 Knight:

    book 49 -> 54 / 60      screen 56 -> 60 / 60     held book 46 -> 46 / 60     held screen 46 -> 51 / 60
    kaggle-style 58 -> 64 / 100                      rich 57 -> 70 / 80           held rich 39 -> 44 / 60
    total 351 -> 389 / 480; orientation on rich screenshots 75 -> 78 / 80; all six real test images perfect.
    Several diagrams per page (20 pages, 82 diagrams): 77 found.

Training (ai-train): gen_train.py (now with arrows, circles, move dots, check glow and board textures, TEXP=0.3),
train2.py ... model2.bin to fine-tune (model3 = 5 epochs on 480k squares), gen_ori.py + train_ori.py for the
coordinate reader (orient.bin, 4 corner squares at 64x64), train3.py for a wider batch-norm network (not used yet).
