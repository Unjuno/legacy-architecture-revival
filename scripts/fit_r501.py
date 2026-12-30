"""Exact imitation on the complete finite R499 action domain."""
import json
from pathlib import Path
import sys
from time import perf_counter_ns as clock
import numpy as np

root = Path(sys.argv[1])
root.mkdir()
start = clock()
source = Path('results/r500/499.bin').read_bytes()
rows = np.frombuffer(source[194:],np.uint8).reshape(105,35)
y = rows[:,19:].reshape(-1)
assert y.max()==48
assert source[0]==0 and len(source)==3869
skeleton = source[:194]+rows[:,:19].tobytes()
(root/'skeleton.bin').write_bytes(skeleton)
prep = clock()-start
for seed in (501,502,503):
    start = clock()
    rng = np.random.default_rng(seed)
    params = [rng.normal(0,.1,shape).astype('f') for shape in ((105,96),(16,96),(96,49))]
    m,v = [[np.zeros_like(x) for x in params] for _ in range(2)]
    trace = []
    for step in range(601):
        a,b,w = params
        h = np.maximum(a[:,None]+b,0).reshape(-1,96)
        z = h@w
        ix = np.arange(len(y)),y
        target = z[ix].copy()
        z[ix] = -np.inf
        margin = float((target-z.max(axis=1)).min())
        trace.append(margin)
        if margin>=1 or step==600:
            break
        z[ix] = target
        p = np.exp(z-z.max(axis=1,keepdims=True))
        p /= p.sum(axis=1,keepdims=True)
        p[ix] -= 1
        p /= len(y)
        dh = ((p@w.T)*(h>0)).reshape(105,16,96)
        grads = dh.sum(axis=1),dh.sum(axis=0),h.T@p
        for j,g in enumerate(grads):
            m[j] = .9*m[j]+.1*g
            v[j] = .999*v[j]+.001*g*g
            params[j] -= .03*m[j]/(1-.9**(step+1))/(np.sqrt(v[j]/(1-.999**(step+1)))+1e-8)
    fit = clock()-start
    (root/f'{seed}.bin').write_bytes(skeleton+b''.join(x.astype('<f4').tobytes() for x in params))
    info = dict(prep_ns=prep,fit_ns=fit,steps=step,margins=trace,numpy=np.__version__)
    (root/f'{seed}.json').write_text(json.dumps(info)+'\n')
    print(seed,step,margin,fit,flush=True)
