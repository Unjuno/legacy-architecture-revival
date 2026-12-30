"""Schedule synthesis for a known two-rate channel and a fixed probe order."""
import gzip
import json
import os
from pathlib import Path
import random
import subprocess
import sys
from time import perf_counter_ns as clock
import numpy as np
import sklearn
from sklearn.neural_network import MLPClassifier

STATES = [(n,e) for n in range(10) for e in range(2) if e<=n and n-e<9]
INDEX = {s:i for i,s in enumerate(STATES)}
NODES = [(h,INDEX[s]) for h in range(1,1024)
         if (s:=(h.bit_length()-1,h.bit_count()-1)) in INDEX]
CAP = np.array([10-n for n,e in STATES])
MASK = np.arange(10)[None,:]<CAP[:,None]
SCALE = [100**k for k in range(11)]


def solve(spec,fixed=None):
    """Integer Bellman costs scaled by 100**remaining in tenths of a probe."""
    short,long,price = spec
    policy = [0]*len(STATES)
    v = {}
    for n,e in reversed(STATES):
        zero,one = 1,0
        best = None
        for k in range(1,11-n):
            rate = short if n+k<=8 else long
            zero,one = zero*(100-rate),one*(100-rate)+zero*rate
            if fixed is not None and n and k!=fixed[INDEX[n,e]]:
                continue
            cost = (10*k+price)*SCALE[10-n]+zero*v.get((n+k,e),0)+one*v.get((n+k,e+1),0)
            if best is None or cost<best:
                best = cost
                policy[INDEX[n,e]] = k
        v[n,e] = best
    return policy,v[0,0]/(10*SCALE[10])


def compile_slots(slots):
    if len(slots)!=len(STATES) or any(type(k)!=int or not 1<=k<=10-n
                                      for k,(n,e) in zip(slots,STATES)):
        raise ValueError('invalid slot')
    out = bytearray(1024)
    for h,i in NODES:
        out[h] = slots[i]
    return bytes(out)


def specs():
    seen = set()
    for seed in range(41600,41604):
        rng = random.Random(seed)
        for _ in range(2048 if seed==41600 else 128):
            while True:
                s,l = sorted(rng.sample(range(1,36),2),reverse=seed!=41600)
                spec = s,l,rng.randint(1,30)
                if spec not in seen:
                    seen.add(spec)
                    yield spec
                    break


def build(spec,arm,net,x,y):
    if arm=='D':
        return solve(spec)[0]
    if arm=='F':
        return CAP.tolist()
    z = np.array(spec)/[35.,35.,30.]
    if arm=='K':
        return y[np.square(x-z).sum(1).argmin()].tolist()
    a,b,c,d = net
    scores = (np.maximum(z@a+c,0)@b+d).reshape(-1,10)
    slots = (1+np.where(MASK,scores,-np.inf).argmax(1)).tolist()
    return solve(spec,slots)[0] if arm=='H' else slots


def main(root):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    meta = dict(cpu=subprocess.getoutput("grep -m1 'model name' /proc/cpuinfo"),affinity=cpu,
                revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
                numpy=np.__version__,sklearn=sklearn.__version__,fits=[])
    tick = clock()
    tasks = list(specs())
    x = np.array(tasks[:2048])/[35.,35.,30.]
    meta['spec_ns'] = clock()-tick
    tick = clock()
    y = np.array([solve(t)[0] for t in tasks[:2048]])
    labels = np.eye(10,dtype=int)[y-1].reshape(len(x),-1)
    meta['labels_ns'] = clock()-tick
    np.savez(root/'training.npz',spec=tasks[:2048],slots=y)
    nets = {}
    for seed in range(41611,41614):
        tick = clock()
        model = MLPClassifier((64,),max_iter=80,batch_size=64,random_state=seed,
                              n_iter_no_change=81,tol=0).fit(x,labels)
        elapsed = clock()-tick
        net = (*model.coefs_,*model.intercepts_)
        nets[seed] = net
        np.savez(root/f'{seed}.npz',*net)
        meta['fits'].append(dict(seed=seed,fit_ns=elapsed,bytes=sum(t.nbytes for t in net),
                                 loss=model.loss_curve_))
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    with gzip.open(root/'tasks.jsonl.gz','xt') as dst:
        for i,t in enumerate(tasks[2048:]):
            rng = random.Random(416000+i)
            runs = []
            for seed,net in nets.items():
                for rep in range(3):
                    for arm in rng.sample('DFKMH',5):
                        start = clock()
                        slots = build(t,arm,net,x,y)
                        table = compile_slots(slots)
                        ns = clock()-start
                        runs.append([seed,rep,arm,slots,ns])
            print(json.dumps(dict(spec=t,seed=41601+i//128,runs=runs)),file=dst)


if __name__=='__main__':
    main(Path(sys.argv[1]))
