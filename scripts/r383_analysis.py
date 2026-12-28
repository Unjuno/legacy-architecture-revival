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
    ix = np.random.default_rng(383).integers(8,size=(10000,3,8))+np.arange(3)[None,:,None]*8
    stats,draws,peak = {},{},{}
    for a in 'UFB':
        runs = sorted((r for r in meta['runs'] if r['arm']==a),key=lambda r:(r['seed'],r['rep']))
        peak[a] = np.array([r['peak_kib'] for r in runs])
        setup = np.array([r['setup_ns'] for r in runs]).reshape(3,3)
        overhead = np.median(setup,axis=1).sum()
        trials = [[z for z in row['runs'] if z['arm']==a] for row in rows]
        times = {k:np.array([[z[k] for z in group] for group in trials])
                 for k in ('retrieval','selection','build','execute','seed_ns','visits','total')}
        medians = np.median(times['total'],axis=1)
        draws[a] = medians.reshape(24,16).sum(1)[ix].sum((1,2))+overhead
        stats[a] = dict(**audit[a],peak_kib=peak[a].tolist(),setup_ns=overhead,
                        native_ns=medians.sum()+overhead,
                        replica_ns=(times['total'].sum(0)+setup.sum(0)).tolist(),
                        task_ns_min_median_max=np.percentile(times['total'],[0,50,100]).tolist(),
                        stage_ns_or_counts={k:np.median(v,axis=1).sum() for k,v in times.items()})
        visits = np.median(times['visits'],axis=1)
        draws[a+'v'] = visits.reshape(24,16).sum(1)[ix].sum((1,2))
        stats[a]['visits'] = int(visits.sum())
    result = dict(arms=stats,equivalence='PASS')
    for key,suffix,target in [('native_ns','',.10),('visits','v',.25)]:
        lo,hi = np.quantile(1-draws['B'+suffix]/draws['U'+suffix],[.0125,.9875])
        result[key] = dict(saving=1-stats['B'][key]/stats['U'][key],lo=lo,hi=hi,
                           status='UNCERTAIN' if hi==lo else 'PASS' if lo>=target else
                           'FAIL' if hi<target else 'UNCERTAIN')
    return result


if __name__=='__main__':
    print(json.dumps(report(Path(sys.argv[1])),indent=2))
