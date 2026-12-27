"""Blockwise paired cluster bootstrap for matched widening counts."""
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'tasks.jsonl').read_text().splitlines()))
assert len(rows)==1536
setup = json.loads((root/'meta.json').read_text())['setup']
out = dict(expanded=sum(r['expand'] for r in rows),
           mean_trigger_us=np.mean([r['trigger'] for r in rows])/1e3)
times,exact = {},{}
for a in 'NWTR':
    exact[a] = np.array([int(r[a]['exact']) for r in rows])
    t = times[a] = np.array([(setup/512+r['common']+r[a]['select']+r[a]['execute']
                             +(r['trigger'] if a in 'TR' else 0)
                             +(r['sample'] if a=='R' else 0))/1e6 for r in rows])
    delta = exact[a]-exact['N']
    out[a] = dict(exact=int(exact[a].sum()),word=np.mean([r[a]['correct']/128 for r in rows]),
                  gained=int(sum(delta>0)),lost=int(sum(delta<0)),
                  changed=sum(r[a]['model']!=r['N']['model'] for r in rows),
                  mean_ms=t.mean(),min_median_max_ms=np.quantile(t,[0,.5,1]).tolist())
assert all(r['T']['model']==r['W']['model'] for r in rows)
for name in ('H06','H09'):
    intervals = []
    for j in range(3):
        idx = 16*j+np.random.default_rng(33501+j).integers(16,size=(10000,16))
        def sample(x):
            return x.reshape(48,32).mean(1)[idx].mean(1)
        draws = sample(exact['T']-exact['R']) if name=='H06' else sample(times['T'])/sample(times['W'])
        intervals.append(np.quantile(draws,[.005,.995]).tolist())
    status = 'UNCERTAIN'
    if all(l<u for l,u in intervals):
        if name=='H06':
            if all(l>.01 for l,u in intervals):
                status = 'PASS'
            elif all(u<.01 for l,u in intervals):
                status = 'FAIL'
        elif all(u<.95 for l,u in intervals):
            status = 'PASS'
        elif all(l>.95 for l,u in intervals):
            status = 'FAIL'
    out[name] = dict(status=status,intervals=intervals)
print(json.dumps(out,indent=2))
