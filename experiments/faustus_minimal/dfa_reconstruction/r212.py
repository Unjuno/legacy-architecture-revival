"""Direct slot decoding and learned or empirical tie breaking."""
import json
from pathlib import Path
import sys
from time import perf_counter_ns as clock

import numpy as np
from acquisition import acquire
from r181 import draw, encode


def consensus(body):
    slots = np.column_stack((body[:,:10],(body[:,10,None]>>np.arange(5))&1))
    scores = sum(np.bincount(col)[col] for col in slots.T)
    return scores.argmax()


def assist(body,z):
    slots = z[:50].reshape(10,5)[np.arange(10),body[:,:10]]
    bits = (body[:,10,None]>>np.arange(5))&1
    return (slots.sum(1)+bits@z[50:]).argmax()


def policy(models):
    def choose(rec,pool,trace):
        seed = 18101+(rec['key']//1000-21201)%100
        w,v,b,c = models[seed]
        start = clock()
        first = pool[0,1:].tobytes()
        rec['catalogue'] = dict(model=list(first),ns=clock()-start)
        start = clock()
        x = encode(trace)
        z = np.maximum(x@w+b,0)@v+c
        forward = clock()-start
        start = clock()
        direct = draw(1/(1+np.exp(-z)),None)[0].tobytes()
        rec['direct'] = dict(model=list(direct),ns=clock()-start+forward)
        start = clock()
        body = pool[pool[:,0]==pool[0,0],1:]
        extract = clock()-start
        for name in ('consensus','assisted','zero'):
            start = clock()
            if name=='consensus':
                i = consensus(body)
            else:
                logits = z if name=='assisted' else np.maximum(b,0)@v+c
                i = assist(body,logits.astype(float))
            model = body[i].tobytes()
            elapsed = clock()-start+extract+(forward if name=='assisted' else 0)
            rec[name] = dict(model=list(model),ns=elapsed)
        rec.update(ties=len(body),fit=seed,forward_ns=forward)
    return choose


if __name__=='__main__':
    root = Path(sys.argv[1])
    start = clock()
    models = {}
    for seed in range(18101,18104):
        with np.load(f'results/r181/{seed}.npz') as data:
            models[seed] = tuple(data[f'arr_{j}'] for j in range(4))
    load_ns = clock()-start
    acquire(root,sys.argv[2],21201,40,[i for i in range(189,212) if i!=199],None,
            initial_policy=policy(models))
    with (root/'load.json').open('x') as out:
        json.dump(dict(load_ns=load_ns,bytes_per_fit=sum(a.nbytes for a in models[18101])),out)
