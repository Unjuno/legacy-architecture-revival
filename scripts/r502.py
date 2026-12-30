"""Inverse signed priority synthesis with incomplete demonstrations."""
import itertools as it
import json
import os
from pathlib import Path
import random
import subprocess
import sys
from time import perf_counter_ns as now
import warnings

import numpy as np
import sklearn
from sklearn.neural_network import MLPRegressor
from sklearn.exceptions import ConvergenceWarning
from r470 import priority

axes = tuple(range(8))
pairs = list(it.combinations(axes,2))


def conflict(d,i,j):
    q = [0]*8
    q[i],q[j] = d[i],-d[j]
    return q


def tasks():
    rng = random.Random(50200)
    words = list(it.product((-1,1),repeat=8))
    rng.shuffle(words)
    for f,word in enumerate(words):
        split = 'train' if f<160 else 'dev' if f<192 else 'test'
        seen = set()
        while len(seen)<(16 if split=='train' else 4):
            order = tuple(rng.sample(axes,8))
            if order in seen:
                continue
            seen.add(order)
            target = order,word
            d = [priority([int(k==j) for k in axes],target)-1 for j in axes]
            edges = []
            for i,j in rng.sample(pairs,14):
                edges.append((i,j) if priority(conflict(d,i,j),target)==2 else (j,i))
            groups = [rng.sample(range(256),6) for _ in range(16)] if split!='train' else []
            yield dict(family=f,split=split,order=order,d=d,edges=edges,groups=groups)


def closure(edges):
    g = [set() for _ in axes]
    for i,j in edges:
        g[i].add(j)
    for k in axes:
        for s in g:
            if k in s:
                s.update(g[k])
    return g


def features(edges):
    g = closure(edges)
    rows = []
    for i in axes:
        before = {k for k in axes if i in g[k]}
        rows.append([sum(b==i for a,b in edges),sum(a==i for a,b in edges),
                     len(before),len(g[i]),sum(len(g[k]) for k in before),
                     sum(len(g[k]) for k in g[i])])
    return np.array(rows,dtype=float)/8


def extensions(g):
    pred = [sum(1<<j for j in axes if i in g[j]) for i in axes]
    def visit(mask,path):
        if mask==255:
            yield path
        for i in axes:
            if not mask>>i&1 and not pred[i]&~mask:
                yield from visit(mask|1<<i,path+(i,))
    return list(visit(0,()))


def build(name,d,edges,net=None):
    start = now()
    available = list(axes)
    if name=='raw':
        score = [sum((b==i)-(a==i) for a,b in edges) for i in axes]
    elif name=='balance':
        g = closure(edges)
        score = [sum(i in s for s in g)-len(g[i]) for i in axes]
    elif name=='mean':
        pool = extensions(closure(edges))
        score = [sum(o.index(i) for o in pool) for i in axes]
    else:
        score = net.predict(features(edges))
    if name=='assist':
        order = []
        while available:
            i = min((i for i in available if all(a not in available for a,b in edges if b==i)),
                    key=score.__getitem__)
            order.append(i)
            available.remove(i)
    else:
        order = sorted(available,key=score.__getitem__)
    assert sorted(order)==list(axes) and all(x in (-1,1) for x in d)
    valid = all(order.index(a)<order.index(b) for a,b in edges)
    payload = bytes(2*i+int(d[i]>0) for i in order)
    return payload,valid,now()-start


def evaluate(payload,t):
    rule = tuple(x//2 for x in payload),tuple(2*(x%2)-1 for x in payload)
    unknown = [(i,j) for i,j in pairs if (i,j) not in t['edges'] and (j,i) not in t['edges']]
    bits = [priority(conflict(t['d'],i,j),rule)==2 for i,j in unknown]
    start = now()
    winners = [max(group,key=lambda v:tuple(((v>>i)&1)*s for i,s in zip(*rule)))
               for group in t['groups']]
    return dict(payload=payload.hex(),bits=bits,winners=winners,service_ns=now()-start)


def run(root):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    start = now()
    data = list(tasks())
    meta = dict(generate_ns=now()-start,revision=subprocess.getoutput('git rev-parse HEAD'),
                python=sys.version,sklearn=sklearn.__version__,numpy=np.__version__,
                host=subprocess.getoutput('grep -m1 "model name" /proc/cpuinfo'),
                MHz=subprocess.getoutput('grep -m1 MHz /proc/cpuinfo'),
                cpu=list(os.sched_getaffinity(0)),fits={})
    with (root/'tasks.jsonl').open('x') as f:
        for t in data:
            print(json.dumps(t),file=f)
    start = now()
    train = [t for t in data if t['split']=='train']
    x = np.vstack([features(t['edges']) for t in train])
    y = np.array([t['order'].index(i)/7 for t in train for i in axes])
    meta['features_ns'] = now()-start
    models = {}
    for seed in range(50201,50204):
        start = now()
        net = MLPRegressor(hidden_layer_sizes=(32,),max_iter=50,n_iter_no_change=51,random_state=seed)
        with warnings.catch_warnings(record=True) as logs:
            warnings.simplefilter('always',ConvergenceWarning)
            net.fit(x,y)
        meta['fits'][seed] = dict(ns=now()-start,loss=net.loss_curve_,warnings=[str(w.message) for w in logs])
        np.savez(root/f'{seed}.npz',*net.coefs_,*net.intercepts_)
        models[seed] = net
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    rng = random.Random(50205)
    with (root/'runs.jsonl').open('x') as f:
        for idx,t in enumerate(data):
            if t['split']=='train':
                continue
            pool = extensions(closure(t['edges']))
            assert t['order'] in pool
            out = {}
            for method,o in [('oracle',t['order']),('random',rng.sample(axes,8))]:
                out[method] = evaluate(bytes(2*i+int(t['d'][i]>0) for i in o),t)
            arms = [(m,None) for m in ('raw','balance','mean')]
            arms += [(m,k) for m in ('direct','assist') for k in models]
            rng.shuffle(arms)
            for method,k in arms:
                payload,valid,elapsed = build(method,t['d'],t['edges'],models.get(k))
                out[method+str(k or '')] = dict(evaluate(payload,t),valid=valid,build_ns=elapsed)
            print(json.dumps(dict(idx=idx,extensions=len(pool),arms=out)),file=f)


if __name__=='__main__':
    run(Path(sys.argv[1]))
