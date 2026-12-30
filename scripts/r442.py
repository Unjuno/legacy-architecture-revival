"""Audit bounded replacement and compare R441 resident service paths."""
from collections import OrderedDict
import heapq
import json
import os
from pathlib import Path
import subprocess
import sys
import numpy as np
from r440 import N, SEEDS, verdict, quantize, score


def source(seed,order):
    return Path('results/r441')/order/f'{seed}.npz'


def collect(root,worker,packed=False):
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
            for order in ('SM' if seed==44002 else 'MS'):
                with np.load(source(seed,order)) as f:
                    parts = [f['grid'],np.unpackbits(f['tape'],axis=1),f['L'],f['T']]
                    parts.extend(f[a+str(j)] for a in 'LT' for j in range(4))
                args = [worker,str(seed),f'results/r419/80-{seed-2090}.txt']
                if packed:
                    args.append(str(root/f'{seed}{order}.bin'))
                raw = subprocess.check_output(args,
                                              input=b''.join(v.tobytes() for v in parts))
                for line in raw.decode().splitlines():
                    r,a,*values = line.split()
                    print(json.dumps([seed,order,int(r),a,*map(int,values)]),file=log,flush=True)


def minimum_misses(keys,capacity):
    """Offline diagnostic. Bypasses are removed before replacement."""
    use = {}
    nxt = [len(keys)]*len(keys)
    for i in reversed(range(len(keys))):
        k = keys[i]
        nxt[i] = use.get(k,len(keys))
        use[k] = i
    queue,live = [],{}
    misses = 0
    for i,k in enumerate(keys):
        if k not in live:
            misses += 1
            if len(live)==capacity:
                while True:
                    neg,victim = heapq.heappop(queue)
                    if live.get(victim)==-neg:
                        del live[victim]
                        break
        live[k] = nxt[i]
        heapq.heappush(queue,(-nxt[i],k))
    return misses


def occupancy(x):
    keys = quantize(x,'H')
    history,cache = [],OrderedDict()
    counts = []
    seen = set()
    bypass = misses = evictions = 0
    for i,(t,k) in enumerate(zip(x,keys),1):
        if t[0]<=3 or k[1] in (10,27):
            bypass += 1
        else:
            key = tuple(k)
            seen.add(key)
            history.append(key)
            if key in cache:
                cache.move_to_end(key)
            else:
                if len(cache)==1800:
                    cache.popitem(last=False)
                    evictions += 1
                cache[key] = None
                misses += 1
        if i%N==0:
            counts.append(dict(bypass=bypass,L=bypass+len(seen),E=bypass+misses,T=0,
                               evictions=evictions))
    bound = minimum_misses(history,1800)+bypass
    assert counts[-1]['L']<=bound<=counts[-1]['E']
    return counts,bound


def report(root):
    runs = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    assert len(runs)==216
    train = json.loads(Path('results/r419/meta.json').read_text())['fits']
    blocks = []
    for seed in SEEDS:
        h = next(z for z in train if z['n']==80 and z['seed']==seed-2090)
        for order in 'MS':
            with np.load(source(seed,order)) as f:
                x,opt = f['grid'],f['opt']
                counts,bound = occupancy(x)
                gaps = {a:score(x,f[a])-opt for a in 'LT'}
            gaps['E'] = gaps['L']
            arms = {}
            for a,gap in gaps.items():
                assert gap.min()>-1e-9
                times = []
                for rep in range(3):
                    rows = sorted(r[4:] for r in runs if r[:4]==[seed,order,rep,a])
                    assert [r[0] for r in rows]==list(range(4))
                    for s,u,t,c,e,size in rows:
                        assert t>0 and (u>0)==(s==0) and c==counts[s][a]
                        assert e==(counts[s]['evictions'] if a=='E' else 0)
                        if a=='T':
                            assert size==h['bytes']
                        if a=='E':
                            assert 1800*164+2*11505<=size<=321448
                    times.append(np.cumsum([r[1]+r[2] for r in rows]))
                training = sum(h[k] for k in ('teacher_ns','fit_ns','pack_ns')) if a=='T' else 0
                cpu = np.median(times,axis=0)+training
                priced = cpu+80000*gap.reshape(4,N).sum(axis=1).cumsum()
                arms[a] = dict(bytes=size,cpu_ns=cpu.astype(int).tolist(),avoidable_ns=priced.tolist(),
                               total_ns=(priced+80000*opt.reshape(4,N).sum(axis=1).cumsum()).tolist(),
                               mean=float(np.mean(gap/opt)))
            saving = 1-arms['E']['avoidable_ns'][-1]/arms['T']['avoidable_ns'][-1]
            blocks.append(dict(seed=seed,order=order,counts=counts,minimum_solves=bound,
                               arms=arms,saving=saving,passed=saving>=.05 and arms['E']['mean']<=.01))
    return dict(status={o:verdict([b['passed'] for b in blocks if b['order']==o]) for o in 'MS'},
                blocks=blocks)


if __name__=='__main__':
    root = Path(sys.argv[1])
    if len(sys.argv)>2:
        collect(root,sys.argv[2])
    result = report(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
