"""Post hoc decomposition by bank coverage and observed disagreement."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np
from test_r310 import equivalent


def report(root):
    counts = {}
    with gzip.open(root/'tasks.jsonl.gz','rt') as f:
        for row in map(json.loads,f):
            t,b = row['gold']
            bank = np.frombuffer(bytes.fromhex(row['pool']),np.uint8).reshape(1024,12)
            present = any(equivalent(u,t+[b]) for u in map(bytes,bank[:,1:]))
            trace = row['R']['trace']
            conflict = len(set(map(tuple,trace)))>len(dict(trace))
            key = ('present' if present else 'absent')+('_conflict' if conflict else '_other')
            rec = counts.setdefault(key,dict(n=0,C=0,R=0,P=0))
            rec['n'] += 1
            for a in 'CRP':
                rec[a] += row[a]['exact']
                assert present or not row[a]['exact']
    return counts


if __name__=='__main__':
    print(json.dumps(report(Path(sys.argv[1])),indent=2))
