"""Independent full expansion for both choices with paired observation noise."""
from pathlib import Path
import sys
from test_r285 import check, exclusions, five_targets, load, records

root = Path(sys.argv[1])
lib = load(sys.argv[2])
seen = exclusions('r282',('r280','r281','r282','r282_retry'))
seen.update(tuple(r['gold'][0]) for r in records('results/r285/inputs.jsonl'))
rows = zip(*(records(root/k/'inputs.jsonl') for k in 'BX'),strict=True)
for seed in range(28601,28604):
    stream = five_targets(seed,seen)
    for i in range(768):
        t,a = next(stream)
        b,x = next(rows)
        assert b['truth']==x['truth'] and b['trace'][:40]==x['trace'][:40]
        for j,r in enumerate((b,x)):
            assert r['source']==seed*10000+i and r['key']==(seed+10100)*1000+i
            assert r['gold']==[list(t),a]
            check(lib,r,weighted=bool(j))
assert next(rows,None) is None
print('Verified 4608 complete builds')
