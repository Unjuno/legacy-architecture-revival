"""Matched compilation and modeled serial service costs."""
import sys
import json
from pathlib import Path
from time import perf_counter_ns as now
import numpy as np
from scipy.stats import t
from r555 import main,solve,report
from r556 import compile_table,pairs,fits
from check_r555 import audit

arms = ['compiled','first','cached_skip','ratio']+fits


def setup(encoder=None):
    log = json.loads(Path('results/r556/training.json').read_text())
    tables = {}
    costs = dict(first=0,cached_skip=0)
    for name,score in [('compiled',lambda p,s:p),('ratio',lambda p,s:(p+1)/(p+s+2))]:
        start = now()
        tables[name] = compile_table([score(p,s) for p,s in pairs])
        costs[name] = now()-start
    for k,v in log['fits'].items():
        tables[k] = v['table']
        costs[k] = log['extract_ns']+v['train_ns']+v['compile_ns']

    def policy(rows,d,g,oracle,mode):
        return solve(rows,d,g,oracle,'cached_skip' if mode=='cached_skip' else "first",tables.get(mode),encoder)
    return policy,costs


def analysis(costs):
    def summary(rows,methods):
        stats = report(rows,methods)['arms']
        assert all(r['jobs']['compiled']['calls']==r['jobs']['first']['calls'] for r in rows)
        modeled = {}
        for delay in [0,100000,1000000]:
            total = {k:np.array([j[k]['ns']+delay*len(j[k]['calls']) for j in
                                (r['jobs'] for r in rows)])+costs[k]/10000 for k in methods}
            modeled[str(delay)] = {k:v.mean() for k,v in total.items()}
            if not delay:
                delta = .95*total['compiled']-np.mean([total[k] for k in fits],axis=0)
        rad = t.ppf(.975,1023)*delta.std(ddof=1)/32
        status = ('FAIL' if delta.mean()+rad<0 or any(stats[k]['correct']!=1024 for k in fits)
                  else 'PASS' if delta.mean()-rad>=0 else 'UNCERTAIN')
        return dict(status=status,interval_ns=[delta.mean()-rad,delta.mean(),delta.mean()+rad],
                    build_ns=costs,modeled_ns=modeled,arms=stats)
    return summary


if __name__=='__main__':
    import os
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    policy,costs = setup()
    root = Path(sys.argv[1])
    if sys.argv[2:]==['check']:
        stored = json.loads((root/'report.json').read_text())['build_ns']
        for k in ['compiled','ratio']:
            costs[k] = stored[k]
        audit(root,557,arms,policy,analysis(costs))
    else:
        main(root,557,arms,policy,analysis(costs))
