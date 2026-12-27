"""Exploratory only. Exact target agreement within the available bank."""
import json
from pathlib import Path
import sys
from r251_exact import count

root = Path(sys.argv[1])
rows = []
with (root/'selected.jsonl').open() as selected,(root/'inputs.jsonl').open() as inputs:
    for r,x in zip(map(json.loads,selected),map(json.loads,inputs),strict=True):
        assert r['key']==x['key']
        target = bytes((*r['gold'][0],r['gold'][1]))
        bank = bytes.fromhex(x['model']['j'])
        tables = [bank[i:i+11] for i in range(10,len(bank),19)]
        hits = [count(t,target,70) for t in tables]
        idx = tables.index(bytes.fromhex(x['model']['c']))
        truth = bytes.fromhex(x['truth'])
        teacher,compiled = (bytes.fromhex(x['labels'][k]) for k in 'jc')
        changed = [(a==y,b==y) for a,b,y in zip(teacher,compiled,truth,strict=True) if a!=b]
        rows.append(dict(key=x['key'],target_present=target in tables,chosen=idx,
                         direct=hits[0],compiled=hits[idx],oracle=max(hits),
                         lost=changed.count((True,False)),gained=changed.count((False,True))))
assert len(rows)==768
with (root/'diagnostics.jsonl').open('x') as out:
    for row in rows:
        print(json.dumps(row),file=out)
print(json.dumps(dict(uniform={k:sum(r[k] for r in rows)/(768*2**70)
                               for k in ('direct','compiled','oracle')},
                      totals={k:sum(r[k] for r in rows) for k in ('target_present','lost','gained')},
                      better=sum(r['gained']>r['lost'] for r in rows),
                      worse=sum(r['gained']<r['lost'] for r in rows)),indent=2))
