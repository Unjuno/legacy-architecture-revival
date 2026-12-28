"""Audit causal switches and compare with fixed and hindsight costs."""
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import numpy as np
from r435 import quantize, score, verdict

SEEDS = range(43701,43704)
ARMS = 'ADNR'
SIZES = (32,512,4096,10000)


def draws(seed):
    rng = np.random.Generator(np.random.PCG64(seed))
    return np.array([rng.uniform(lo,hi,(10000,3)) for lo,hi in
                     [([1,1,1],[35,35,30]),([3,1,20],[5,5,30]),([1,1,1],[3,35,30])]])


def collect(root,worker):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    meta = dict(affinity=cpu,python=sys.version,numpy=np.__version__,
                cpu=subprocess.getoutput("grep -m1 'model name' /proc/cpuinfo"),
                clock=subprocess.getoutput("grep -m1 MHz /proc/cpuinfo"),
                revision=subprocess.getoutput('git rev-parse HEAD'),
                gcc=subprocess.getoutput('g++ -dumpfullversion'))
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    with (root/'runs.jsonl').open('x') as dst:
        for seed in SEEDS:
            x = draws(seed)
            proc = subprocess.run([worker,str(seed)],input=x.tobytes(),capture_output=True,check=True)
            src = io.BytesIO(proc.stdout)
            opt,exact,half = [],[],[]
            for _ in x:
                opt.append(np.frombuffer(src.read(80000),'<f8'))
                for v in (exact,half):
                    v.append(np.frombuffer(src.read(1580000),'u1').reshape(-1,158))
            assert not src.read()
            np.savez_compressed(root/f'{seed}.npz',grid=x,opt=opt,A=exact,D=half)
            for line in proc.stderr.decode().splitlines():
                g,r,n,a,t,at,solves = line.split()
                print(json.dumps([seed,int(g),int(r),int(n),a,int(t),int(at),int(solves)]),file=dst)


def report(root):
    runs = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    assert len(runs)==len(SEEDS)*3*len(ARMS)*len(SIZES)*5
    blocks = []
    for seed in SEEDS:
        cells = []
        with np.load(root/f'{seed}.npz') as f:
            assert np.array_equal(f['grid'],draws(seed))
            for g,x in enumerate(f['grid']):
                opt = f['opt'][g]
                assert np.max(abs(score(x,f['A'][g])-opt))<1e-9
                projected = quantize(x,'H')
                gap = score(x,f['D'][g])/opt-1
                assert gap.min()>-1e-9
                keys = [tuple(k) if t[0]>3 and k[1] not in (10,27) else None
                        for t,k in zip(x,projected)]
                seen = set()
                first = 0
                for pos,key in enumerate(keys,1):
                    if key is None:
                        continue
                    if key in seen:
                        first = pos
                        break
                    seen.add(key)
                for n in SIZES:
                    times,starts,counts = {},{},{}
                    for a,start in dict(A=0,D=1,N=65,R=first).items():
                        at = start if start<=n else 0
                        suffix = keys[at-1:n] if at else []
                        count = n-len(suffix)+suffix.count(None)+len(set(suffix)-{None})
                        sample = sorted((r,t) for s,h,r,k,b,t,u,c in runs
                                        if (s,h,k,b,u,c)==(seed,g,n,a,at,count) and t>0)
                        assert [r for r,_ in sample]==list(range(5))
                        times[a] = sorted(t for _,t in sample)[2]
                        starts[a],counts[a] = at,count
                    peak = max(0,float(gap[starts['R']-1:n].max())) if starts['R'] else 0
                    cells.append(dict(group=g,n=n,ns=times,starts=starts,solves=counts,peak=peak))
        totals = {a:sum(c['ns'][a] for c in cells) for a in ARMS}
        hindsight = sum(min(c['ns']['A'],c['ns']['D']) for c in cells)
        peak = max(c['peak'] for c in cells)
        blocks.append(dict(seed=seed,totals=totals,hindsight=hindsight,peak=peak,
                           ratio=totals['R']/hindsight,saving=1-totals['R']/min(totals['A'],totals['D']),
                           cells=cells))
    return dict(near_best=verdict([b['ratio']<=1.1 and b['peak']<=.01 for b in blocks]),
                fixed=verdict([b['saving']>=.05 for b in blocks]),
                outputs=sum(r[3] for r in runs),blocks=blocks)


if __name__=='__main__':
    root = Path(sys.argv[1])
    if len(sys.argv)>2:
        collect(root,sys.argv[2])
    result = report(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
