"""Exploratory timing strata by observed number of contributing rows."""
import gzip
import json
from pathlib import Path
import sys


def strata(root):
    with gzip.open(root/'tasks.jsonl.gz','rt') as f:
        rows = list(map(json.loads,f))
    for lo in range(0,1024,256):
        group = [r for r in rows if lo<r['materialized']<=lo+256]
        times = {a:sum(r[a]['acquire'] for r in group) for a in 'AL'}
        yield dict(first=lo+1,last=lo+256,n=len(group),ns=times,
                   speedup=times['A']/times['L'] if group else None)


if __name__=='__main__':
    print(json.dumps(list(strata(Path(sys.argv[1]))),indent=2))
