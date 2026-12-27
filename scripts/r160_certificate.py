"""Post hoc safe stopping on R160 fixed traces, without new timing."""
import sys
import json
from pathlib import Path
from collections import Counter
import numpy as np
sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
import r110_family_generalization as m

cat = m.build_catalog()
table = m.outcome_table(cat)[2].T.copy()
out = {}
for seed in range(16001,16004):
    counts = Counter()
    certified = 0
    for line in open(Path(sys.argv[1])/f'{seed}.jsonl'):
        r = json.loads(line)
        trace = r['fixed']['trace']
        q,y = np.array(trace).T
        loss = np.sum(table[q[:23]]!=y[:23,None],axis=0,dtype=np.uint8)
        first = 40
        for n in range(24,40):
            loss += table[q[n-1]]!=y[n-1]
            best = int(loss.argmin())
            diff = int(np.partition(loss,1)[1])-int(loss[best])
            if diff>40-n:
                assert best==r['fixed']['chosen']
                first = n
                break
        counts[first] += 1
        if first<40 and first<=len(r['gap']['trace']):
            certified += 1
    assert sum(counts.values())==512
    out[seed] = dict(stop_histogram=dict(sorted(counts.items())),
                     mean_calls=sum(n*v for n,v in counts.items())/512,
                     by_gap_stop=certified)
print(json.dumps(out,indent=2))
