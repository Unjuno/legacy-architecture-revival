"""Independent singleton incidence check, replay-log invariants and paired intervals."""
import gzip
import json
import sys
from itertools import combinations,combinations_with_replacement
from statistics import median
from pathlib import Path
import numpy as np


def verify(root):
    report = json.loads((root/'summary.json').read_text())
    slots = list(combinations_with_replacement(range(5),2))
    probes = list(combinations_with_replacement(range(5),5))
    active = [[j for j,p in enumerate(slots) if list(combinations(b,2)).count(p)>=5]
              for b in probes]
    assert active==report['active'] and max(map(len,active))==1
    for name,limit in [('single',15),('fixed',45),('adaptive',31)]:
        path = root/f'{name}.jsonl'
        stream = path.open() if path.exists() else gzip.open(str(path)+'.gz','rt')
        with stream:
            for n,line in enumerate(stream):
                mask,failed,depths = json.loads(line)
                assert mask==n and failed==(65534 if limit==15 else 0)
                assert depths==([30]+[31]*30+[30] if limit==31 else [limit]*(limit+1))
            assert n==32767


def analyze(rows):
    ordered = sorted(rows,key=lambda r:(r['seed'],r['kind']))
    assert [(r['seed'],r['kind']) for r in ordered]==[
        (s,k) for s in range(78901,78913) for k in ('copies','dense')]
    summary = {}
    ix = np.random.default_rng(789).integers(12,size=(10000,12))
    for field,gate in [('build',.8),('total',.98)]:
        values = {}
        stats = {}
        for arm,calls in [('fixed',45),('adaptive',31),('isolated',31),('single',15),
                          ('labeled',1),('supplied',0)]:
            assert all(len(r['counts'])==16 and len(r[arm])==3
                       and all(t['calls']==calls for t in r[arm]) for r in ordered)
            t = np.array([median(t[field] for t in r[arm]) for r in ordered])/1e6
            values[arm] = t.reshape(12,2).mean(1)
            stats[arm] = dict(mean=t.mean(),median=np.median(t),span=[t.min(),t.max()],
                              copies=t[::2].mean(),dense=t[1::2].mean())
        a,b = values['adaptive'],values['fixed']
        lo,hi = np.quantile(a[ix].sum(1)/b[ix].sum(1),[.0125,.9875])
        stats.update(ratio=a.sum()/b.sum(),ci=[lo,hi],
                     status='PASS' if hi<=gate else 'FAIL' if lo>gate else 'UNCERTAIN')
        summary[field] = stats
    return summary


if __name__=='__main__':
    root = Path(sys.argv[1])
    verify(root/'r788')
    result = analyze(list(map(json.loads,(root/'r789/runs.jsonl').read_text().splitlines())))
    with (root/'r789/summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
    for k,s in result.items():
        print(k,s['status'],s['ratio'],s['ci'],{m:round(v['mean'],5) for m,v in s.items() if isinstance(v,dict)})
