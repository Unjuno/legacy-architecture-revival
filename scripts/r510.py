"""Build ordinal selectors over a finite superset of R504 graph features."""
import itertools as it
import json
import os
from pathlib import Path
import random
import struct
import subprocess
import sys
from time import perf_counter_ns as now
import numpy as np

root = Path(sys.argv[1])
root.mkdir()
exe = sys.argv[2]
os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
src = Path('results/r509')
rows = [json.loads(line) for line in (src/'runs.jsonl').read_text().splitlines()]
sizes = [2,6,16,64,4,12,32,128]


def domain():
    keys = set()
    for rel in it.combinations_with_replacement(list(it.product((-1,0,1),repeat=2)),6):
        for direct in (-1,0,1):
            u = [a for a,b in rel]+[direct]
            v = [b for a,b in rel]+[-direct]
            x = [abs(sum(u)-sum(v)),int(direct!=0)]
            for side in (-1,1):
                both = rel.count((side,side))
                a,b = u.count(side),v.count(side)
                x.extend([a+b-both,both,abs(a-b)])
            keys.add(tuple(x))
    return sorted(keys)


def stream(seed,arm):
    lines = []
    for row in rows:
        g = [0]*8
        for i,j in row['task']['edges']:
            g[i] |= 1<<j
        expected = row['picks']['switch' if arm==2 else f'multi{seed}']
        lines.append(' '.join(map(str,g+expected)))
    return '\n'.join(lines)+'\n'


start = now()
if len(sys.argv)==5:
    first = 51101
    census = subprocess.check_output([sys.argv[3]],text=True)
    elapsed = now()-start
    (root/'witness.txt').write_text(census)
    lines = census.splitlines()
    ids = [int(line.split()[0]) for line in lines[1:]]
    keys = [tuple((key>>j)&15 for j in range(28,-1,-4)) for key in ids]
    check = subprocess.check_output([sys.argv[4]],text=True).splitlines()
    assert check[0]==lines[0] and ids==list(map(int,check[1:]))
else:
    first = 51001
    keys = domain()
meta = dict(keys=len(keys),domain_ns=now()-start,cpu=list(os.sched_getaffinity(0)),
            host=subprocess.getoutput('grep -m1 "model name" /proc/cpuinfo'),
            MHz=subprocess.getoutput('grep -m1 MHz /proc/cpuinfo'),
            revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,numpy=np.__version__,
            compiler=subprocess.getoutput('g++ --version | head -1'),conversion_ns={})
if first==51101:
    meta.update(census_ns=elapsed,first=first)
assert all(0<=v<16 for x in keys for v in x) and len(keys)<65536
text = ''.join(' '.join(map(str,x))+'\n' for x in keys)
for seed in range(50901,50904):
    with np.load(src/f'{seed}.npz') as net:
        a,b,c,d = [net[f'arr_{i}'] for i in range(4)]
    model = root/f'{seed}.bin'
    model.write_bytes(b''.join(w.astype('<f8').tobytes() for w in (a,b,c,d)))
    start = now()
    scores = []
    for k in sizes:
        x = np.column_stack((keys,np.full(len(keys),np.log2(k))))
        scores.append(np.floor((np.maximum(0,x@a+c)@b+d)*1e10+.5).astype(np.int64).ravel())
    ranks = np.array([np.unique(s,return_inverse=True)[1] for s in scores]).T
    out = b''.join(struct.pack('<I8H',int(''.join(format(v,'x') for v in key),16),*rank)
                   for key,rank in zip(keys,ranks,strict=True))
    meta['conversion_ns'][seed] = now()-start
    (root/f'{seed}.table').write_bytes(out)
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    raw = subprocess.check_output([exe,'0',model,'0'],text=True,input=text)
    native = np.fromstring(raw,sep=' ',dtype=np.int64).reshape(-1,8)
    native_ranks = np.array([np.unique(s,return_inverse=True)[1] for s in native.T]).T
    assert np.array_equal(ranks,native_ranks)
with (root/'blocks.jsonl').open('x') as f:
    blocks = []
    for block in range(first,first+21):
        seed = 50901+(block-first)%3
        results = {}
        for arm in random.Random(block).sample(range(3),3):
            path = root/f'{seed}.{"table" if arm==1 else "bin"}'
            raw = subprocess.check_output([exe,str(arm),path,str(block)],text=True,input=stream(seed,arm))
            results[arm] = list(map(int,raw.split()))
        assert results[0][2]==results[1][2]
        blocks.append([results[i] for i in range(3)])
        print(json.dumps(dict(seed=block,fit=seed,results=results)),file=f,flush=True)
data = np.array(blocks)
ratio = np.sort(data[:,0,0]/data[:,1,0])
peak = np.median(data[:,:,1],axis=0)
small = len(out)<=model.stat().st_size and peak[1]<=peak[0]
status = 'FAIL' if not small or ratio[15]<2 else 'PASS' if ratio[5]>=2 else 'UNCERTAIN'
report = dict(functional='PASS',resource=status,peak_kib=peak.tolist(),bytes=[model.stat().st_size,len(out),0],
              ns=(np.median(data[:,:,0],axis=0)/16384).tolist(),
              ratio=ratio[[0,5,10,15,20]].tolist())
(root/'report.json').write_text(json.dumps(report,indent=2)+'\n')
print(meta,report)
