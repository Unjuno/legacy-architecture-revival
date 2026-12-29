"""Time full native acquisition by stratum, validating against R517."""
from pathlib import Path
import json
import os
import random
import subprocess
import sys
import tempfile
from r517 import fixture,sizes

root = Path(sys.argv[1])
folder = Path(sys.argv[2])
root.mkdir()
os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
            compiler=subprocess.getoutput('g++ --version | head -1'),
            cpu=list(os.sched_getaffinity(0)),hw=subprocess.getoutput('grep -m1 "model name" /proc/cpuinfo'),
            MHz=subprocess.getoutput('grep -m1 MHz /proc/cpuinfo'))
(root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
data,expected,_ = fixture()
arms = ['mlp_table','mlp_mask','levels_table','levels_mask']
rows = []
with tempfile.NamedTemporaryFile() as file,(root/'blocks.jsonl').open('x') as f:
    file.write(data)
    file.flush()
    for seed in range(52801,52822):
        fit = 50901+(seed-52801)%3
        gold = expected[f'multi{fit}',1]
        jobs = {}
        for arm in random.Random(seed).sample(arms,len(arms)):
            selector,exe = arm.split('_')
            level = selector=='levels'
            model = f'results/r{513 if level else 516}/{fit}.bin'
            p = subprocess.run([folder/exe,'3' if level else '0',model,str(seed),'1',file.name],
                               capture_output=True,check=True)
            assert p.stdout==gold
            jobs[arm] = {}
            for line in p.stderr.splitlines():
                n,ns,total = map(int,line.split())
                start = 17*sizes.index(n)+9
                assert total==32*sum(gold[start::136]) and ns>0
                jobs[arm][n] = [ns,total]
            assert set(jobs[arm])==set(sizes)
        rows.append(jobs)
        print(json.dumps(dict(seed=seed,fit=fit,jobs=jobs)),file=f,flush=True)


def stats(values):
    v = sorted(values)
    return [v[i] for i in (0,5,10,15,20)]


cells = {}
for n in sizes:
    times = {a:[r[a][n][0]/16384 for r in rows] for a in arms}
    ratios = {a+'/'+b:stats(x/y for x,y in zip(times[a],times[b]))
              for a,b in [tuple(arms[:2]),tuple(arms[2:]),(arms[0],arms[3]),(arms[1],arms[3])]}
    cells[n] = dict(ns={a:stats(t) for a,t in times.items()},ratios=ratios)
gates = list(cells[64]['ratios'].values())[:2]
status = 'PASS' if min(v[1] for v in gates)>=2 else 'FAIL' if min(v[3] for v in gates)<2 else 'UNCERTAIN'
(root/'report.json').write_text(json.dumps(dict(status=status,cells=cells),indent=2)+'\n')
print(status,cells[64])
