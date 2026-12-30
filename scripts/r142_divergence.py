"""Post hoc exact arithmetic at first differing proposal on common histories."""
from collections import Counter
import json
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
import r110_family_generalization as m

root = Path(sys.argv[1])
meta = json.loads((root/'fit.json').read_text())
f = meta['flips']
ratios = {'fit':(f,meta['total']-f),'known':(1,19)}
table = m.outcome_table(m.build_catalog())[2]
stats = Counter()
for seed in range(14201,14204):
    for row in map(json.loads,(root/f'{seed}.jsonl').read_text().splitlines()):
        a,b = row['fit']['trace'],row['known']['trace']
        if a==b:
            continue
        j = next(i for i in range(24) if a[i]!=b[i])
        q,y = np.array(a[:j]).T
        loss = (table[:,q]!=y).sum(axis=1)
        ids = loss.argsort(kind='stable')[:128]
        options = np.flatnonzero(table[ids[0]]!=table[ids[1]])
        gap = loss[ids]-loss[ids[0]]
        counts = np.array([table[ids[gap==g]][:,options].sum(0,dtype=int)*2-int(sum(gap==g))
                           for g in range(int(gap.max())+1)])
        picks = []
        for name,(numer,denom) in ratios.items():
            w = np.array([numer**g*denom**(len(counts)-1-g) for g in range(len(counts))],dtype=object)
            pick = int(options[abs(w@counts).argmin()])
            picks.append(pick)
            stats[name+'_changed_by_floor'] += int(pick!=row[name]['trace'][j][0])
        stats['first_divergences'] += 1
        stats['distinct_exact_picks'] += int(picks[0]!=picks[1])
print(json.dumps(stats,indent=2))
