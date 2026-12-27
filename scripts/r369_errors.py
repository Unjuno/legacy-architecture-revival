"""Post hoc decomposition of unequal losses and equal-cost alternatives."""
import gzip
import json
from pathlib import Path
import sys
from test_r310 import run


def report(root):
    with gzip.open(root/'tasks.jsonl.gz','rt') as f:
        rows = list(map(json.loads,f))
    out = {}
    for a in 'APHFNUV':
        errors = ties = strict = 0
        for r in rows:
            t,b = r['gold']
            cost = 0
            for i,(q,y) in enumerate(r[a]['trace']):
                word = bin(q+1)[3:].translate(str.maketrans('01','ab'))
                if run(t+[b],word)!=y:
                    cost += r['w'][len(word)]
                    errors += i>=36
            excess = cost-r[a]['cost']
            assert excess>=0
            if r[a]['exact']:
                assert excess==0
            elif excess==0:
                ties += 1
            else:
                strict += 1
        out[a] = dict(tail_flips=errors,tied_misses=ties,strict_misses=strict)
    return out


if __name__=='__main__':
    print(json.dumps(report(Path(sys.argv[1])),indent=2))
