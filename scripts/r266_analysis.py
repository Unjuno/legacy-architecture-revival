"""Paired R266 analysis, preserving small integer count differences."""
from pathlib import Path
import sys
import numpy as np
import json
from test_r266 import records

root = Path(sys.argv[1])
rows = list(records(root/'runs.jsonl'))
base = list(records('results/r265/diagnostics.jsonl'))
assert len(rows)==768 and [r['key'] for r in rows]==[x['key'] for x in base]
assert [r['key']//10000 for r in rows]==[s for s in range(26501,26504) for _ in range(256)]
present = np.array([r['target_present'] for r in base])
hits = dict(base=[x['compiled'] for x in base])
out = dict(prior_build_ms=np.mean([r['base_ns'] for r in rows])/1e6)
for name in ('active','uniform','disagree'):
    arm = [r[name] for r in rows]
    hits[name] = [a['hits'] for a in arm]
    ms = np.array([a['total_ns'] for a in arm])/1e6
    out[name] = dict(mean_ms=ms.mean(),min_median_max_ms=np.quantile(ms,[0,.5,1]).tolist(),
        stages_ms={k:np.mean([a[k+'_ns'] for a in arm])/1e6
                   for k in ('ask','score','pack','compile')},
        collapsed=sum(len(a['bank'])==26 for a in arm),
        distinct_queries=np.mean([len(set(q for q,y in a['trace'])) for a in arm]))

targets = [bytes((*r['gold'][0],r['gold'][1])).hex()
           for r in records('results/r265/selected.jsonl')]
originals = [r['short']['table'] for r in records('results/r265/selected.jsonl')]
for k,v in hits.items():
    emitted = originals if k=='base' else [r[k]['table'] for r in rows]
    exact = sum(t==g for t,g in zip(emitted,targets,strict=True))
    acc = np.array([x/2**70 for x in v])
    out.setdefault(k,{}).update(accuracy=acc.mean(),exact=exact,perfect_at_70=v.count(2**70),
        present_accuracy=acc[present].mean(),absent_accuracy=acc[~present].mean())

idx = np.random.default_rng(266).integers(256,size=(10000,3,256))
idx = (idx+256*np.arange(3)[None,:,None]).reshape(10000,768)
for k in ('uniform','disagree','base'):
    delta = np.array([100*(a-b)/2**70 for a,b in zip(hits['active'],hits[k])])
    lo,hi = np.quantile(delta[idx].mean(1),[.0125,.9875])
    out['active_minus_'+k] = dict(pp=delta.mean(),ci=[lo,hi],
        by_seed=delta.reshape(3,256).mean(1).tolist(),
        wins_ties_losses=[int(sum(np.sign(delta)==s)) for s in (1,0,-1)],
        decision='descriptive' if k=='base' else
        'PASS' if lo>=.5 else 'FAIL' if hi<.5 else 'UNCERTAIN')
print(json.dumps(out,indent=2))
