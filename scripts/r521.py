"""Vectorized neural control with fixed operation order."""
from pathlib import Path
import json
import os
import random
from statistics import median
import subprocess
import sys
import tempfile
from r517 import fixture

arms = ('direct','table','levels')


def report(rows):
    def ratio(a,b):
        s = sorted(row['jobs'][a][0]/row['jobs'][b][0] for row in rows)
        return [s[i] for i in (0,13,20,27,40)]
    primary = ratio('table','levels')
    return dict(selector=primary,executor=ratio('direct','table'),
                ns={a:median(row['jobs'][a][0] for row in rows)/16384 for a in arms},
                peak={a:median(row['jobs'][a][1] for row in rows) for a in arms},
                status='PASS' if primary[1]>=2 else 'FAIL' if primary[3]<2 else 'UNCERTAIN')


def run(root,folder):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
                compiler=subprocess.getoutput('g++ --version | head -1'),
                cpu=list(os.sched_getaffinity(0)),hw=subprocess.getoutput('grep -m1 "model name" /proc/cpuinfo'),
                MHz=subprocess.getoutput('grep -m1 MHz /proc/cpuinfo'))
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    keys = [int(line.split()[0]) for line in Path('results/r513/levels.txt').read_text().splitlines()]
    text = ''.join(' '.join(str(key>>i&15) for i in range(28,-1,-4))+'\n' for key in keys)
    for fit in range(50901,50904):
        output = subprocess.check_output([folder/'scores','0',f'results/r516/{fit}.bin','0'],
                                         input=text,text=True)
        assert output.split()==Path(f'results/r516/{fit}.txt').read_text().split()
    data,expected,_ = fixture()
    rows = []
    with tempfile.NamedTemporaryFile() as file, (root/'blocks.jsonl').open('x') as f:
        file.write(data)
        file.flush()
        for seed in range(52101,52142):
            fit = 50901+(seed-52101)%3
            jobs = {}
            target = expected[f'multi{fit}',8]
            for arm in random.Random(seed).sample(arms,3):
                levels = arm=='levels'
                model = f"results/r{513 if levels else 516}/{fit}.bin"
                exe = folder/('direct' if arm=='direct' else 'table')
                p = subprocess.run([exe,'3' if levels else '0',model,str(seed),'8',file.name],
                                   check=True,capture_output=True)
                assert p.stdout==target
                jobs[arm] = list(map(int,p.stderr.split()))
                assert jobs[arm][2]==4*sum(sum(target[i::17]) for i in range(9,17))
            rows.append(dict(seed=seed,fit=fit,jobs=jobs))
            print(json.dumps(rows[-1]),file=f,flush=True)
    result = report(rows)
    (root/'report.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)


if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]))
