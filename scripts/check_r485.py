"""Rebuild the dominant mask for each leaf without executing the policy."""
import gzip
import itertools as it
import json
from pathlib import Path
import sys

root = Path(sys.argv[1])
summary = json.loads((root/'summary.json').read_text())
orders = list(it.product(it.permutations(range(3)),it.product((-1,1),repeat=3)))
base = json.loads(Path('results/r481/policy.json').read_text())
assert len(summary)==18
for name,result in summary.items():
    table = json.loads((root/f'{name}.json').read_text())
    assert all(table['queries'][key]==v for key,v in base['queries'].items())
    raw = gzip.open(root/f'{name}.gz','rb').read()
    assert len(raw)==48*2048
    counts = [[[0]*3 for _ in orders] for _ in range(3)]
    for leaf,a in enumerate(table['actions']):
        b = format(leaf,'010b')
        questions = [table['queries'][b[:j]] for j in range(10)]
        for i,(p,d) in enumerate(orders):
            m = 0
            for j,x in enumerate(questions):
                if int(tuple(x[k]*s for k,s in zip(p,d))>(0,0,0))!=int(b[j]):
                    m += 1<<j
            assert raw[i*2048+m]==raw[i*2048+m+1024]==a+1
            z = m.bit_count()
            weights = (20*19**(10-z),165 if z==0 else int(z<=2),145 if z==0 else int(z<=2))
            for k,w in enumerate(weights):
                counts[k][i][2 if a<0 else int(a!=i)] += w
    assert counts==result['counts'][:3]
    if name in ('confirm','l1m1','ignore'):
        print(name)
        for law in counts:
            print(sum(99*e>c for c,e,h in law),sum(5*c<3*(c+e+h) for c,e,h in law))
        for z in (0,1,2):
            outputs = [raw[i*2048+m] for i in range(48) for m in range(1024) if m.bit_count()==z]
            print(z,sum(a!=0 for a in outputs))
print('All 18 policy outputs verified')
