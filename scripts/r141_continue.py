"""Post hoc equal-call continuation control using audited R139 traces."""
import json
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
import r110_family_generalization as m

table = m.outcome_table(m.build_catalog())[2].T.copy()
summary = {}
for seed in range(13901,13904):
    prior = Path(f'results/r139/{seed}.jsonl').read_text().splitlines()
    new = (Path(sys.argv[1])/f'{seed}.jsonl').read_text().splitlines()
    counts = dict(exact=0,eligible=0,gains=0,losses=0,over_greedy=0,under_greedy=0)
    changes = []
    for old,row in zip(map(json.loads,prior),map(json.loads,new),strict=True):
        assert old['key']==row['key'] and old['target']==row['target']
        if 'prefix' not in row:
            continue
        counts['eligible'] += 1
        n = row['prefix']
        k = len(row['greedy']['trace'])
        assert k==len(row['random']['trace'])
        q,y = np.array(old['48']['trace'][:n+k]).T
        scores = (table[q]!=y[:,None]).cumsum(axis=0,dtype=np.uint8)
        assert scores[n-1].argmin()==row['leader']
        choice = int(scores[-1].argmin())
        ok = choice==row['target']
        plain = row['leader']==row['target']
        greedy = row['greedy']['chosen']==row['target']
        counts['exact'] += ok
        counts['gains'] += ok and not plain
        counts['losses'] += plain and not ok
        counts['over_greedy'] += ok and not greedy
        counts['under_greedy'] += greedy and not ok
        if choice!=row['leader']:
            changes.append([row['key'],choice])
    summary[seed] = dict(counts=counts,changes=changes)
print(json.dumps(summary,indent=2))
