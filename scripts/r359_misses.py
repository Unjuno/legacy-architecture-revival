"""Post hoc margin of the newly covered language vs the selected one."""
from pathlib import Path
import sys
import gzip
import json
import numpy as np
from test_r310 import run,equivalent


def diagnose(root):
    with gzip.open(root/'tasks.jsonl.gz','rt') as f:
        for r in map(json.loads,f):
            if 'fit' in r:
                w = r['fit']['weights']
            t,b = r['gold']
            gold = t+[b]
            def present(a):
                bank = np.frombuffer(bytes.fromhex(r[a]['pool']),np.uint8).reshape(1024,12)
                return any(equivalent(bytes(row),gold) for row in bank[:,1:])
            if present('C') or not present('Q'):
                continue
            winner = bytes.fromhex(r['Q']['model'])
            margin = 0
            for q,y in r['Q']['trace']:
                x = bin(q+1)[3:].translate(str.maketrans('01','ab'))
                margin += w[len(x)]*((run(gold,x)!=y)-(run(winner,x)!=y))
            assert margin>=0
            yield dict(key=r['key'],exact=r['Q']['exact'],excess_cost=margin)


if __name__=='__main__':
    print(json.dumps(list(diagnose(Path(sys.argv[1]))),indent=2))
