"""Actual amortization over distinct synthetic acquisitions."""
from hashlib import sha256
from pathlib import Path
import random
import resource
import struct
import sys
from time import perf_counter_ns as now
from r689 import ROOT,read,save,hybrid,dag_solver


def workload(seed):
    excluded = {r[0] for s in range(68201,68204)
                for r in read(ROOT/f'r689/{s}-dag.json')['rows']}
    rng = random.Random(seed)
    bank = [m for m in range(1<<20) if m.bit_count()==5 and m not in excluded]
    masks = rng.sample(bank,10000)
    return [(m,0 if j%4==0 else rng.randint(1,16)) for j,m in enumerate(masks)]


def run(root,s,arm):
    tasks = workload(s)
    seed = s-800
    key = f'20-19-{seed}'
    cost = 0
    start = now()
    if arm=='dag':
        data = (ROOT/f'r689/{seed}.dag').read_bytes()
        solve = dag_solver(data)
        setup = now()-start
        cost = read(ROOT/'r685'/f'{key}.json')['ns']+read(ROOT/'r686'/f'{key}.json')['ns'][1]
        size = len(data)
    else:
        pool = read(ROOT/'r685'/f'{key}.json')['pool']
        solve,prefix,size,_ = hybrid(pool,16 if arm=='lazy' else int(arm),arm=='lazy')
        setup = now()-start
    digest = sha256()
    rows = []
    fill = {}
    for j,(m,flip) in enumerate(tasks,1):
        trace = []
        def ask(x):
            trace.append(x)
            return ((x&m).bit_count()>=3)!=(len(trace)==flip)
        start = now()
        p = solve(ask)
        assert p==m and 16<=len(trace)<=19
        elapsed = now()-start
        digest.update(struct.pack('<20I',len(trace),*trace,*([0]*(19-len(trace)))))
        rows.append([p,flip,elapsed])
        if arm=='lazy' and j in (100,1000,10000):
            fill[str(j)] = len(prefix)-prefix.count(255)
    save(root/f'{s}-{arm}.json',dict(setup=setup,offline=cost,rows=rows,fill=fill,
         digest=digest.hexdigest(),size=size,peak=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss))


if __name__=='__main__':
    run(Path(sys.argv[1]),int(sys.argv[2]),sys.argv[3])
