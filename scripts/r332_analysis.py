"""Paired width effects, failure stages and amortization."""
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'tasks.jsonl').read_text().splitlines()))
assert len(rows)==384
setup = json.loads((root/'meta.json').read_text())['setup']/1e6
out = dict(index_ms=setup)
coverage,exact,times = {},{},{}
for a in ('I','32','128','512'):
    group = [r[a] for r in rows]
    present,chosen = [],[]
    for r,s in zip(rows,group):
        data = bytes.fromhex(s['bank'])
        size = 12 if a=='I' else 10
        start = int(a=='I')
        gold = bytes(r['gold'][0])
        present.append(any(data[j+start:j+start+10]==gold for j in range(0,len(data),size)))
        chosen.append(bytes.fromhex(s['model'])[:10]==gold)
    coverage[a] = np.array(present,int)
    exact[a] = np.array([int(s['exact']) for s in group])
    assert np.all(exact[a]<=chosen) and np.all(chosen<=coverage[a])
    local = np.array([r['supply']+s['build']+s['execute'] for r,s in zip(rows,group)])/1e6
    fixed = setup if a=='I' else 0
    times[a] = local+fixed/128
    out[a] = dict(covered=sum(present),chosen=sum(chosen),exact=int(exact[a].sum()),
                  word=np.mean([s['correct']/128 for s in group]),
                  expansions=None if a=='I' else np.mean([sum(s['counts']) for s in group]),
                  local_ms=local.mean(),single_ms=local.mean()+fixed,
                  charged_ms=times[a].mean(),min_median_max_ms=np.quantile(times[a],[0,.5,1]).tolist())
for h,d,limit in [('H11',coverage['512']-coverage['32'],.10),('H09',exact['512']-exact['I'],-.01)]:
    gap,ratio = [],[]
    for j in range(3):
        idx = 128*j+np.random.default_rng(33201+j).integers(128,size=(10000,128))
        gap.append(np.quantile(d[idx].mean(1),[.005,.995]).tolist())
        if h=='H09':
            ratio.append(np.quantile(times['512'][idx].mean(1)/times['I'][idx].mean(1),[.005,.995]).tolist())
    status = 'UNCERTAIN'
    if all(l<u for l,u in gap+ratio):
        if all(l>limit for l,u in gap) and all(u<1 for l,u in ratio):
            status = 'PASS'
        elif all(u<limit for l,u in gap) or (ratio and all(l>1 for l,u in ratio)):
            status = 'FAIL'
    out[h] = dict(status=status,gained=int(sum(d>0)),lost=int(sum(d<0)),gap=gap,ratio=ratio)
print(json.dumps(out,indent=2))
