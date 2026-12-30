"""Intervene on one missing priority comparison, with all random branches."""
from pathlib import Path
import json
import sys
import os
import subprocess
from r502 import pairs,closure,extensions,build,evaluate,now

os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
root = Path(sys.argv[1])
root.mkdir()
data = [json.loads(s) for s in Path('results/r502/tasks.jsonl').read_text().splitlines()]
with (root/'branches.jsonl').open('x') as f:
    for idx,t in enumerate(data):
        if t['split']!='test':
            continue
        edges = [tuple(x) for x in t['edges']]
        start = now()
        choices = [(i,j) for i,j in pairs if (i,j) not in edges and (j,i) not in edges]
        pool = extensions(closure(edges))
        masses = [sum(o.index(i)<o.index(j) for o in pool) for i,j in choices]
        selected = min(range(14),key=lambda j:abs(len(pool)-2*masses[j]))
        elapsed = now()-start
        branches = []
        for k,(i,j) in enumerate(choices):
            yes = t['order'].index(i)<t['order'].index(j)
            updated = edges+[(i,j) if yes else (j,i)]
            payload,valid,ns = build('balance',t['d'],updated)
            assert valid
            result = evaluate(payload,dict(t,edges=edges))
            result.update(remaining=masses[k] if yes else len(pool)-masses[k],build_ns=ns)
            branches.append(result)
        print(json.dumps(dict(idx=idx,select_ns=elapsed,masses=masses,selected=selected,
                              branches=branches)),file=f)
(root/'meta.json').write_text(json.dumps(dict(revision=subprocess.getoutput('git rev-parse HEAD'),
    python=sys.version,cpu=list(os.sched_getaffinity(0)),host=subprocess.getoutput('grep -m1 "model name" /proc/cpuinfo'),
    MHz=subprocess.getoutput('grep -m1 MHz /proc/cpuinfo')))+'\n')
