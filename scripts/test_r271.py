"""Check timing order and solve weighted disagreement by bitset counts."""
import random
import sys
from pathlib import Path
from test_r266 import records, count, run

budgets = [0,16,64,256]
root = Path(sys.argv[1])
nrows = 0
for i,(r,x,y) in enumerate(zip(records('results/r270/selected.jsonl'),
                              records('results/r270/runs.jsonl'),
                              records(root/'runs.jsonl'),strict=True)):
    key = r['key']
    assert key==x['key']==y['key']
    expected = []
    for j in range(4):
        k = (i+j)%4
        expected.extend(budgets[k:]+budgets[:k])
    assert [n for n,t in y['samples']]==expected and min(t for n,t in y['samples'])>0
    target = bytes((*r['gold'][0],r['gold'][1]))
    raw = bytes.fromhex(r['short']['final'])
    loss = x['active']['loss']
    ids = sorted(range(16),key=loss.__getitem__)
    ids = [h for h in ids if loss[h]<=min(loss)+12]
    tables = [raw[h*12+1:h*12+12] for h in ids]
    weights = [19**(loss[ids[-1]]-loss[h]) for h in ids]
    assert y['voting']==(2*weights[0]<=sum(weights))
    if y['voting']:
        bits = random.Random(key+400000000).choices([0,1],k=256*70)
        masks = [sum(run(t,bits[j*70:j*70+70])<<j for j in range(256)) for t in tables]
    for n in budgets:
        table = tables[0]
        if y['voting'] and n:
            prefix = (1<<n)-1
            risk = [sum(w*((a^b)&prefix).bit_count() for b,w in zip(masks,weights))
                    for a in masks]
            table = tables[risk.index(min(risk))]
        assert y['table'][str(n)]==table.hex()
        assert y['exact'][str(n)]==(table==target)
        assert y['hits'][str(n)]==count(table,target,70)
    nrows += 1
assert nrows==384
print('Verified 1536 outputs and 6144 timing slots')
