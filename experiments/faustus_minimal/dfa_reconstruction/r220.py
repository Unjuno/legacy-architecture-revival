"""Compile legal adaptive triples and benchmark from masks or DFA tables."""
import ctypes as ct
from itertools import product, permutations
import json
from pathlib import Path
import random
import resource
import sys
from time import perf_counter_ns as clock
import numpy as np
from r110_family_generalization import cpu_model_name

root = Path(sys.argv[1])
lib = ct.CDLL(sys.argv[2])
lib.bench.argtypes = [ct.c_int]*4+[ct.c_void_p]*4
lib.bench.restype = ct.c_uint64
names = ('lookup','rule','search','linear')
targets = {r['mask']:r['adaptive'] for r in json.load(open('results/r219/cuts.json'))}


def cuts(mask):
    return [j+1 for j in range(7) if mask>>j&1]


def capacity(plan):
    a,b,c = plan
    return len({(a>>i&1,(c if a>>i&1 else b)>>i&1) for i in range(4)})


def permute(mask,p):
    result = 0
    for c in cuts(mask):
        j = sum(((c>>i)&1)<<k for k,i in enumerate(p))
        if j>=8:
            j ^= 15
        result |= 1<<(j-1)
    return result


start = clock()
lut = np.zeros(128,np.uint16)
for mask in range(1,128):
    options = cuts(mask)
    a,b,c = max(product(options,repeat=3),key=capacity)
    lut[mask] = a+8*b+64*c
compile_ns = clock()-start
masks = np.array(sorted(targets),np.uint8)
assert len(masks)==96
x = np.array([[m>>i&1 for i in range(7)]+[1] for m in targets],float)
labels = np.array([[(int(lut[m])>>j&7)-1 for j in (0,3,6)] for m in targets])
y = np.eye(7)[labels].reshape(-1,21)
orbits = np.array([min(permute(m,p) for p in permutations(range(4))) for m in targets])
assert list(targets)==masks.tolist()


def fit(rows):
    z=x[rows]
    return np.ascontiguousarray(np.linalg.solve(z.T@z+.01*np.eye(8),z.T@y[rows]).T)


def run(inputs,mode,full,w,repeats=1):
    out = np.empty((repeats,len(inputs)),np.uint32)
    ns = lib.bench(mode,full,len(inputs),repeats,inputs.ctypes.data,lut.ctypes.data,
                   w.ctypes.data,out.ctypes.data)
    assert (out==out[0]).all()
    return ns,out[0].tolist()


folds = []
for group in np.unique(orbits):
    train = orbits!=group
    w = fit(train)
    _,codes = run(masks[~train],3,0,w)
    for m,code in zip(masks[~train].tolist(),codes):
        plan = [code>>j&7 for j in (0,3,6)]
        assert set(plan)<=set(cuts(m))
        folds.append(dict(mask=m,orbit=int(group),plan=plan,capacity=capacity(plan),
                          optimal=targets[m],identical=code==int(lut[m])))
start = clock()
weights = fit(slice(None))
fit_ns = clock()-start
tables = np.array([r['tables'] for r in map(json.loads,(root/'inputs.jsonl').open())],np.uint8)
assert tables.shape==(58,4,11) and (tables[:,:,:10]<5).all() and (tables[:,:,10]<32).all()
data = [masks,tables]
reference = [{name:run(inputs,j,full,weights)[1] for j,name in enumerate(names)}
             for full,inputs in enumerate(data)]
with (root/'models.npz').open('xb') as fh:
    np.savez(fh,lut=lut,weights=weights)
with (root/'outputs.json').open('x') as fh:
    json.dump(dict(folds=folds,reference=reference),fh,indent=2)
with (root/'times.jsonl').open('x') as fh:
    for seed in range(22001,22004):
        rng = random.Random(seed)
        for step in range(-1,21):
            for full,inputs in enumerate(data):
                times = {}
                for j in rng.sample(range(4),4):
                    ns,out = run(inputs,j,full,weights,128)
                    assert out==reference[full][names[j]]
                    times[names[j]]=ns
                print(json.dumps(dict(seed=seed,step=step,full=full,ns=times)),file=fh)
with (root/'meta.json').open('x') as fh:
    json.dump(dict(compile_ns=compile_ns,fit_ns=fit_ns,cpu=cpu_model_name(),python=sys.version,
                   numpy=np.__version__,peak_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss),fh,indent=2)
