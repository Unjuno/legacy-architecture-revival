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
stride = 44+8*sum(sizes)
assert len(data)==512*stride
rows = []
with tempfile.NamedTemporaryFile() as file,(root/'blocks.jsonl').open('x') as f:
    file.write(data)
    for seed in range(52601,52622):
        fit = 50901+(seed-52601)%3
        gold = expected[f'multi{fit}',8]
        file.seek(len(data))
        byte = index = 0
        for i in range(512):
            start = 17*(8*i+3)
            record = gold[start:start+17]
            file.write(record)
            for j,w in enumerate(record[9:]):
                offset = stride*i+44+8*sum(sizes[:3])+64*j
                index += data[offset:offset+64].index(w)
                byte += w
        file.flush()
        p = subprocess.check_output([folder,f'results/r516/{fit}.bin',file.name,str(seed),'64'])
        jobs = {}
        for line in p.decode().splitlines():
            name,ns,total = line.split()
            assert int(total)==8*(byte if name.endswith('b') else index)
            jobs[name] = [int(ns),int(total)]
        assert len(jobs)==20
        rows.append(jobs)
        print(json.dumps(dict(seed=seed,fit=fit,jobs=jobs)),file=f,flush=True)


def stats(values):
    return [sorted(values)[i] for i in (0,5,10,15,20)]


def ratio(a,b):
    return stats([r[a][0]/r[b][0] for r in rows])


out = {}
for prefix in ('given_fixed_', 'given_dynamic_', 'full_fixed_', 'full_dynamic_'):
    out[prefix] = {a+'/'+b:ratio(prefix+a,prefix+b)
                   for a,b in [('find','ti'),('find','mi'),('ti','mi'),('tb','mb')]}
out['ns_per_task'] = {a:stats([r[a][0]/4096 for r in rows]) for a in sorted(rows[0])}
v = out['given_fixed_']['find/ti']
out['status'] = 'PASS' if v[1]>=1.25 else 'FAIL' if v[3]<1.25 else 'UNCERTAIN'
(root/'report.json').write_text(json.dumps(out,indent=2)+'\n')
print(out['status'])
