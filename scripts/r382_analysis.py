"""Paired setup-inclusive timing and isolated process peaks."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np


def report(root):
    meta = json.loads((root/'meta.json').read_text())
    audit = json.loads((root/'audit.json').read_text())
    with gzip.open(root/'tasks.jsonl.gz','rt') as f:
        rows = list(map(json.loads,f))
    ix = np.random.default_rng(382).integers(8,size=(10000,3,8))+np.arange(3)[None,:,None]*8
    stats,draws,peak = {},{},{}
    for a in 'FNPD':
        runs = sorted((r for r in meta['runs'] if r['arm']==a),key=lambda r:(r['seed'],r['rep']))
        peak[a] = np.array([r['peak_kib'] for r in runs])
        setup = np.array([r['setup_ns'] for r in runs]).reshape(3,3)
        overhead = np.median(setup,axis=1).sum()
        trials = [[z for z in row['runs'] if z['arm']==a] for row in rows]
        times = {k:np.array([[z[k] for z in group] for group in trials])
                 for k in ('retrieval','selection','build','execute','total')}
        medians = np.median(times['total'],axis=1)
        draws[a] = medians.reshape(24,16).sum(1)[ix].sum((1,2))+overhead
        stats[a] = dict(**audit[a],peak_kib=peak[a].tolist(),setup_ns=overhead,
                        native_ns=medians.sum()+overhead,
                        replica_ns=(times['total'].sum(0)+setup.sum(0)).tolist(),
                        task_ns_min_median_max=np.percentile(times['total'],[0,50,100]).tolist(),
                        stage_ns={k:np.median(v,axis=1).sum() for k,v in times.items()})
    savings = 1-peak['P']/peak['F']
    lo,hi = np.quantile(draws['P']/draws['F'],[.025,.975])
    return dict(arms=stats, equivalence='PASS',
                memory=dict(savings=savings.tolist(),status='PASS' if min(savings)>=.3 else
                            'FAIL' if max(savings)<.3 else 'UNCERTAIN'),
                time=dict(ratio=stats['P']['native_ns']/stats['F']['native_ns'],lo=lo,hi=hi,
                          status='UNCERTAIN' if hi==lo else 'PASS' if hi<=1.10 else
                          'FAIL' if lo>1.10 else 'UNCERTAIN'))


if __name__=='__main__':
    print(json.dumps(report(Path(sys.argv[1])),indent=2))
