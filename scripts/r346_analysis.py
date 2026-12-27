"""Conditional coverage and preregistered, stratified matched contrasts."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
setup = json.loads((root/'meta.json').read_text())['setup']/512
arms = ['FF','FR','RF','RR']
data = []
with gzip.open(root/'tasks.jsonl.gz','rt') as src:
    for r in map(json.loads,src):
        t,b = r['gold']
        x = dict(changed=r['F']!=r['R'],rescan=r['rescan']/1e6)
        for a in 'FR':
            bank = np.frombuffer(bytes.fromhex(r['banks'][a]),np.uint8).reshape(1024,12)
            x[a] = bool((bank[:,1:]==t+[b]).all(1).any())
            rec = r[a+a]
            x[a+'ms'] = (r['common']+setup+rec['build']+rec['execute'])/1e6
        for k in arms:
            x[k] = int(r[k]['exact'])
            x[k+'word'] = r[k]['correct']/128
        data.append(x)
assert len(data)==1536
v = {k:np.array([r[k] for r in data]) for k in data[0]}
out = {}
for name,s in [('all',np.ones(len(data),bool)),('absent',~v['F']),('returned',~v['F']&v['R'])]:
    out[name] = dict(n=int(s.sum()),changed=int(v['changed'][s].sum()),
                     covered={k:int(v[k][s].sum()) for k in 'FR'},
                     exact={k:int(v[k][s].sum()) for k in arms},
                     word={k:float(v[k+'word'][s].mean()) if s.any() else None for k in arms})
out['by_seed'] = {k:v[k].reshape(3,512).sum(1).tolist() for k in arms}
out['ms'] = {k:dict(mean=v[k].mean(),range_median=np.quantile(v[k],[0,.5,1]).tolist())
             for k in ['Fms','Rms','rescan']}
rng = np.random.default_rng(346)
for a,b in [('RR','FF'),('RR','FR'),('FR','FF'),('Rms','Fms')]:
    ratio = a=='Rms'
    x,y = v[a],v[b]
    draws = []
    for _ in range(100):
        idx = rng.integers(512,size=(100,3,512))+np.arange(3)[None,:,None]*512
        left,right = x[idx].mean((1,2)),y[idx].mean((1,2))
        draws.extend(left/right if ratio else left-right)
    lo,hi = np.quantile(draws,[.005,.995])
    decision = 'UNCERTAIN'
    if lo<hi:
        if (hi<=1 if ratio else lo>.005):
            decision = 'PASS'
        elif (lo>1 if ratio else hi<.005):
            decision = 'FAIL'
    rec = dict(decision=decision,interval=[lo,hi],estimate=x.mean()/y.mean() if ratio else (x-y).mean())
    if not ratio:
        rec.update(gains=int(sum(x>y)),losses=int(sum(x<y)),ties=int(sum(x==y)))
    out[a+'_'+b] = rec
print(json.dumps(out,indent=2))
