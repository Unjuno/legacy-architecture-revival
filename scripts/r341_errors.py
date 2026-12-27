"""Post hoc attribution using exact canonical targets and all candidate losses."""
from itertools import product
import gzip
import json
from pathlib import Path
import sys
import numpy as np

words = list(w for n in range(9) for w in product((0,1), repeat=n))
out = {a:dict(exact=0, absent=0, tied=0, beaten=0, unique=0) for a in 'DQ'}
with gzip.open(Path(sys.argv[1])/'tasks.jsonl.gz','rt') as src:
    for r in map(json.loads, src):
        t,b = r['gold']
        bank = np.frombuffer(bytes.fromhex(r['pool']),np.uint8).reshape(1024,12)
        gold = np.flatnonzero((bank[:,1:]==t+[b]).all(1))
        for a in 'DQ':
            counts = out[a]
            if r[a]['exact']:
                assert len(gold)
                counts['exact'] += 1
            elif not len(gold):
                counts['absent'] += 1
            else:
                loss = bank[:,0].astype(int)
                for q,y in r[a]['trace'][36:]:
                    state = np.zeros(len(bank),int)
                    for bit in words[q]:
                        state = bank[np.arange(len(bank)),1+2*state+bit]
                    loss += ((bank[:,11]>>state)&1)!=y
                assert bytes(bank[loss.argmin(),1:]).hex()==r[a]['model']
                counts['tied' if loss[gold[0]]==loss.min() else 'beaten'] += 1
                counts['unique'] += int((loss==loss.min()).sum()==1)
print(json.dumps(out,indent=2))
