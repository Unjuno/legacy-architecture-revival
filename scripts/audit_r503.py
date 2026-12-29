"""Independent intervention replay and paired family analysis."""
from functools import lru_cache
import json
from pathlib import Path
import sys
import numpy as np


def count(edges):
    @lru_cache(None)
    def rec(mask):
        if mask==0:
            return 1
        return sum(rec(mask^(1<<i)) for i in range(8) if mask>>i&1 and
                   not any(mask>>j&1 for k,j in edges if i==k))
    return rec(255)


def load(p):
    return [json.loads(s) for s in Path(p).read_text().splitlines()]


data = load('results/r502/tasks.jsonl')
runs = load('results/r502/runs.jsonl')[-256:]
rows = load(Path(sys.argv[1])/'branches.jsonl')
assert len(rows)==256
summary = []
for r,base in zip(rows,runs,strict=True):
    assert r['idx']==base['idx']
    t = data[r['idx']]
    ref,old = (base['arms'][k] for k in ('oracle','balance'))
    edges = t['edges']
    pairs = [(i,j) for i in range(8) for j in range(i+1,8)
             if [i,j] not in edges and [j,i] not in edges]
    masses = [count(edges+[(i,j)]) for i,j in pairs]
    assert masses==r['masses']
    assert r['selected']==int(np.argmin(abs(2*np.array(masses)-base['extensions'])))
    metrics = []
    for k,a in enumerate(r['branches']):
        i,j = pairs[k]
        left = ref['bits'][k]
        assert a['remaining']==(masses[k] if left else base['extensions']-masses[k])
        blob = bytes.fromhex(a['payload'])
        p = [v//2 for v in blob]
        assert sorted(p)==list(range(8)) and all(v%2*2-1==t['d'][v//2] for v in blob)
        assert all(p.index(i)<p.index(j) for i,j in edges)
        assert a['bits']==[p.index(i)<p.index(j) for i,j in pairs] and a['bits'][k]==left
        for g,w in zip(t['groups'],a['winners'],strict=True):
            assert w==max(g,key=lambda v:sum((v>>x&1)*t['d'][x]*(128>>j) for j,x in enumerate(p)))
        before = np.equal(old['winners'],ref['winners'])
        after = np.equal(a['winners'],ref['winners'])
        def acc(arm):
            return np.delete(np.equal(arm['bits'],ref['bits']),k).mean()
        metrics.append([a['remaining'],p==t['order'],acc(old),acc(a),before.mean(),after.mean(),
                        sum(after&~before),sum(before&~after)])
    summary.append([metrics[r['selected']],np.mean(metrics,axis=0)])
s = np.array(summary)
delta = (s[:,0,5]-s[:,1,5]).reshape(64,4).mean(axis=1)
boot = np.random.default_rng(50300).choice(delta,(10000,64)).mean(axis=1)
lo,hi = np.percentile(boot,[2.5,97.5])
print(json.dumps(dict(means=s.mean(axis=0).tolist(),delta=delta.mean(),ci=[lo,hi],
                      median_select_ns=float(np.median([r['select_ns'] for r in rows])),
                      status='PASS' if lo>=.01 else 'FAIL' if hi<.01 else 'UNCERTAIN'),indent=2))
