"""Classify the first disagreement between arithmetic variants."""
import sys
import json
from pathlib import Path
from collections import Counter
import numpy as np
sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
import r110_family_generalization as m

root = Path(sys.argv[1])
fit = json.loads((root/'fit.json').read_text())
f = fit['flips']
table = m.outcome_table(m.build_catalog())[2]
totals = {arm:Counter() for arm in ('known','fit')}
for seed in range(14301,14304):
    for row in map(json.loads,(root/f'{seed}.jsonl').read_text().splitlines()):
        for arm,(a,b) in [('known',(1,19)),('fit',(f,fit['total']-f))]:
            rounded,exact = row[arm]['trace'],row[arm+'_exact']['trace']
            if rounded==exact:
                continue
            j = next(i for i in range(24) if rounded[i]!=exact[i])
            q,y = np.array(rounded[:j]).T
            loss = (table[:,q]!=y).sum(axis=1)
            ids = loss.argsort(kind='stable')[:128]
            gaps = (loss[ids]-loss[ids[0]]).tolist()
            G = max(gaps)
            signed = 2*table[ids][:,[rounded[j][0],exact[j][0]]].astype(int)-1
            def scores(weights):
                return [abs(sum(w*int(v) for w,v in zip(weights,col))) for col in signed.T]
            x,y = scores([a**g*b**(G-g) for g in gaps])
            u,v = scores([10**8*a**g//b**g for g in gaps])
            assert x>=y and u<=v and (x!=y or u!=v)
            totals[arm]['exact_tie' if x==y else 'floor_tie' if u==v else 'strict_reversal'] += 1
print(json.dumps(totals,indent=2))
