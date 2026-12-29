"""Decode every reachable feature, then run the R510 paired native protocol."""
import json
from pathlib import Path
import subprocess
import os
import random
import sys
import numpy as np

root = Path(sys.argv[1])
root.mkdir()
exe = sys.argv[2]
control = sys.argv[3] if len(sys.argv)>3 else None
first = 51501 if control else 51401
os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
src = Path('results/r513')
levels = np.loadtxt(src/'levels.txt',dtype=np.int64)
assert levels.shape==(693,25)
keys = (levels[:,0,None]>>np.arange(28,-1,-4))&15
text = ''.join(' '.join(map(str,x))+'\n' for x in keys)
tasks = [json.loads(s) for s in Path('results/r509/runs.jsonl').read_text().splitlines()]
paths = {}
for i in range(3):
    seed = 50901+i
    paths[seed] = [Path(f'results/r511/{seed}.bin'),src/f'{seed}.bin',Path('/dev/null')]
    for binary in ([exe,control] if control else [exe]):
        raw = subprocess.check_output([binary,'3',paths[seed][1],'0'],text=True,input=text)
        assert np.array_equal(np.fromstring(raw,sep=' ',dtype=int).reshape(-1,8),levels[:,1+8*i:9+8*i])
meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),cpu=list(os.sched_getaffinity(0)),
            hw=subprocess.getoutput('grep -m1 "model name" /proc/cpuinfo'),
            MHz=subprocess.getoutput('grep -m1 MHz /proc/cpuinfo'),python=sys.version,numpy=np.__version__,
            compiler=subprocess.getoutput('g++ --version | head -1'),decoded=levels[:,1:].size)
(root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')


def stream(name):
    for t in tasks:
        edges = [0]*8
        for a,b in t['task']['edges']:
            edges[a] |= 1<<b
        yield ' '.join(map(str,edges+t['picks'][name]))+'\n'


blocks = []
with (root/'blocks.jsonl').open('x') as f:
    for block in range(first,first+21):
        seed = 50901+(block-first)%3
        row = {}
        jobs = 6 if control else 3
        for job in random.Random(block).sample(range(jobs),jobs):
            j = job%3
            arm = [0,3,2][j]
            name = 'switch' if j==2 else f'multi{seed}'
            out = subprocess.check_output([exe if job<3 else control,str(arm),paths[seed][j],str(block)],
                                          input=''.join(stream(name)),text=True)
            row[job] = list(map(int,out.split()))
            assert row[job][2]==4*sum(sum(t['picks'][name]) for t in tasks)
        blocks.append([row[j] for j in range(jobs)])
        print(json.dumps(dict(seed=block,fit=seed,results=row)),file=f,flush=True)
a = np.array(blocks)
ratio = np.sort(a[:,0,0]/a[:,1,0])
peak = np.median(a[:,:,1],axis=0)
sizes = [p[1].stat().st_size for p in paths.values()]
small = max(sizes)+144<=2824 and peak[1]<=peak[0]
status = 'FAIL' if not small or ratio[15]<2 else 'PASS' if ratio[5]>=2 else 'UNCERTAIN'
report = dict(functional='PASS',resource=status,peak_kib=peak.tolist(),bytes=sizes,coeff_bytes=144,
              ns=(np.median(a[:,:,0],axis=0)/16384).tolist(),ratio=ratio[[0,5,10,15,20]].tolist())
if control:
    report['scan_ratio'] = np.sort(a[:,3,0]/a[:,4,0])[[0,5,10,15,20]].tolist()
    report['scan_over_word'] = np.sort(a[:,4,0]/a[:,1,0])[[0,5,10,15,20]].tolist()
(root/'report.json').write_text(json.dumps(report,indent=2)+'\n')
print(report)
