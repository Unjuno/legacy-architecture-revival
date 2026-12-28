"""Separate resident cache effects from snapshot write time."""
import json
from pathlib import Path
import sys
from statistics import median
import numpy as np
from check_r427 import report, verdict
from r427 import main


def analyze(root):
    data = {}
    for k in (0,2000,3000):
        path = root/str(k)
        rows = report(path,True,k,resident=True)
        runs = list(map(json.loads,(path/'runs.jsonl').read_text().splitlines()))
        for row in rows:
            name = str(row['seed'])+'.npz'
            with np.load(path/name) as f, np.load(Path('results/r429')/str(k)/name) as old:
                assert set(f.files)==set(old.files)
                assert all(np.array_equal(f[key],old[key]) for key in f.files)
            cost = row['priced_ns']
            row['resident_exact_saving'] = 1-cost['A'][-1]/min(cost[a][-1] for a in 'BT')
            row['resident_hybrid_saving'] = 1-cost['B'][-1]/cost['A'][-1]
            row['writes_ns'] = {
                a:median(sum(r[7] for r in runs if r[:3]==[row['seed'],rep,a])
                         for rep in range(5)) for a in 'LP'}
        data[k] = rows
    low = [r['resident_exact_saving']>=.05 for r in data[0]]
    high = [r['resident_hybrid_saving']>=.05 and r['relative']<=.01 for r in data[3000]]
    return dict(stable=verdict(low),turnover=verdict(high),
                joint=verdict([a and b for a,b in zip(low,high)]),data=data)


if __name__=='__main__':
    root = Path(sys.argv[1])
    root.mkdir()
    for k in (2000,0,3000):
        main(root/str(k),Path(sys.argv[2]),'LPTAB',k)
    result = analyze(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
