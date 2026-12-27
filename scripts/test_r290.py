"""Independent totals, rotations and duplicate-control checks."""
import json
import random
from pathlib import Path
from math import isclose
import sys

root = Path(sys.argv[1])
result = json.loads((root/f'{sys.argv[2]}.json').read_text())
arms = 'GJgjcwz'
totals = []
for run in (0,1):
    blocks = []
    with (root/f'run{run}.jsonl').open() as src:
        for i,line in enumerate(src):
            r = json.loads(line)
            if not i%768:
                blocks.append({m+a:0 for m in 'PC' for a in arms})
            rng = random.Random(r['key']+500000000)
            if run:
                rng = random.Random(r['key']+700000000)
            else:
                rng.choices(b'ab',k=4480)
            order = rng.sample(arms,7)
            assert len(r['samples'])==98
            for n,(code,wall,cpu) in enumerate(r['samples']):
                rotation,pos = divmod(n,14)
                assert code[0]=='PC'[(run+i+rotation+pos)%2]
                assert code[1]==order[(rotation+pos//2)%7]
                blocks[-1][code] += wall if sys.argv[2]=='wall' else cpu
    assert len(blocks)==3 and i==2303
    totals.append(blocks)
for mode in 'PC':
    best = student = 0
    for i,block in enumerate(result['blocks']):
        t = {a:sum(run[i][mode+a] for run in totals) for a in arms}
        best += min(t[a] for a in arms[:4])
        student += t['w']
        label = 'direct' if mode=='C' else 'packed'
        assert isclose(block[label+'_duplicate'][0],t['z']/t['w'])
        assert isclose(block[label+'_ratio'][0],t['w']/min(t[a] for a in arms[:4]))
    assert isclose(result['aggregate'][mode]['speed'],best/student)
print('Verified 451584 group timings, duplicate ratios and aggregate speeds')
