"""Exploratory downstream comparison after R276, no additional fitting."""
from pathlib import Path
import json
import sys
from r251_exact import count


def compare(r):
    target = bytes([*r['gold'][0],r['gold'][1]])
    e = r['evidence']
    i = e['loss'].index(min(e['loss']))
    direct = bytes.fromhex(e['final'])[12*i+1:12*i+12]
    compiled = bytes.fromhex(r['table'])
    voting = len(r['bank'])>26
    assert voting or direct==compiled
    a,b = [count(t,target,70) for t in (direct,compiled)]
    return dict(key=r['key'],voting=voting,extra=len(e['extra']),direct=direct.hex(),
                direct_hits=a,compiled_hits=b,changed=direct!=compiled,
                direct_exact=direct==target,compiled_exact=compiled==target)


def summarize(rows):
    n = len(rows)
    scores = {name:sum(r[name] for r in rows) for name in
              ('direct_exact','compiled_exact','changed')}
    for arm in ('direct','compiled'):
        scores[arm] = sum(r[arm+'_hits'] for r in rows)/(n*2**70)
    return dict(n=n,better=sum(r['compiled_hits']>r['direct_hits'] for r in rows),
                worse=sum(r['compiled_hits']<r['direct_hits'] for r in rows),**scores)


if __name__=='__main__':
    root = Path(sys.argv[1])
    with (root/'runs.jsonl').open() as src:
        rows = [compare(json.loads(line)) for line in src]
    assert len(rows)==1536
    with (root/'transfer.jsonl').open('x') as out:
        for r in rows:
            print(json.dumps(r),file=out)
    print(json.dumps(dict(all=summarize(rows),vote=summarize([r for r in rows if r['voting']]),
                          extra_tasks=sum(r['extra']>0 for r in rows)),indent=2))
