"""Measure initially empty caches on the immutable R435 prefixes."""
import json
import os
from pathlib import Path
import subprocess
import sys
import numpy as np
from r435 import SEEDS, SIZES, quantize, score, verdict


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
            inputs = []
            for size in SIZES:
                with np.load(f'results/r435/{seed}-{size}.npz') as f:
                    inputs.extend(f[k].tobytes() for k in ('grid','A','H'))
            raw = subprocess.check_output([worker,str(seed)],input=b''.join(inputs))
            for line in raw.decode().splitlines():
                size,rep,n,a,ns,solves = line.split()
                print(json.dumps([seed,int(size),int(rep),int(n),a,int(ns),int(solves)]),file=log)


def report(root):
    runs = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    assert len(runs)==3*15*5*3
    blocks = []
    for seed in SEEDS:
        for size in SIZES:
            with np.load(f'results/r435/{seed}-{size}.npz') as f:
                keys = quantize(f['grid'],'H')
                excess = (score(f['grid'],f['H'])-f['opt']).cumsum()
            rows = []
            for n in [1,16,64,256,1024,4096]+([8192] if size==20000 else [])+[size]:
                unique = len(np.unique(keys[:n],axis=0))
                ns = {}
                for a in 'AHD':
                    sample = sorted((r,t) for s,k,r,m,b,t,c in runs
                                    if (s,k,m,b)==(seed,size,n,a) and t>0
                                    and c==(n if a=='A' else unique))
                    assert [r for r,_ in sample]==list(range(5))
                    ns[a] = sorted(t for _,t in sample)[2]
                priced = {a:float(t+(0 if a=='A' else 80000*excess[n-1])) for a,t in ns.items()}
                rows.append(dict(n=n,solves=unique,ns=ns,avoidable_ns=priced,
                                 directory_saving=1-ns['D']/ns['H']))
            def first(a,margin):
                return next((r['n'] for j,r in enumerate(rows) if all(
                    v['ns'][a]<v['ns']['A'] and v['ns'][a]<=(1-margin)*v['ns']['A']
                    for v in rows[j:])),None)
            blocks.append(dict(seed=seed,size=size,rows=rows,
                               first={a:first(a,0) for a in 'HD'},
                               first20={a:first(a,.2) for a in 'HD'}))
    broad = [b for b in blocks if b['size']==20000]
    return dict(dense=verdict([all(r['ns']['H']<=.8*r['ns']['A'] for r in b['rows'][-2:])
                               for b in broad]),
                directory=verdict([b['rows'][1]['directory_saving']>=.2 for b in broad]),
                outputs=sum(r[3] for r in runs),blocks=blocks)


if __name__=='__main__':
    root = Path(sys.argv[1])
    if len(sys.argv)>2:
        collect(root,sys.argv[2])
    result = report(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
