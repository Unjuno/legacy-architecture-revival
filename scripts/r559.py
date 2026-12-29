"""Replicate R557 with packed masks and a marginal-time primary."""
from pathlib import Path
import os
import sys
import json
import numpy as np
from scipy.stats import t
from r557 import setup,analysis,arms,fits,main,audit
from r558 import packed


def summary(rows,methods):
    out = analysis(costs)(rows,methods)
    out['amortized_status'] = out.pop('status')
    out['amortized_interval_ns'] = out.pop('interval_ns')
    delta = np.array([.95*j['compiled']['ns']-np.mean([j[k]['ns'] for k in fits])
                      for j in (r['jobs'] for r in rows)])
    rad = t.ppf(.975,1023)*delta.std(ddof=1)/32
    out['interval_ns'] = [delta.mean()-rad,delta.mean(),delta.mean()+rad]
    out['status'] = 'PASS' if delta.mean()-rad>=0 else 'FAIL' if delta.mean()+rad<0 else 'UNCERTAIN'
    return out


if __name__=='__main__':
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    root = Path(sys.argv[1])
    policy,costs = setup(packed)
    if sys.argv[2:]==['check']:
        stored = json.loads((root/'report.json').read_text())['build_ns']
        for k in ['compiled','ratio']:
            costs[k] = stored[k]
        audit(root,559,arms,policy,summary)
    else:
        main(root,559,arms,policy,summary)
