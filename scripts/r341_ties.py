"""Post hoc, fixed traces. Compute tie-only interventions without extra labels."""
from itertools import product
import gzip
import json
from pathlib import Path
import sys
import numpy as np

words = [w for n in range(9) for w in product((0,1), repeat=n)]
summary = {}
for a in 'DQ':
    summary[a] = dict(ties=0, stable=0, reverse=0, uniform_expected=0.,
                      oracle=0, reverse_gains=0, reverse_losses=0)
with gzip.open(Path(sys.argv[1])/'tasks.jsonl.gz','rt') as src:
    for r in map(json.loads, src):
        t,b = r['gold']
        bank = np.frombuffer(bytes.fromhex(r['pool']),np.uint8).reshape(1024,12)
        gold = (bank[:,1:]==t+[b]).all(1)
        assert gold.sum()<=1
        for a in 'DQ':
            loss = bank[:,0].astype(int)
            for q,y in r[a]['trace'][36:]:
                state = np.zeros(len(bank),int)
                for bit in words[q]:
                    state = bank[np.arange(len(bank)),1+2*state+bit]
                loss += ((bank[:,11]>>state)&1)!=y
            tied = gold[loss==loss.min()]
            assert bool(tied[0])==r[a]['exact']
            s = summary[a]
            s['ties'] += int(len(tied)>1)
            s['stable'] += int(tied[0])
            s['reverse'] += int(tied[-1])
            s['uniform_expected'] += float(tied.mean())
            s['oracle'] += int(tied.any())
            s['reverse_gains'] += int(tied[-1] and not tied[0])
            s['reverse_losses'] += int(tied[0] and not tied[-1])
print(json.dumps(summary,indent=2))
