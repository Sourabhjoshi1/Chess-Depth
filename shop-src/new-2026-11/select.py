import json,chess,chess.engine,random
cats=json.load(open('cats.json'))
e=chess.engine.SimpleEngine.popen_uci('/usr/games/stockfish'); e.configure({'Threads':2,'Hash':256})
def ok(x,kind):
    b=chess.Board(x['fen']); n=len(b.piece_map())
    if n>26: return None
    r=e.analyse(b,chess.engine.Limit(depth=20),multipv=3)
    best=r[0]['pv'][0].uci()
    if best!=x['move']: return None
    s1=r[0]['score'].relative; s2=r[1]['score'].relative if len(r)>1 else None
    if kind=='mate1':
        if not (s1.is_mate() and s1.mate()==1): return None
        if s2 and s2.is_mate() and s2.mate()==1: return None
    elif kind=='mate2':
        if not (s1.is_mate() and s1.mate()==2): return None
        if s2 and s2.is_mate() and s2.mate()>0: return None
    else:
        if s1.is_mate(): return None
        a=s1.score(); c=s2.score(mate_score=10000) if s2 else -999
        if a<200 or a-c<200 or c>150: return None
        if abs(c)>350: pass
    return {'fen':x['fen'],'move':best,'pv':[m.uci() for m in r[0]['pv'][:5]],'s1':str(s1),'s2':str(s2),'n':n}
out={}
for kind,need in [('mate1',8),('free',8),('fork',6),('mate2',5)]:
    L=cats[kind][:]; random.Random(7).shuffle(L); got=[]
    for x in L:
        y=ok(x,kind)
        if y: got.append(y)
        if len(got)>=need: break
    out[kind]=got; print(kind,len(got))
json.dump(out,open('selected.json','w'),indent=1)
e.quit()
