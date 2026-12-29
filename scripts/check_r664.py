"""Recompute both preregistered contrasts without models or text."""
from pathlib import Path
import json
import sys
import numpy as np
from check_r661 import save


def audit(root):
    def read(path):
        return json.loads(path.read_text())
    ref = read(Path('results/r660/run.json'))['result']['rows']
    gold = [r['gold'] for r in ref]
    direct = read(Path('results/r661/runs.json'))['arms']['direct']['ids']
    def hit(ids):
        assert len(ids)==535 and all(sorted(set(v))==v and min(v)>=0 and max(v)<217 for v in ids)
        return np.array([g==v for g,v in zip(gold,ids)],int)
    base = hit(direct)
    result,hits = {},[]
    for seed in (0,66401,66402,66403):
        row = read(root/f'{seed}.json')
        assert row['seed']==seed and len(row['errors'])==6 and max(row['errors'])<1e-8
        h = hit(row['ids'])
        hits.append(h)
        result[str(seed)] = dict(exact=int(h.sum()),gains=int((h>base).sum()),losses=int((h<base).sum()),
                                 changed=sum(a!=b for a,b in zip(direct,row['ids'])))
    _,idx = np.unique([r['group'] for r in ref],return_inverse=True)
    sizes = np.bincount(idx)
    draw = np.random.default_rng(63704).integers(len(sizes),size=(10000,len(sizes)))
    intervals = []
    for name,control in [('direct',base),('shuffled',np.mean(hits[1:],axis=0))]:
        d = hits[0]-control
        totals = np.bincount(idx,weights=d)
        lo,hi = np.percentile(totals[draw].sum(1)/sizes[draw].sum(1),[1.25,98.75])
        intervals.append((lo,hi))
        result[name] = dict(delta=d.mean(),interval=[lo,hi])
    result['status'] = ('UNCERTAIN' if any(a==b for a,b in intervals) else
                        'FAIL' if min(b for a,b in intervals)<.01 else
                        'PASS' if min(a for a,b in intervals)>=.01 else 'UNCERTAIN')
    return result


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root)
    save(root/'report.json',result)
    print(result)
