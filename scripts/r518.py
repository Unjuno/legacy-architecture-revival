"""Matched lookup diagnostic, offline index provision excluded from measured scope."""
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import tempfile
from r517 import fixture

root = Path(sys.argv[1])
root.mkdir()
os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
data,expected,_ = fixture()
meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),cpu=list(os.sched_getaffinity(0)),
            compiler=subprocess.getoutput('g++ --version | head -1'),python=sys.version,
            hw=subprocess.getoutput('grep -m1 "model name" /proc/cpuinfo'),
            MHz=subprocess.getoutput('grep -m1 MHz /proc/cpuinfo'))
(root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
ratios = {1:[],8:[]}
with (root/'blocks.jsonl').open('x') as f:
    for seed in range(51801,51822):
        fit = 50901+(seed-51801)%3
        name = f'multi{fit}'
        with tempfile.NamedTemporaryFile() as file:
            file.write(data)
            file.write(expected[name,8][8::17])
            file.flush()
            row = {1:{},8:{}}
            jobs = random.Random(seed).sample([(r,a) for r in row for a in (0,4)],4)
            for r,a in jobs:
                p = subprocess.run([sys.argv[2],str(a),f'results/r516/{fit}.bin',str(seed),str(r),file.name],
                                   check=True,capture_output=True)
                ref = expected[name,r]
                assert p.stdout==ref
                row[r][a] = list(map(int,p.stderr.split()))
                assert row[r][a][2]==4*sum(sum(ref[i::17]) for i in range(9,9+r))
            for r in row:
                ratios[r].append(row[r][0][0]/row[r][4][0])
            print(json.dumps(dict(seed=seed,fit=fit,order=jobs,times=row)),file=f,flush=True)
report = {r:[sorted(v)[i] for i in (0,5,10,15,20)] for r,v in ratios.items()}
report['status'] = 'PASS' if report[8][3]<2 else 'FAIL' if report[8][1]>=2 else 'UNCERTAIN'
(root/'report.json').write_text(json.dumps(report,indent=2)+'\n')
print(report)
