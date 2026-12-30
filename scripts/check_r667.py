"""Independent candidate legality and clustered contrasts."""
import json
from pathlib import Path
import sys
import numpy as np
from r665 import save


def check(path):
    rows = json.loads(Path('results/r660/run.json').read_text())['result']['rows']
    arms = json.loads(path.read_text())['arms']
    base = json.loads(Path('results/r661/runs.json').read_text())['arms']['direct']['ids']
    arms['base'] = base
    hits, report = {}, {}
    for name,p in arms.items():
        for r,v in zip(rows,p,strict=True):
            bank = sorted(range(217),key=lambda i:-r['scores'][i])[:16]
            assert sorted(set(v))==v and set(v)<=set(bank)
        hits[name] = np.array([r['gold']==v for r,v in zip(rows,p)],int)
    for name,p in arms.items():
        d = hits[name]-hits['base']
        report[name] = dict(exact=int(hits[name].sum()),gains=int((d>0).sum()),
                            losses=int((d<0).sum()),resize=sum(len(a)!=len(b) for a,b in zip(p,base)))
    _,idx = np.unique([r['group'] for r in rows],return_inverse=True)
    n = np.bincount(idx)
    draw = np.random.default_rng(63704).integers(len(n),size=(10000,len(n)))
    pairs = [('co','none')]
    if 'dense' in arms:
        hits['shuffle'] = np.mean([hits[str(i)] for i in range(66701,66704)],axis=0)
        pairs += [('dense','co'),('dense','shuffle')]
    for a,b in pairs:
        d = hits[a]-hits[b]
        totals = np.bincount(idx,weights=d)
        lo,hi = np.percentile(totals[draw].sum(1)/n[draw].sum(1),[2.5/3,100-2.5/3])
        status = ('UNCERTAIN' if lo==hi else 'PASS' if lo>=.01 else
                  'FAIL' if hi<.01 else 'UNCERTAIN')
        report[a+'-'+b] = dict(delta=d.mean(),interval=[lo,hi],status=status)
    return report


if __name__=='__main__':
    root = Path(sys.argv[1])
    report = check(root/'run.json')
    save(root/'report.json',report)
    print(report)
