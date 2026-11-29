# Mine kid-friendly puzzles from low-strength Stockfish self-play.
import chess, chess.engine, random, json, sys
random.seed(int(sys.argv[1])); N=int(sys.argv[2])
eng=chess.engine.SimpleEngine.popen_uci('/usr/games/stockfish'); eng.configure({'Threads':1,'Hash':32,'UCI_LimitStrength':True,'UCI_Elo':1350})
ana=chess.engine.SimpleEngine.popen_uci('/usr/games/stockfish'); ana.configure({'Threads':1,'Hash':64})
V={1:1,2:3,3:3,4:5,5:9,6:0}
def mat(b,c): return sum(V[p.piece_type] for p in b.piece_map().values() if p.color==c)
out=[]
for g in range(N):
    b=chess.Board()
    for _ in range(random.randint(2,6)):
        b.push(random.choice(list(b.legal_moves)))
        if b.is_game_over(): break
    while not b.is_game_over() and b.ply()<140:
        if b.ply()>=12 and len(b.piece_map())>=10:
            r=ana.analyse(b,chess.engine.Limit(depth=12),multipv=2)
            s1=r[0]['score'].relative; s2=r[1]['score'].relative if len(r)>1 else None
            m=r[0]['pv'][0]
            if s1.is_mate() and s1.mate() in (1,2) and (s2 is None or not (s2.is_mate() and s2.mate()>0)):
                out.append({'fen':b.fen(),'move':m.uci(),'type':'mate%d'%s1.mate(),'pv':[x.uci() for x in r[0]['pv'][:4]]})
            elif not s1.is_mate() and s2 is not None and not s2.is_mate():
                a,c=s1.score(),s2.score()
                if a>=250 and a-c>=250 and abs(ana.analyse(b,chess.engine.Limit(depth=8))['score'].relative.score(mate_score=10000))<10000:
                    # was the position roughly level before?
                    out.append({'fen':b.fen(),'move':m.uci(),'type':'win','gain':a,'second':c,'pv':[x.uci() for x in r[0]['pv'][:4]],'capture':b.is_capture(m),'piece':b.piece_at(m.from_square).piece_type})
        mv=eng.play(b,chess.engine.Limit(time=0.02)).move
        b.push(mv)
json.dump(out,open('mined_%s.json'%sys.argv[1],'w'))
eng.quit(); ana.quit(); print(len(out))
