"""Post hoc extent of intervention and coverage of the target by the prefix bank."""
import gzip
import json
from collections import Counter
from pathlib import Path
import sys
import numpy as np
from test_r350 import votes


def scope(root):
    counts = {}
    with gzip.open(root/'tasks.jsonl.gz','rt') as src:
        for r in map(json.loads,src):
            bank = np.frombuffer(bytes.fromhex(r['pool']),np.uint8).reshape(1024,12)
            v = votes(bank[:,1:])
            cost = sum(r['w'][(q+1).bit_length()-1]*(v[q]!=y) for q,y in r['A']['trace'][:36])
            active = cost-cost.min()<=7624
            edges,mask = r['gold']
            hit = (bank[:,1:]==edges+[mask]).all(axis=1)
            group = 'positive' if (hit&active).any() else 'zero' if hit.any() else 'absent'
            d = counts.setdefault(group,Counter())
            d['tasks'] += 1
            dq,fq = ([q for q,y in r[a]['trace'][36:]] for a in 'DF')
            d['order_or_set_changed'] += int(dq!=fq)
            d['set_changed'] += int(set(dq)!=set(fq))
            d['single_active'] += int(active.sum()==1)
            for a in 'ADF':
                d[a] += int(r[a]['exact'])
    return counts


if __name__=='__main__':
    print(json.dumps(scope(Path(sys.argv[1])),indent=2))
