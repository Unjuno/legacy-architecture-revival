"""Extend the R425 independent trace and price checks with stage medians."""
import json
from pathlib import Path
from statistics import median
import sys
from check_r425 import report, verdict


def analyze(root):
    rows = report(root,compact=True)['results']
    runs = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    stages = (root/'resize.txt').read_text().splitlines()
    for run,line in zip(runs,stages,strict=True):
        rep,arm,ns = line.split()
        assert [int(rep),arm]==run[1:3] and 0<=int(ns)<=run[3]
        run.append(int(ns))
    blocks = []
    for row in rows:
        arms = row['arms']
        for a,v in arms.items():
            samples = [r for r in runs if r[0]==row['seed'] and r[2]==a]
            v['resize_ns'] = median(r[5] for r in samples)
            v['online_ns'] = median(r[4] for r in samples)
        c = arms['C']
        speed = 1-c['session_ns']/arms['H']['session_ns']
        saving = 1-c['cost_ns']/min(arms[a]['cost_ns'] for a in 'LTM')
        blocks.append(dict(seed=row['seed'],arms=arms,session_saving=speed,
                           cost_saving=saving,session_pass=speed>=.1,
                           cost_pass=saving>=.05 and c['relative']<=.01))
    return dict(session=verdict([b['session_pass'] for b in blocks]),
                cost=verdict([b['cost_pass'] for b in blocks]),blocks=blocks)


if __name__=='__main__':
    root = Path(sys.argv[1])
    data = analyze(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(data,indent=2),file=f)
