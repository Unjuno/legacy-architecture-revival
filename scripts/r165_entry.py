"""Post hoc rank migration among targets initially outside the top sixteen."""
from pathlib import Path
import sys
import json
import numpy as np
sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
import r110_family_generalization as m

cols = m.outcome_table(m.build_catalog())[2].T.copy()
out = {}
for seed in range(16511,16514):
    rows = list(map(json.loads,open(Path(sys.argv[1])/f'{seed}.jsonl')))
    assert len(rows)==256
    stats = out[seed] = {}
    stats['changed_trace'] = sum(r['U']['trace']!=r['S']['trace'] for r in rows)
    for arm in 'FU':
        entry = [0]*5
        wins = [0]*5
        for r in rows:
            idx = r['target']
            if idx in r['S']['top']:
                continue
            q,y = np.array(r[arm]['trace']).T
            loss = (cols[q[:24]]!=y[:24,None]).sum(0,dtype=np.uint8)
            first = 4
            for j in range(4):
                loss += (cols[q[24+j]]!=y[24+j])
                rank = 1+int((loss<loss[idx]).sum())+int((loss[:idx]==loss[idx]).sum())
                if rank<=16:
                    first = min(first,j)
            assert (rank==1)==r[arm]['exact']
            entry[first] += 1
            wins[first] += int(rank==1)
        stats[arm] = dict(entry=entry,wins=wins)
print(json.dumps(out,indent=2))
