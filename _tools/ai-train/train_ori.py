# DepthVision orientation reader: 4 corner squares (4 x 64x64 grey) -> none / White at the bottom / Black at the bottom.
# Exports float16 weights in the site's format (orient.bin + orient.json).
# Usage: python3 train_ori.py data/ori_tr.npz OUT EPOCHS
import sys, json, time, numpy as np, torch, torch.nn as nn, torch.nn.functional as F
torch.set_num_threads(2); torch.manual_seed(0); np.random.seed(0)

class Ori(nn.Module):
    def __init__(self):
        super().__init__()
        self.c1 = nn.Conv2d(4, 16, 3, padding=1); self.c2 = nn.Conv2d(16, 32, 3, padding=1); self.c3 = nn.Conv2d(32, 32, 3, padding=1)
        self.c4 = nn.Conv2d(32, 32, 3, padding=1); self.f1 = nn.Linear(32 * 4 * 4, 64); self.f2 = nn.Linear(64, 3)
    def forward(self, x):
        x = F.max_pool2d(F.relu(self.c1(x)), 2); x = F.max_pool2d(F.relu(self.c2(x)), 2); x = F.max_pool2d(F.relu(self.c3(x)), 2); x = F.max_pool2d(F.relu(self.c4(x)), 2)
        return self.f2(F.relu(self.f1(x.flatten(1))))

def prep(X):   # same per-square normalisation as the piece network
    X = torch.from_numpy(X).float() / 255.0; m = X.mean((2, 3), keepdim=True); s = X.std((2, 3), keepdim=True, unbiased=False) + 0.05
    return (X - m) / s

def acc(net, X, Y):
    net.eval()
    with torch.no_grad(): p = np.concatenate([net(prep(X[i:i + 500])).argmax(1).numpy() for i in range(0, len(X), 500)])
    conf = np.zeros((3, 3), int); np.add.at(conf, (Y, p), 1); return np.trace(conf) / conf.sum(), conf

if __name__ == '__main__':
    X = np.concatenate([np.load(f)['X'] for f in sys.argv[1].split(',')]); Y = np.concatenate([np.load(f)['Y'] for f in sys.argv[1].split(',')]).astype(np.int64); out, epochs = sys.argv[2], int(sys.argv[3])
    vals = {n: (np.load(f)['X'], np.load(f)['Y']) for n, f in [('val', 'data/ori_val.npz'), ('held', 'data/ori_held.npz')]}
    net = Ori(); opt = torch.optim.AdamW(net.parameters(), 1e-3, weight_decay=1e-4)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, 3e-3, total_steps=epochs * (len(X) // 128 + 1))
    Yt = torch.from_numpy(Y)
    for ep in range(epochs):
        net.train(); perm = torch.randperm(len(X)); t = time.time()
        for i in range(0, len(X), 128):
            idx = perm[i:i + 128]; xb = prep(X[idx.numpy()])
            if np.random.rand() < 0.5: xb = xb + 0.1 * torch.randn_like(xb)
            if np.random.rand() < 0.3:
                dx, dy = np.random.randint(-2, 3, 2); xb = torch.roll(xb, (int(dy), int(dx)), (2, 3))
            loss = F.cross_entropy(net(xb), Yt[idx], label_smoothing=0.05); opt.zero_grad(); loss.backward(); opt.step(); sched.step()
        print(f'epoch {ep + 1} ' + ' '.join(f'{n}={acc(net, *v)[0]:.4f}' for n, v in vals.items()) + f' ({time.time() - t:.0f}s)', flush=True)
    for n, v in vals.items(): a, c = acc(net, *v); print(n, round(a, 4)); print(c)
    names = ['c1w', 'c1b', 'c2w', 'c2b', 'c3w', 'c3b', 'c4w', 'c4b', 'f1w', 'f1b', 'f2w', 'f2b']; sd = net.state_dict(); tensors, parts, off = [], [], 0
    for n, k in zip(names, ['c1.weight', 'c1.bias', 'c2.weight', 'c2.bias', 'c3.weight', 'c3.bias', 'c4.weight', 'c4.bias', 'f1.weight', 'f1.bias', 'f2.weight', 'f2.bias']):
        a = sd[k].numpy().astype(np.float16).ravel(); tensors.append(dict(name=n, shape=list(sd[k].shape), offset=off, size=a.size)); parts.append(a); off += a.size
    np.concatenate(parts).tofile(out + '.bin')
    json.dump({"version": "v0.9", "input": [4, 64, 64], "classes": ["none", "white-bottom", "black-bottom"], "tensors": tensors}, open(out + '.json', 'w'))
