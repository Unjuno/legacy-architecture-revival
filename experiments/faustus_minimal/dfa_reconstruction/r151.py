"""Exact graph likelihood through lexicographic mask histograms."""
import json
import sys
import time
from pathlib import Path
import numpy as np
import r110_family_generalization as m


def select(trace):
    q,y = np.array(trace).T
    loss = np.zeros(len(cat),np.uint8)
    for w,v in zip(q,y):
        loss += cols[w]^int(v)
    ties = np.flatnonzero(loss==loss.min())
    start = time.perf_counter_ns()
    reps = {}
    for k in ties:
        reps.setdefault(cat[k][0],int(k))
    def score(t):
        return tuple(np.bincount(loss[groups[t]],minlength=25))
    chosen = reps[max(reps,key=score)]
    return dict(chosen=chosen,first=int(ties[0]),graphs=len(reps),masks=len(ties),
                extra_ns=time.perf_counter_ns()-start)


out = Path(sys.argv[1])
out.mkdir()
cat = m.build_catalog()
cols = m.outcome_table(cat)[2].T.copy()
groups = {}
for i,(t,a,_) in enumerate(cat):
    groups.setdefault(t,[]).append(i)
assert max(map(len,groups.values()))<19
for seed in range(15001,15004):
    with (out/f'{seed}.jsonl').open('x') as f:
        for line in Path(f'results/r150/{seed}.jsonl').read_text().splitlines():
            row = json.loads(line)
            result = dict(key=row['key'],target=row['target'])
            for arm in ('continue','graph','known'):
                start = time.perf_counter_ns()
                v = select(row[arm]['trace'])
                v['total_ns'] = time.perf_counter_ns()-start
                assert v['first']==row[arm]['chosen']
                result[arm] = v
            print(json.dumps(result),file=f)
            assert time.process_time()<180
print(time.process_time())
