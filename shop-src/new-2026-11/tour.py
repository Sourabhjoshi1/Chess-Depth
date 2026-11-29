import random, json, sys
N=6
def nb(s):
    r,c=divmod(s,N)
    for dr,dc in [(1,2),(2,1),(-1,2),(-2,1),(1,-2),(2,-1),(-1,-2),(-2,-1)]:
        if 0<=r+dr<N and 0<=c+dc<N: yield (r+dr)*N+c+dc
def warns(start,rng):
    path=[start];seen={start}
    while len(path)<N*N:
        c=[s for s in nb(path[-1]) if s not in seen]
        if not c: return None
        rng.shuffle(c); c.sort(key=lambda s:sum(1 for t in nb(s) if t not in seen))
        path.append(c[0]);seen.add(c[0])
    return path
def count(clues,limit=2):
    # clues: dict number->square
    pos={v:k for k,v in clues.items()}; total=[0]
    first=clues.get(1)
    starts=[first] if first is not None else range(N*N)
    def dfs(path,used):
        if total[0]>=limit: return
        k=len(path)
        if k==N*N: total[0]+=1;return
        nxt=k+1
        for s in nb(path[-1]):
            if s in used: continue
            if s in pos and pos[s]!=nxt: continue
            if nxt in clues and clues[nxt]!=s: continue
            # feasibility: next clue reachable distance check (knight dist bound skip)
            used.add(s);path.append(s);dfs(path,used);path.pop();used.discard(s)
    for st in starts:
        if st in pos and pos[st]!=1: continue
        dfs([st],{st})
    return total[0]
rng=random.Random(int(sys.argv[1]))
while True:
    t=warns(0,rng)
    if t: break
sol={i+1:s for i,s in enumerate(t)}
keys=list(sol); rng.shuffle(keys)
clues=dict(sol)
# remove clues while unique
for k in keys:
    if k in (1,36): continue
    c=dict(clues); del c[k]
    if count(c)==1: clues=c
    if len(clues)<=12: break
print(len(clues), count(clues))
json.dump({'N':N,'sol':t,'clues':clues},open('tour6.json','w'))
