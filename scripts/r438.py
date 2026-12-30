"""Replay R437 references and independently audit stream allocations."""
import json
import os
from pathlib import Path
import subprocess
import sys
import numpy as np
from r437 import SEEDS, SIZES, draws, quantize, verdict


def streams(seed):
    with np.load(f'results/r437/{seed}.npz') as f:
        assert np.array_equal(f['grid'],draws(seed))
        return [np.concatenate((v,np.concatenate((v[2,:512],v[0,:9488]))[None]))
                for v in (f['grid'],f['A'],f['D'])]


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
    with (root/'runs.jsonl').open('x') as log:
        for seed in SEEDS:
            payload = b''.join(v.tobytes() for group in zip(*streams(seed)) for v in group)
            raw = subprocess.check_output([worker,str(seed)],input=payload)
            for line in raw.decode().splitlines():
                g,r,n,a,t,at,c = line.split()
                print(json.dumps([seed,int(g),int(r),int(n),a,int(t),int(at),int(c)]),file=log)


def report(root):
    runs = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    assert len(runs)==len(SEEDS)*4*len(SIZES)*5*3
    blocks = []
    for seed in SEEDS:
        cells = []
        for g,x in enumerate(streams(seed)[0]):
            keys = [tuple(k) if t[0]>3 and k[1] not in (10,27) else None
                    for t,k in zip(x,quantize(x,'H'))]
            first = next((i for i,key in enumerate(keys,1) if key is not None),0)
            seen = set()
            repeat = 0
            for pos,key in enumerate(keys,1):
                if key is not None:
                    if key in seen:
                        repeat = pos
                        break
                    seen.add(key)
            for n in SIZES:
                times,starts,counts = {},{},{}
                for a,start in dict(D=1,L=first,R=repeat).items():
                    at = start if start<=n else 0
                    suffix = keys[at-1:n] if at else []
                    count = n-len(suffix)+suffix.count(None)+len(set(suffix)-{None})
                    sample = sorted((r,t) for s,h,r,k,b,t,u,c in runs
                                    if (s,h,k,b,u,c)==(seed,g,n,a,at,count) and t>0)
                    assert [r for r,_ in sample]==list(range(5))
                    times[a] = sorted(t for _,t in sample)[2]
                    starts[a],counts[a] = at,count
                assert counts['D']==counts['L']
                assert bool(starts['L'])==any(key is not None for key in keys[:n])
                cells.append(dict(group=g,n=n,ns=times,starts=starts,solves=counts))
        totals = {a:sum(c['ns'][a] for c in cells) for a in 'DLR'}
        blocks.append(dict(seed=seed,totals=totals,ratio=totals['L']/totals['D'],
                           saving=1-totals['L']/totals['R'],cells=cells))
    return dict(within=verdict([b['ratio']<=1.05 for b in blocks]),
                faster=verdict([b['saving']>=.05 for b in blocks]),
                outputs=sum(r[3] for r in runs),blocks=blocks)


if __name__=='__main__':
    root = Path(sys.argv[1])
    if len(sys.argv)>2:
        collect(root,sys.argv[2])
    result = report(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
