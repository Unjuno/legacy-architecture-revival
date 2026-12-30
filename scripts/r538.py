"""Matched service measurements with complete byte replay."""
from pathlib import Path
import json
import os
import random
import statistics
import subprocess
import sys
from scipy.stats import t

root,source,folder = map(Path,sys.argv[1:])
os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
            compiler=subprocess.getoutput('g++ --version | head -1'),
            cpu=list(os.sched_getaffinity(0)),hw=subprocess.getoutput('grep -m1 "model name" /proc/cpuinfo'),
            MHz=subprocess.getoutput('grep -m1 MHz /proc/cpuinfo'))
with (root/'meta.json').open('x') as f:
    print(json.dumps(meta,indent=2),file=f)
raw = (root/'expected.bin').read_bytes()
assert len(raw)==32768*3
expected = bytes(x for i,x in enumerate(raw) if i%3!=2)
total = 4*(256*sum(raw[::3])+sum(raw[1::3]))
arms = ['direct','shared']
rows = []
with (root/'blocks.jsonl').open('x') as f:
    for seed in range(53811,53832):
        jobs = {}
        for arm in random.Random(seed).sample(arms,2):
            p = subprocess.run([folder/arm,source,str(seed)],capture_output=True,check=True)
            if seed==53811:
                with (root/(arm+'.bin')).open('xb') as out:
                    out.write(p.stdout)
            assert p.stdout==expected
            ns,peak,checksum = map(int,p.stderr.split())
            assert checksum==total and ns>0 and peak>0
            jobs[arm] = [ns,peak,checksum]
        rows.append(jobs)
        print(json.dumps(dict(seed=seed,jobs=jobs)),file=f,flush=True)


def stats(values):
    v = sorted(values)
    return [v[i] for i in (0,5,10,15,20)]


tasks = [json.loads(s) for s in (root/'tasks.jsonl').read_text().splitlines()]
correct = [int(w==g) for w,g in zip(raw[1::3],raw[2::3])]
scores = [sum(correct[i:i+8])/8 for i in range(0,len(correct),8)]
acc = statistics.mean(scores)
rad = t.ppf(.975,len(scores)-1)*statistics.stdev(scores)/len(scores)**.5
ratio = stats(r['direct'][0]/r['shared'][0] for r in rows)
report = dict(accuracy=acc,radius=rad,live=sum(q>0 for q in raw[::3])/32768,
              pre_asks=statistics.mean(r['asks'] for r in tasks),
              packed_mean=statistics.mean(10*r['orders'] for r in tasks),
              acquisition_ns=statistics.median(r['ns'] for r in tasks),
              ns={a:stats(r[a][0]/131072 for r in rows) for a in arms},
              peak_kib={a:stats(r[a][1] for r in rows) for a in arms},ratio=ratio,
              speed='PASS' if ratio[1]>=2 else 'FAIL' if ratio[3]<2 else 'UNCERTAIN',
              quality='PASS' if acc-rad>=.99 else 'FAIL' if acc+rad<.99 else 'UNCERTAIN')
with (root/'report.json').open('x') as f:
    print(json.dumps(report,indent=2),file=f)
print(report)
