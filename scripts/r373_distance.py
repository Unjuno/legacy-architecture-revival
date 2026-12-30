"""Post hoc noiseless prefix-bank separation and minimum target distance."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np
from test_r350 import votes


def summarize(root,arms='AGF'):
    out = {a:dict(distance=[0]*13,misses=[0]*13,flips=0,isolated_misses=0,pairs=0,unresolved=0) for a in arms}
    with gzip.open(root/'tasks.jsonl.gz','rt') as src:
        for r in map(json.loads,src):
            bank = np.frombuffer(bytes.fromhex(r['pool']),np.uint8).reshape(1024,12)
            v = votes(bank[:,1:])
            cost = sum(r['w'][(q+1).bit_length()-1]*(v[q]!=y) for q,y in r[arms[0]]['trace'][:36])
            mass = np.rint(1024*np.exp((cost.min()-cost)/1000)).astype(np.int64)
            active = np.flatnonzero(mass)
            w = mass[active]
            for a,d in out.items():
                ids,y = np.array(r[a]['trace'][36:]).T
                codes = v[ids][:,active]
                sig = (1<<np.arange(12))@codes
                totals = np.bincount(sig,weights=w).astype(np.int64)
                d['pairs'] += int((w.sum()**2-w@w)//2)
                d['unresolved'] += int((totals@totals-w@w)//2)
                # Cross-check weighted sums against explicit pairs on one task per cohort.
                if r['key']%16==0:
                    i,j = np.triu_indices(len(w),1)
                    assert (totals@totals-w@w)//2 == (w[i]*w[j])[sig[i]==sig[j]].sum()
                edges,b = r['gold']
                hit = (bank[active,1:]==edges+[b]).all(axis=1)
                if hit.any() and len(w)>1:
                    truth = codes[:,hit]
                    dist = int((codes[:,~hit]!=truth).sum(axis=0).min())
                    d['distance'][dist] += 1
                    d['misses'][dist] += int(not r[a]['exact'])
                    d['flips'] += int((truth[:,0]!=y).sum())
                    d['isolated_misses'] += int(dist>0 and not r[a]['exact'])
    return out


if __name__=='__main__':
    print(json.dumps(summarize(Path(sys.argv[1])),indent=2))
