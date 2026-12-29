"""Matched full acquisition including per-rule conversion and repeated service."""
import json
import os
from pathlib import Path
import random
import statistics
import subprocess
import sys
import tempfile
from r517 import fixture

arms = dict(float=0,levels=3,switch=2)
uses = (1,2,4,8)


def summarize(blocks):
    result = {}
    for r in uses:
        def column(mode,arm,k):
            return [b['jobs'][f'{mode}-{arm}-{r}'][k] for b in blocks]
        def ratio(left,right):
            v = sorted(x/y for x,y in zip(column(*left,0),column(*right,0)))
            return [v[i] for i in (0,5,10,15,20)]
        row = {}
        for arm in arms:
            row[arm] = dict(ns=[statistics.median(column(j,arm,0))/16384 for j in (0,1)],
                            peak=[statistics.median(column(j,arm,1)) for j in (0,1)],
                            ratio=ratio((0,arm),(1,arm)))
        row['float_over_levels'] = ratio((1,'float'),(1,'levels'))
        result[str(r)] = row
    gate = result['8']['float']['ratio']
    result['status'] = 'PASS' if gate[1]>=1.25 else 'FAIL' if gate[3]<1.25 else 'UNCERTAIN'
    return result


def run(root,binaries,first=51901):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
                compiler=subprocess.getoutput('g++ --version | head -1'),
                cpu=list(os.sched_getaffinity(0)),hw=subprocess.getoutput('grep -m1 "model name" /proc/cpuinfo'),
                MHz=subprocess.getoutput('grep -m1 MHz /proc/cpuinfo'))
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    data,expected,gold = fixture()
    assert Path('results/r517/gold.bin').read_bytes()==gold
    for name in ['switch','multi50901','multi50902','multi50903']:
        full = expected[name,8]
        assert Path(f'results/r517/{name}.bin').read_bytes()==full
        for r in (2,4):
            partial = full.copy()
            for j in range(r,8):
                partial[9+j::17] = bytes(4096)
            expected[name,r] = partial
    sums = {(name,r):4*sum(sum(v[i::17]) for i in range(9,9+r)) for (name,r),v in expected.items()}
    jobs = [(m,a,r) for m in (0,1) for a in arms for r in uses]
    blocks = []
    with tempfile.NamedTemporaryFile() as file, (root/'blocks.jsonl').open('x') as f:
        file.write(data)
        file.flush()
        for seed in range(first,first+21):
            fit = 50901+(seed-first)%3
            results = {}
            for mode,arm,r in random.Random(seed).sample(jobs,len(jobs)):
                path = dict(float=f'results/r516/{fit}.bin',levels=f'results/r513/{fit}.bin',
                            switch='/dev/null')[arm]
                name = 'switch' if arm=='switch' else f'multi{fit}'
                p = subprocess.run([binaries[mode],str(arms[arm]),path,str(seed),str(r),file.name],
                                   capture_output=True,check=True)
                assert p.stdout==expected[name,r],(mode,fit,arm,r)
                v = list(map(int,p.stderr.split()))
                assert v[2]==sums[name,r]
                results[f'{mode}-{arm}-{r}'] = v
            blocks.append(dict(seed=seed,fit=fit,jobs=results))
            print(json.dumps(blocks[-1]),file=f,flush=True)
    report = summarize(blocks)
    (root/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report['status'],report['8'])


if __name__=='__main__':
    run(Path(sys.argv[1]),sys.argv[2:4])
