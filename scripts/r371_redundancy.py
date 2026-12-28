"""Post hoc count of repeated binary partitions on initial nonzero-mass candidates."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np
from test_r350 import votes


def report(root,cycle=371):
    out = {a:dict(repeated=0,constant=0,flips=0,visited=0) for a in ('ADF' if cycle==372 else 'ABF')}
    with gzip.open(root/'tasks.jsonl.gz','rt') as f:
        for r in map(json.loads,f):
            bank = np.frombuffer(bytes.fromhex(r['pool']),np.uint8).reshape(1024,12)
            v = votes(bank[:,1:])
            cost = sum(r['w'][(q+1).bit_length()-1]*(v[q]!=y) for q,y in r['A']['trace'][:36])
            active = cost-cost.min()<=7624
            for a,d in out.items():
                seen = set()
                d['visited'] += r[a]['visited']
                for q,y in r[a]['trace'][36:]:
                    x = v[q,active]
                    code = (x^x[0]).tobytes()
                    d['constant'] += int(not any(code))
                    d['repeated'] += int(any(code) and code in seen)
                    seen.add(code)
                    t,b = r['gold']
                    h = 0
                    for bit in bin(q+1)[3:]:
                        h = t[2*h+int(bit)]
                    d['flips'] += y^((b>>h)&1)
    return out


if __name__=='__main__':
    print(json.dumps(report(Path(sys.argv[1])),indent=2))
