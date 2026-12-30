"""Optimistic removal of the entire L acquisition stage on observed traces."""
import gzip
import json
from pathlib import Path
import sys
from statistics import median


def report(root):
    meta = json.loads((root/'meta.json').read_text())
    with gzip.open(root/'tasks.jsonl.gz','rt') as f:
        rows = list(map(json.loads,f))
    fixed = meta['setup']+sum(r.get('cal',0) for r in rows)
    out = {}
    for name,remove in [('full',None),('free_acquisition','acquire'),('free_retrieval','retrieve')]:
        def cost(t):
            a,s,e = t['L']
            return t['common']+s+e+(0 if remove=='acquire' else a)+(0 if remove=='retrieve' else t['retrieve'])
        total = fixed+sum(median(map(cost,r['times'])) for r in rows)
        out[name] = dict(ns=total,speedup=out['full']['ns']/total if out else 1)
    return out


if __name__=='__main__':
    print(json.dumps(report(Path(sys.argv[1])),indent=2))
