import chess, itertools, collections
def kn(sq):
    f,r=sq%8,sq//8
    for df,dr in [(1,2),(2,1),(-1,2),(-2,1),(1,-2),(2,-1),(-1,-2),(-2,-1)]:
        if 0<=f+df<8 and 0<=r+dr<8: yield (r+dr)*8+f+df
def dist(a):
    d={a:0};q=collections.deque([a])
    while q:
        x=q.popleft()
        for y in kn(x):
            if y not in d: d[y]=d[x]+1;q.append(y)
    return d
A1,B2,H8,D4=chess.A1,chess.B2,chess.H8,chess.D4
print('a1->h8',dist(A1)[H8],'a1->b2',dist(A1)[B2],'h1->a8?',dist(chess.H1)[chess.A8])
print('d4 in exactly 2 moves reachable (distance 2):',sum(1 for v in dist(D4).values() if v==2))
print('max knight distance from a1',max(dist(A1).values()), [chess.square_name(s) for s,v in dist(A1).items() if v==max(dist(A1).values())])
# 8 queens
sols=[]
def place(r,cols):
    if r==8: sols.append(cols[:]);return
    for c in range(8):
        if all(c!=cc and abs(c-cc)!=r-rr for rr,cc in enumerate(cols)): cols.append(c);place(r+1,cols);cols.pop()
place(0,[]); print('8 queens',len(sols))
# find a 3-queen hint with unique completion
import random
random.seed(3)
for s in sols:
    for rows in itertools.combinations(range(8),3):
        cnt=sum(1 for t in sols if all(t[r]==s[r] for r in rows))
        if cnt==1: print('unique with rows',rows,'sol',s); break
    else: continue
    break
# squares/rectangles
print('squares',sum((9-k)**2 for k in range(1,9)),'rects',36*36)
b=chess.Board(); print('first moves',b.legal_moves.count())
n=0
for m in b.legal_moves:
    b.push(m); n+=b.legal_moves.count(); b.pop()
print('positions after 1...: move pairs',n)
for line,tag in [('f3 e5 g4 Qh4#','fool'),('e4 g5 Nc3 f5 Qh5#','w3'),('e3 a5 Qh5 Ra6 Qxa5 h5 h4 Rah6 Qxc7 f6 Qxd7+ Kf7 Qxb7 Qd3 Qxb8 Qh7 Qxc8 Kg6 Qe6','loyd')]:
    b=chess.Board(); [b.push_san(x) for x in line.split()]; print(tag,b.is_checkmate(),b.is_stalemate(),b.fen())
# domination with 5 queens: search
squares=range(64)
def attacks(q):
    bb=chess.Board(None); bb.set_piece_at(q,chess.Piece(chess.QUEEN,True)); return set(bb.attacks(q))|{q}
AT={s:attacks(s) for s in squares}
found=None
random.seed(1)
for combo in itertools.combinations([s for s in squares if 1<=s%8<=6 and 1<=s//8<=6],5):
    cov=set().union(*(AT[s] for s in combo))
    if len(cov)==64: found=combo;break
print('5 queens dominate', [chess.square_name(s) for s in found])
# max kings 16, bishops 14, knights 32 check constructions
def nonatt(pt,sqs):
    for s in sqs:
        bb=chess.Board(None)
        for t in sqs: bb.set_piece_at(t,chess.Piece(pt,True))
        if any(t in bb.attacks(s) for t in sqs if t!=s): return False
    return True
kings=[r*8+f for r in range(0,8,2) for f in range(0,8,2)]
bish=[chess.A1+f for f in range(8)]+[chess.A8+f for f in range(1,7)]
knights=[s for s in squares if (s%8+s//8)%2==0]
print('kings16',nonatt(chess.KING,kings),len(kings),'bishops14',nonatt(chess.BISHOP,bish),len(bish),'knights32',nonatt(chess.KNIGHT,knights),len(knights))
