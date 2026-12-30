"""Paired setup-inclusive timing and isolated process peaks."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np


def report(root,*,seed=384,rerank=False,time_ref="B",saving=.10,time_only=False):
    meta = json.loads((root/'meta.json').read_text())
    audit = json.loads((root/'audit.json').read_text())
    with gzip.open(root/'tasks.jsonl.gz','rt') as f:
        rows = list(map(json.loads,f))
    ix = np.random.default_rng(seed).integers(8,size=(10000,3,8))+np.arange(3)[None,:,None]*8
    stats,draws,peak = {},{},{}
    for a in 'BHS':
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
        for k,den in [('exact',1),('correct',128)]:
            values = np.array([group[0][k] for group in trials])/den
            draws[a+k] = values.reshape(24,16).mean(1)[ix].mean((1,2))
    result = dict(arms=stats)
    tests = [("exact",-.01),("",saving)]
    tests.insert(1,("gain_vs_S",.01) if rerank else ("correct",-.01))
    if time_only:
        tests = [("",saving)]
    for k,threshold in tests:
        if k=='gain_vs_S':
            delta = draws['Hexact']-draws['Sexact']
        else:
            delta = draws['H'+k]-draws['B'+k] if k else 1-draws["H"]/draws[time_ref]
        lo,hi = np.quantile(delta,[.025,.975] if time_only else [.008,.992])
        result[k or 'saving'] = dict(lo=lo,hi=hi,
            status='UNCERTAIN' if hi==lo else 'PASS' if lo>=threshold else
                   'FAIL' if hi<threshold else 'UNCERTAIN')
    return result


if __name__=='__main__':
    print(json.dumps(report(Path(sys.argv[1])),indent=2))
