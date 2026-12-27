"""Preregistered R267 contrasts and descriptive strata."""
from pathlib import Path
import json
import sys
import numpy as np
from test_r266 import records, count

root = Path(sys.argv[1])
attempts = list(records(root/'screen.jsonl'))
rows = list(records(root/'runs.jsonl'))
selected = list(records(root/'selected.jsonl'))
assert len(rows)==len(selected)==384
assert [r['key'] for r in rows]==[a['key'] for a in attempts if a['n']]
assert [r['key']//10000 for r in rows]==[s for s in range(26701,26704) for _ in range(128)]
out = dict(screened=len(attempts),screen_build_s=sum(sum(a['ns']) for a in attempts)/1e9)
targets = [bytes((*r['gold'][0],r['gold'][1])) for r in selected]
hits = dict(base=[count(bytes.fromhex(r['short']['table']),t,70) for r,t in zip(selected,targets)])
for name in ('active','equal','sim','equal_sim','batch','disagree'):
    arm = [r[name] for r in rows]
    hits[name] = [a['hits'] for a in arm]
    ms = np.array([a['total_ns'] for a in arm])/1e6
    out[name] = dict(mean_ms=ms.mean(),min_median_max_ms=np.quantile(ms,[0,.5,1]).tolist(),
        stages_ms={k:np.mean([a[k+'_ns'] for a in arm])/1e6
                   for k in ('ask','score','pack','compile')},
        collapsed=sum(len(a['bank'])==26 for a in arm),
        distinct=np.mean([len(set(q for q,y in a['trace'])) for a in arm]))
for name,values in hits.items():
    data = [r['short'] for r in selected] if name=='base' else [r[name] for r in rows]
    exact = sum(bytes.fromhex(a['table'])==t for a,t in zip(data,targets))
    out.setdefault(name,{}).update(accuracy=sum(values)/(384*2**70),exact=exact)
idx = np.random.default_rng(267).integers(128,size=(10000,3,128))
idx = (idx+128*np.arange(3)[None,:,None]).reshape(10000,384)
for name in ('sim','batch','equal','disagree','base'):
    d = np.array([100*(a-b)/2**70 for a,b in zip(hits['active'],hits[name])])
    lo,hi = np.quantile(d[idx].mean(1),[1/120,119/120])
    out['active_minus_'+name] = dict(pp=d.mean(),ci=[lo,hi],
        by_seed=d.reshape(3,128).mean(1).tolist(),
        wins_ties_losses=[int(sum(np.sign(d)==s)) for s in (1,0,-1)],
        decision='descriptive' if name in ('disagree','base') else
        'PASS' if lo>=.5 else 'FAIL' if hi<.5 else 'UNCERTAIN')
print(json.dumps(out,indent=2))
