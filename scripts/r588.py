"""Rank-mask comparison with paired footprint and time margins."""
from pathlib import Path
import sys
import numpy as np
from scipy.stats import t
from r587 import factory as original
from r585 import run,describe
from experiments.faustus_minimal.transition_cache import bind_rank_masks


def factory(graph,m):
    return bind_rank_masks(graph) if m=='mask' else original(graph,m)


def summary(rows,methods,controls,target,primary):
    report = describe(rows,methods,controls,target,primary)
    for e in ['1','8']:
        result = report[e]
        subset = [r for r in rows if r['edits']==int(e)]
        margins = {}
        for metric,factor in [('bytes',.8),('ns',1.05)]:
            def value(r,m):
                if metric=='bytes':
                    return max(r['sizes'][m])
                return np.median([x[0] for x in r['times'][m]])
            d = np.array([factor*value(r,'patch')-value(r,'mask') for r in subset]).reshape(8,16).mean(axis=1)
            rad = t.ppf(.9875,7)*d.std(ddof=1)/np.sqrt(8)
            margins[metric] = [d.mean()-rad,d.mean(),d.mean()+rad]
        result['margins'] = margins
    ranges = report[str(primary)]['margins'].values()
    report['status'] = 'PASS' if all(v[0]>=0 for v in ranges) else 'FAIL' if any(v[2]<0 for v in ranges) else 'UNCERTAIN'
    return report


args = (588,['delayed','evict','patch','mask'],('patch',),'mask',factory,8,summary)

if __name__=='__main__':
    if sys.argv[2:]==['check']:
        from check_r585 import audit
        audit(Path(sys.argv[1]),*args)
    else:
        run(Path(sys.argv[1]),*args)
