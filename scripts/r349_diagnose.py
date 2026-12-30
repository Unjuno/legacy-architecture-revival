"""Post hoc ranks of rescued targets and origin of newly winning competitors."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
fits = json.loads((root/'meta.json').read_text())['fits']
out = []
with gzip.open(root/'tasks.jsonl.gz','rt') as f:
    for i,r in enumerate(map(json.loads,f)):
        for a in 'CM':
            early,late = r['E'+a],r['L'+a]
            if early['covered']==late['covered'] and early['exact']==late['exact']:
                continue
            rec = dict(key=r['key'],method=a,early=early['covered'],late=late['covered'],
                       early_exact=early['exact'],late_exact=late['exact'])
            if early['covered']:
                bank = np.frombuffer(bytes.fromhex(early['tables']),np.uint8).reshape(1024,11)
                t,b = r['gold']
                target = np.flatnonzero((bank==t+[b]).all(1)).item()
                score = np.zeros(1024,int)
                weights = fits[i//512]['weights'][a]
                for q,y in r['trace']:
                    bits = bin(q+1)[3:]
                    h = np.zeros(1024,int)
                    for bit in bits:
                        h = bank[np.arange(1024),2*h+int(bit)]
                    score += weights[len(bits)]*(((bank[:,10]>>h)&1)!=y)
                original = np.frombuffer(bytes.fromhex(r['pool']),np.uint8).reshape(1024,12)[:,1:]
                winner = list(bytes.fromhex(early['model']))
                rec.update(better=int(sum(score<score[target])),tied=int(sum(score==score[target])),
                           new_winner=not bool((original==winner).all(1).any()))
            out.append(rec)
print(json.dumps(out,indent=2))
