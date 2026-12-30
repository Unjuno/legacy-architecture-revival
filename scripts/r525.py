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
ratios = {k:[] for k in sizes}
with tempfile.NamedTemporaryFile() as file,(root/'blocks.jsonl').open('x') as f:
    file.write(data)
    file.flush()
    for seed in range(52501,52522):
        fit = 50901+(seed-52501)%3
        gold = expected[f'multi{fit}',8]
        jobs = {}
        for arm in random.Random(seed).sample(['table','mask'],2):
            p = subprocess.run([folder/arm,'0',f'results/r516/{fit}.bin',str(seed),'8',file.name],
                               capture_output=True,check=True)
            assert p.stdout==gold
            jobs[arm] = {}
            for line in p.stderr.splitlines():
                n,ns,total = map(int,line.split())
                start = 17*sizes.index(n)+9
                assert total==32*sum(sum(gold[start+i::136]) for i in range(8))
                jobs[arm][n] = [ns,total]
        for k in sizes:
            ratios[k].append(jobs['table'][k][0]/jobs['mask'][k][0])
        print(json.dumps(dict(seed=seed,fit=fit,jobs=jobs)),file=f,flush=True)


def stats(values):
    return [sorted(values)[i] for i in (0,5,10,15,20)]


contrast = stats([a/b for a,b in zip(ratios[64],ratios[128])])
out = dict(interaction=contrast,ratios={k:stats(v) for k,v in ratios.items()},
           status='PASS' if contrast[1]>1 else 'FAIL' if contrast[3]<1 else 'UNCERTAIN')
(root/'report.json').write_text(json.dumps(out,indent=2)+'\n')
print(out)
