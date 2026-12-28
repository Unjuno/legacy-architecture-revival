"""Paired resampling of cohort totals after per-task median aggregation."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np


def report(root):
    meta = json.loads((root/'meta.json').read_text())
    with gzip.open(root/'tasks.jsonl.gz','rt') as src:
        rows = list(map(json.loads,src))
    ix = np.random.default_rng(375).integers(8,size=(10000,3,8))+np.arange(3)[None,:,None]*8
    out = {}
    for d,margin in [(0,None),(110,0),(350,.1),(3000,.5)]:
        result = {}
        denom = {}
        draws = {}
        for a in 'AM':
            samples = [[z for z in r['samples'] if z['delay_us']==d and z['a']==a] for r in rows]
            elapsed = np.array([[z['total'] for z in group] for group in samples])
            wait = np.array([w for group in samples for z in group for w in z['wait_ns']])
            cohorts = np.median(elapsed,axis=1).reshape(24,4).sum(1)+meta['cal']
            denom[a] = cohorts.sum()+meta['setup']
            draws[a] = cohorts[ix].sum((1,2))+meta['setup']
            result[a] = dict(total_ns=denom[a],mean_ns=denom[a]/96,
                             trial_ns_min_median_max=np.percentile(elapsed,[0,50,100]).tolist(),
                             wait_ns_min_median_max=np.percentile(wait,[0,50,100]).tolist(),
                             replicate_totals_ns=(elapsed.sum(0)+sum(meta['cal'])+meta['setup']).tolist())
        point = 1-denom['M']/denom['A']
        lo,hi = np.quantile(1-draws['M']/draws['A'],[.008,.992])
        status = 'DESCRIPTIVE'
        if margin is not None:
            passed = lo>0 if margin==0 else lo>=margin
            failed = hi<=0 if margin==0 else hi<margin
            status = 'UNCERTAIN' if lo==hi else 'PASS' if passed else 'FAIL' if failed else 'UNCERTAIN'
        result.update(savings=point,lo=lo,hi=hi,status=status)
        out[d] = result
    return out


if __name__=='__main__':
    print(json.dumps(report(Path(sys.argv[1])),indent=2))
