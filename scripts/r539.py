"""Full two-answer acquisition through final live output."""
from pathlib import Path
import json
import os
import random
import statistics
import subprocess
import sys
from scipy.stats import t

root,folder = map(Path,sys.argv[1:])
root.mkdir()
os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
            compiler=subprocess.getoutput('g++ --version | head -1'),
            cpu=list(os.sched_getaffinity(0)),hw=subprocess.getoutput('grep -m1 "model name" /proc/cpuinfo'),
            MHz=subprocess.getoutput('grep -m1 MHz /proc/cpuinfo'))
with (root/'meta.json').open('x') as f:
    print(json.dumps(meta,indent=2),file=f)
import struct
import tempfile
from fixture_r538 import compile_graph


def fixture(f):
    trees = list(map(json.loads,Path('results/r537/trees.jsonl').read_text().splitlines()))
    masks = []
    for i,line in enumerate(Path('results/r509/runs.jsonl').read_text().splitlines()):
        _,m,records = compile_graph(json.loads(line)['task'])
        masks.append(m)
        q,yes,no = trees[i]['tree']
        f.write(struct.pack('<HBBB',len(m),q,no[0],yes[0])+b''.join(records))
    for seed in range(53801,53805):
        rng = random.Random(seed)
        for _ in range(1024):
            i = rng.randrange(512)
            f.write(struct.pack('<HH',i,rng.choice(masks[i])))
            for _ in range(8):
                f.write(bytes(rng.sample(range(256),64)))
    f.flush()


raw = Path('results/r538/expected.bin').read_bytes()
expected = bytes(x for i,x in enumerate(raw) if i%3!=2)
rows = []
with tempfile.NamedTemporaryFile() as source,(root/'blocks.jsonl').open('x') as f:
    fixture(source)
    for seed in range(53911,53932):
        jobs = {}
        arms = [a+str(u) for u in (1,8) for a in ('scan','bucket')]
        for arm in random.Random(seed).sample(arms,4):
            uses = int(arm[-1])
            p = subprocess.run([folder/arm[:-1],source.name,str(seed),str(uses)],capture_output=True,check=True)
            assert p.stdout==expected
            ns,peak,total,packing,size = map(int,p.stderr.split())
            assert total==4*sum(256*raw[j]+raw[j+1] for j in range(0,len(raw),3) if j%24<3*uses)
            jobs[arm] = [ns,peak,total,packing,size]
        rows.append(jobs)
        print(json.dumps(dict(seed=seed,jobs=jobs)),file=f,flush=True)


def stats(v):
    s = sorted(v)
    return [s[i] for i in (0,5,10,15,20)]


ratios = {k:stats(r['scan'+k][0]/r['bucket'+k][0] for r in rows) for k in ('1','8')}
primary = ratios['1']
report = dict(ratios=ratios,ns={a:stats(r[a][0]/16384 for r in rows) for a in arms},
              peak_kib={a:stats(r[a][1] for r in rows) for a in arms},
              packing_ns={a:stats(r[a][3] for r in rows) for a in arms},
              base_bytes=rows[0]['scan1'][4],offset_bytes=5*2*512,
              status='PASS' if primary[1]>=2 else 'FAIL' if primary[3]<2 else 'UNCERTAIN')
(root/'report.json').write_text(json.dumps(report,indent=2)+'\n')
print(report)
