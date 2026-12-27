"""Absent graph rates conditional on missing fitted candidates."""
from collections import Counter
import json
from pathlib import Path
import sys

from scipy.stats import binomtest

rows = list(map(json.loads,(Path(sys.argv[1])/'tasks.jsonl').read_text().splitlines()))
assert len(rows)==384
out = {}
for arm in ('GW','GA','GI','BW','BA','BI'):
    blocks = []
    distances = [r[arm]['distance'] for r in rows]
    for i in range(0,384,128):
        counts = Counter(r[arm]['reason'] for r in rows[i:i+128])
        absent = counts['absent']
        misses = absent+counts['mask_tie']+counts['mask_strict']
        assert misses
        blocks.append(dict(block=30001+i//128,counts=counts,misses=misses,
                           ci99=list(binomtest(absent,misses).proportion_ci(.99,method='exact'))))
    out[arm] = dict(counts=Counter(r[arm]['reason'] for r in rows),
                    distance=Counter(distances),blocks=blocks)
bounds = [b['ci99'] for b in out['GW']['blocks']]
out['decision'] = ('PASS' if all(lo>.9 for lo,hi in bounds) else
                   'FAIL' if all(hi<.9 for lo,hi in bounds) else 'UNCERTAIN')
print(json.dumps(out,indent=2))
