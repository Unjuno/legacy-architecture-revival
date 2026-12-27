"""Post hoc error accounting under each arm's actual observation history."""
from collections import Counter
import gzip
import json
from pathlib import Path
import sys
from r360_analysis import coverage
from test_r310 import run


def diagnose(root):
    out = {a:Counter() for a in 'CQAW'}
    with gzip.open(root/'tasks.jsonl.gz','rt') as f:
        for r in map(json.loads,f):
            if 'fit' in r:
                weights = r['fit']['weights']
            t,b = r['gold']
            for a,counts in out.items():
                if r[a]['exact']:
                    counts['exact'] += 1
                    continue
                if not coverage(r,'Cbank' if a in 'CA' else 'Qbank'):
                    counts['absent'] += 1
                    continue
                model = bytes.fromhex(r[a]['model'])
                excess = 0
                for q,y in r[a]['trace']:
                    word = bin(q+1)[3:].translate(str.maketrans('01','ab'))
                    excess += weights[len(word)]*((run(t+[b],word)!=y)-(run(model,word)!=y))
                assert excess>=0
                counts['tie' if excess==0 else 'strict_loss'] += 1
    return out


if __name__=='__main__':
    print(json.dumps(diagnose(Path(sys.argv[1])),indent=2))
