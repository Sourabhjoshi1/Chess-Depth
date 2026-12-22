# DepthVision v0.9 Knight: wider square classifier with batch norm (folded into the convs on export),
# so the browser runs the same plain conv/ReLU/pool layers as before, just with more channels.
# Usage: python3 train3.py TRAIN1.npz,TRAIN2.npz OUTNAME EPOCHS [W] [init.pt|-]
#   W = width multiplier for channels (1 = 16/32/64/64, 2 = 32/64/128/128)
import sys, json, time, numpy as np, torch, torch.nn as nn, torch.nn.functional as F
torch.set_num_threads(2); torch.manual_seed(0); np.random.seed(0)
NAMES = ['c1w', 'c1b', 'c2w', 'c2b', 'c3w', 'c3b', 'c4w', 'c4b', 'f1w', 'f1b', 'f2w', 'f2b']

class Net(nn.Module):
    def __init__(self, W=2):
        super().__init__()
        a, b, c = 16 * W, 32 * W, 64 * W; self.ch = (a, b, c, c)
        self.c1 = nn.Conv2d(1, a, 3, padding=1, bias=False); self.n1 = nn.BatchNorm2d(a)
        self.c2 = nn.Conv2d(a, b, 3, padding=1, bias=False); self.n2 = nn.BatchNorm2d(b)
        self.c3 = nn.Conv2d(b, c, 3, padding=1, bias=False); self.n3 = nn.BatchNorm2d(c)
        self.c4 = nn.Conv2d(c, c, 3, padding=1, bias=False); self.n4 = nn.BatchNorm2d(c)
        self.f1 = nn.Linear(c * 16, 128); self.f2 = nn.Linear(128, 13); self.drop = nn.Dropout(0.3)
    def forward(self, x):
        x = F.max_pool2d(F.relu(self.n1(self.c1(x))), 2)
        x = F.max_pool2d(F.relu(self.n2(self.c2(x))), 2)
        x = F.relu(self.n3(self.c3(x)))
        x = F.max_pool2d(F.relu(self.n4(self.c4(x))), 2)
        x = self.drop(F.relu(self.f1(x.flatten(1))))
        return self.f2(x)

def fold(conv, bn):
    s = bn.weight / torch.sqrt(bn.running_var + bn.eps)
    return (conv.weight * s[:, None, None, None]).detach(), (bn.bias - bn.running_mean * s).detach()

def export(net, base, version):
    net.eval(); ts = []
    for cv, bn in [(net.c1, net.n1), (net.c2, net.n2), (net.c3, net.n3), (net.c4, net.n4)]: ts += list(fold(cv, bn))
    ts += [net.f1.weight.detach(), net.f1.bias.detach(), net.f2.weight.detach(), net.f2.bias.detach()]
    tensors, parts, off = [], [], 0
    for n, t in zip(NAMES, ts):
        a = t.numpy().astype(np.float16).ravel(); tensors.append(dict(name=n, shape=list(t.shape), offset=off, size=a.size)); parts.append(a); off += a.size
    np.concatenate(parts).tofile(base + '.bin')
    json.dump({"version": version, "input": [32, 32], "channels": list(net.ch), "classes": list('.PNBRQKpnbrqk'), "tensors": tensors}, open(base + '.json', 'w'))

def tnorm(xb):
    xb = xb.float() / 255.0; m = xb.mean((1, 2), keepdim=True); sd = xb.std((1, 2), keepdim=True, unbiased=False) + 0.05
    return ((xb - m) / sd)[:, None]

def evaluate(net, X, Y):
    net.eval(); ok = 0; conf = np.zeros((13, 13), int)
    with torch.no_grad():
        for i in range(0, len(X), 4096):
            p = net(tnorm(torch.from_numpy(X[i:i + 4096]))).argmax(1).numpy()
            np.add.at(conf, (Y[i:i + 4096], p), 1)
    return np.trace(conf) / conf.sum(), conf

if __name__ == '__main__':
    files, out, epochs = sys.argv[1].split(','), sys.argv[2], int(sys.argv[3])
    W = int(sys.argv[4]) if len(sys.argv) > 4 else 2; init = sys.argv[5] if len(sys.argv) > 5 else '-'
    X = np.concatenate([np.load(f)['X'] for f in files]); Y = np.concatenate([np.load(f)['Y'] for f in files])
    vals = {n: (np.load(f)['X'], np.load(f)['Y']) for n, f in [('seen', 'data/val_seen.npz'), ('held', 'data/val_held.npz')]}
    net = Net(W)
    if init != '-': net.load_state_dict(torch.load(init))
    print('train', X.shape, 'params', sum(p.numel() for p in net.parameters()), flush=True)
    lr = 3e-3 if init == '-' else 1e-3
    opt = torch.optim.AdamW(net.parameters(), lr / 3, weight_decay=1e-4)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, lr, total_steps=epochs * (len(X) // 256 + 1))
    w = torch.tensor(1.0 / np.sqrt(np.bincount(Y, minlength=13) + 1), dtype=torch.float32); w = w / w.mean()
    Xt, Yt = torch.from_numpy(X), torch.from_numpy(Y.astype(np.int64)); best = 0
    for ep in range(epochs):
        net.train(); perm = torch.randperm(len(X)); t = time.time(); tot = 0
        for i in range(0, len(X), 256):
            idx = perm[i:i + 256]; xb = tnorm(Xt[idx])
            if np.random.rand() < 0.5: xb = xb + 0.1 * torch.randn_like(xb)
            if np.random.rand() < 0.3:
                dx, dy = np.random.randint(-2, 3, 2); xb = torch.roll(xb, (int(dy), int(dx)), (2, 3))
            loss = F.cross_entropy(net(xb), Yt[idx], weight=w, label_smoothing=0.02)
            opt.zero_grad(); loss.backward(); opt.step(); sched.step(); tot += loss.item() * len(idx)
        accs = {n: evaluate(net, *v)[0] for n, v in vals.items()}
        print(f'epoch {ep + 1} loss {tot / len(X):.4f} ' + ' '.join(f'{n}={a:.4f}' for n, a in accs.items()) + f' ({time.time() - t:.0f}s)', flush=True)
        torch.save(net.state_dict(), out + '.pt'); export(net, out, 'v0.9')
    for n, v in vals.items():
        acc, conf = evaluate(net, *v); print(n, round(acc, 4)); print(conf)
