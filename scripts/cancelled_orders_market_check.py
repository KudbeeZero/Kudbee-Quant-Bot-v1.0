import json, datetime as dt, pandas as pd
exec(open('/tmp/claude-0/s/742742806861/scratchpad/cancelled_replay.py').read().split('results = []')[0])
out=[]
for sym in sorted({x['symbol'] for x in c}):
    mine=[x for x in c if x['symbol']==sym]
    t0=int(min(dt.datetime.fromisoformat(x['created_at']) for x in mine).timestamp()*1000)
    k=klines(sym,t0,int(dt.datetime(2026,12,29,tzinfo=dt.timezone.utc).timestamp()*1000))
    k=k.astype({'o':float}); ts=pd.to_datetime(k.t,unit='ms',utc=True)
    for x in mine:
        cr=dt.datetime.fromisoformat(x['created_at']); w=k[ts>cr].reset_index(drop=True)
        if len(w)<2: continue
        d=-1 if x['target']<x['entry'] else 1
        e=w.o.iloc[0]; risk=abs(x['stop']-x['entry'])/abs(x['entry'])*e
        stop=e-d*risk; tg=e+d*risk*3; r=None
        for b in w.iloc[:24].itertuples():
            hs=b.l<=stop if d>0 else b.h>=stop; ht=b.h>=tg if d>0 else b.l<=tg
            if hs: r=-1.0; break
            if ht: r=3.0; break
        if r is None: r=d*(w.iloc[min(23,len(w)-1)].c-e)/risk
        out.append((x['id'],sym,round(r-0.0009*e/risk,2)))
o=pd.DataFrame(out,columns=['id','sym','market_r']); print(o.to_string(index=False)); print('mean market R on the 28 cancelled:', round(o.market_r.mean(),2), ' n', len(o), ' positive:', (o.market_r>0).sum())
