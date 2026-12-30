"""Batch-one bit transpose shared by both comparison policies."""
from pathlib import Path
import sys
import numpy as np
from scipy.stats import t
from r555 import solve,main,report,draw,initialize
from check_r555 import audit

arms = ['cached_skip','packed_skip','compiled','packed_first']
# Same lexicographic (p,-s) order as the R557 stable sort.
table = [[24*p+23-s for s in range(24)] for p in range(24)]
shifts = np.arange(24,dtype=np.uint32)[:,None]


def packed(group,d):
    bits = (np.asarray(group,np.uint32)>>shifts)&1
    keep = bits == (np.asarray(d)[:,None]>0)
    return np.packbits(keep,axis=1,bitorder='little').view('<u8').ravel().tolist()


def policy(rows,d,g,oracle,mode):
    return solve(rows,d,g,oracle,'cached_skip' if mode in arms[:2] else 'first',
                 table,packed if mode.startswith('packed') else None)


def summary(rows,methods):
    stats = report(rows,methods)['arms']
    for row in rows:
        j = row['jobs']
        for a,b in (arms[:2],arms[2:]):
            assert j[a]['calls']==j[b]['calls'] and j[a]['winner']==j[b]['winner']
    delta = np.array([.5*j['cached_skip']['ns']-j['packed_skip']['ns']
                      for j in (r['jobs'] for r in rows)])
    rad = t.ppf(.975,1023)*delta.std(ddof=1)/32
    status = 'PASS' if delta.mean()-rad>=0 else 'FAIL' if delta.mean()+rad<0 else 'UNCERTAIN'
    return dict(status=status,interval_ns=[delta.mean()-rad,delta.mean(),delta.mean()+rad],arms=stats)


if __name__=='__main__':
    root = Path(sys.argv[1])
    if sys.argv[2:]==['check']:
        for seed in range(55801,55805):
            for j in range(256):
                rows,d,g = [x.tolist() for x in draw(seed,j,1)[:3]]
                assert packed(g,d)==initialize(rows,d,g)[2]
        audit(root,558,arms,policy,summary,arms[:2])
    else:
        main(root,558,arms,policy,summary)
