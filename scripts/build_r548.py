"""Learn per-field rank quantiles and emit native priority tables."""
from functools import lru_cache
import json
import os
from pathlib import Path
import random
import struct
import subprocess
import sys
import time
import warnings
import numpy as np
import sklearn
from sklearn.neural_network import MLPRegressor
from r502 import axes,pairs,features
from r504 import signature,missing
from r531 import extensions
from r540 import pack
from fixture_r538 import compile_graph

now = time.perf_counter_ns


def leaves(t,node):
    edges = list(map(tuple,t['edges']))
    qs = missing(edges)
    q,yes,no = node
    for u,child in enumerate([no,yes]):
        for v in (0,1):
            yield edges+[qs[q][::1 if u else -1],qs[child[0]][::1 if v else -1]]


def training(seen):
    rng = random.Random(54800)
    xs,ys,graphs = [],[],[]
    for _ in range(100000):
        order = rng.sample(axes,8)
        edges = [(i,j) if order.index(i)<order.index(j) else (j,i) for i,j in rng.sample(pairs,16)]
        sig = signature(edges)
        if sig in seen:
            continue
        seen.add(sig)
        pool = extensions(edges)
        ranks = np.sort(np.argsort(pool,axis=1),axis=0)
        xs.extend(features(edges))
        ys.extend(ranks[(2*np.arange(7)+1)*len(pool)//14].T)
        graphs.append(edges)
        if len(graphs)==512:
            return np.array(xs),np.array(ys),graphs
    raise RuntimeError('insufficient signatures')


def predecessors(edges):
    return [sum(1<<i for i,j in edges if j==x) for x in axes]


def sample(edges,rng,exact,budget=7):
    pred = predecessors(edges)
    def options(mask):
        return [i for i in axes if not mask>>i&1 and not pred[i]&~mask]
    @lru_cache(None)
    def count(mask):
        return 1 if mask==255 else sum(count(mask|1<<i) for i in options(mask))
    total = count(0) if exact else budget
    result = []
    for ticket in rng.sample(range(total),min(total,budget)):
        mask = 0
        order = []
        while mask!=255:
            opts = options(mask)
            if exact:
                for i in opts:
                    weight = count(mask|1<<i)
                    if ticket<weight:
                        break
                    ticket -= weight
            else:
                i = rng.choice(opts)
            mask |= 1<<i
            order.append(i)
        result.append(order)
    count.cache_clear()
    return result


def predict(edges,net,rng,guided):
    return decode(edges,net.predict(features(edges)),rng,guided)


def decode(edges,y,rng,guided):
    assert y.shape==(8,7) and np.isfinite(y).all()
    scores = [rng.sample(row.tolist(),7) for row in y]
    pred = predecessors(edges) if guided else [0]*8
    result = []
    for col in zip(*scores):
        mask = 0
        order = []
        for _ in axes:
            i = min((j for j in axes if not mask>>j&1 and not pred[j]&~mask),key=col.__getitem__)
            mask |= 1<<i
            order.append(i)
        result.append(order)
    return result


def emit(tasks,trees,method,seed,net=None):
    rng = random.Random(seed)
    blob = bytearray()
    logs = []
    for t,node in zip(tasks,trees,strict=True):
        q,yes,no = node['tree']
        qs = missing(list(map(tuple,t['edges'])))
        records = []
        for e in leaves(t,node['tree']):
            if method in ('raw','guided'):
                orders = predict(e,net,rng,method=='guided')
            else:
                orders = sample(e,rng,method=='dp')
            good = []
            for order in orders:
                assert sorted(order)==list(axes)
                if any(order.index(i)>order.index(j) for i,j in e):
                    assert method=='raw'
                    continue
                rule = bytes(2*i+(t['d'][i]>0) for i in order)
                mask = sum((order.index(i)<order.index(j))<<k for k,(i,j) in enumerate(qs))
                good.append(rule+struct.pack('<H',mask))
            logs.append([len(orders),len(good),len(set(good))])
            records.extend(good)
        blob.extend(struct.pack('<HBBB',len(records),q,no[0],yes[0]))
        blob.extend(b''.join(records))
    return blob,logs


def main(root):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    tasks = [json.loads(s)['task'] for s in Path('results/r509/runs.jsonl').read_text().splitlines()]
    trees = list(map(json.loads,Path('results/r537/trees.jsonl').read_text().splitlines()))
    seen = {signature(e) for t,node in zip(tasks,trees) for e in leaves(t,node['tree'])}
    start = now()
    x,y,train = training(seen)
    meta = dict(data_ns=now()-start,revision=subprocess.getoutput('git rev-parse HEAD'),
                python=sys.version,sklearn=sklearn.__version__,numpy=np.__version__,fits={},build_ns={})
    (root/'train.json').write_text(json.dumps(train)+'\n')
    for seed in range(54801,54804):
        start = now()
        net = MLPRegressor(hidden_layer_sizes=(32,),max_iter=200,random_state=seed)
        with warnings.catch_warnings(record=True) as log:
            net.fit(x,y)
        meta['fits'][seed] = dict(ns=now()-start,epochs=net.n_iter_,warnings=[str(w.message) for w in log])
        np.savez(root/f'{seed}.npz',*net.coefs_,*net.intercepts_)
        for method in random.Random(seed).sample(['raw','guided','kahn','dp','pair7'],5):
            key = f'{method}{seed}'
            start = now()
            if method=='pair7':
                blob = pack([compile_graph(t) for t in tasks],trees,'pair7')
            else:
                blob,logs = emit(tasks,trees,method,seed,net)
            meta['build_ns'][key] = now()-start
            if method=='pair7':
                if seed!=54801:
                    assert blob==(root/'pair7.tbl').read_bytes()
                    continue
                key = 'pair7'
            else:
                (root/f'{key}.json').write_text(json.dumps(logs)+'\n')
            (root/f'{key}.tbl').write_bytes(blob)
    (root/'build.json').write_text(json.dumps(meta,indent=2)+'\n')
    print(meta)


if __name__=='__main__':
    main(Path(sys.argv[1]))
