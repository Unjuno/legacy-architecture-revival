"""Multi-size supervised acquisition on disjoint closure signatures."""
from collections import defaultdict
import json
from math import comb,log2
import os
from pathlib import Path
import random
import subprocess
import sys
import warnings
import numpy as np
import sklearn
from sklearn.neural_network import MLPRegressor
from r507 import axes,pairs,signature,local,pick,labels,now

sizes = (2,6,16,64,4,12,32,128)
weights = [[comb(i,k-1) for i in range(256)] for k in sizes]
den = [comb(256,k) for k in sizes]
bits = np.arange(256)[:,None] >> np.arange(8) & 1


def fresh():
    seen = {signature(json.loads(s)['edges']) for k in (502,504)
            for s in Path(f'results/r{k}/tasks.jsonl').read_text().splitlines()}
    seen.update(signature(json.loads(s)['task']['edges'])
                for s in Path('results/r507/runs.jsonl').read_text().splitlines())
    rng = random.Random(50900)
    out = []
    for trial in range(200000):
        o = rng.sample(axes,8)
        e = [(i,j) if o.index(i)<o.index(j) else (j,i) for i,j in rng.sample(pairs,14)]
        sig = signature(e)
        if sig in seen:
            continue
        seen.add(sig)
        out.append(dict(order=o,edges=e,d=rng.choices([-1,1],k=8),trial=trial,groups=[]))
        if len(out)==512:
            return out
    raise RuntimeError('signature budget')


def counts(t,r,train):
    # Transform to gold rank coordinates, where signed fields are bits.
    ix = [[t['order'].index(x//2) for x in bytes.fromhex(h)] for h in r['payloads']]
    rank = bits[:,7-np.array(ix)] @ (128>>np.arange(8))
    lower = np.tril(rank.T[:,:,None]>rank.T[:,None,:],-1).sum(axis=2).tolist()
    out = [[sum(w[i] for i in row) for row in lower] for w in weights[:4 if train else 8]]
    assert out[1]==r['counts']
    return out


def inputs(e,k):
    return np.column_stack((local(e),np.full(14,log2(k))))


def choose(e,k,name,nets,table):
    if name=='switch':
        return pick(e,'early' if k<=8 else 'cheap',{})
    if name=='lookup':
        j = min(range(4),key=lambda i:abs(log2(k)-log2(sizes[i])))
        keys = list(map(tuple,local(e)))
        if any(key not in table for key in keys):
            return choose(e,k,'switch',nets,table)
        z = np.array([table[key][j] for key in keys])
    elif name.startswith('multi'):
        a,b,c,d = nets[name]
        z = np.maximum(0,inputs(e,k)@a+c)@b+d
    else:
        return pick(e,name,nets)
    return int(np.floor(z*1e10+.5).argmax())


def run(root):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
                numpy=np.__version__,sklearn=sklearn.__version__,cpu=list(os.sched_getaffinity(0)),
                host=subprocess.getoutput('grep -m1 "model name" /proc/cpuinfo'),
                MHz=subprocess.getoutput('grep -m1 MHz /proc/cpuinfo'),fits={})
    train = [json.loads(l) for l in Path('results/r504/tasks.jsonl').read_text().splitlines()[:1024]]
    for t in train:
        t['edges'] = list(map(tuple,t['edges']))
    supervision = json.loads(Path('results/r507/labels.json').read_text())
    start = now()
    raw = [counts(t,r,True) for t,r in zip(train,supervision,strict=True)]
    y = np.array([[[(v-c[0])*10/d for v in c[1:]] for c,d in zip(row,den)] for row in raw])
    meta['labels_ns'] = now()-start
    (root/'counts.json').write_text(json.dumps(raw)+'\n')
    start = now()
    x = np.vstack([inputs(t['edges'],k) for t in train for k in sizes[:4]])
    meta['features_ns'] = now()-start
    start = now()
    agg = defaultdict(list)
    for keys,target in zip(x.reshape(-1,4,14,9),y):
        for key,v in zip(keys[0,:,:8],target.T):
            agg[tuple(key)].append(v)
    table = {key:np.mean(v,axis=0) for key,v in agg.items()}
    meta['lookup_ns'] = now()-start
    np.savez(root/'lookup.npz',keys=list(table),values=list(table.values()))
    nets = {}
    for seed in range(50901,50904):
        start = now()
        net = MLPRegressor(hidden_layer_sizes=(32,),random_state=seed,max_iter=40,n_iter_no_change=41)
        with warnings.catch_warnings(record=True) as logs:
            net.fit(x,y.ravel())
        meta['fits'][seed] = dict(ns=now()-start,loss=net.loss_curve_,warnings=[str(w.message) for w in logs])
        params = net.coefs_+net.intercepts_
        np.savez(root/f'{seed}.npz',*params)
        nets[f'multi{seed}'] = params
        with np.load(f'results/r507/{seed-500}.npz') as w:
            nets[f'gain{seed-500}'] = [w[f'arr_{i}'] for i in range(4)]
    start = now()
    data = fresh()
    meta['generate_ns'] = now()-start
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    rng = random.Random(50905)
    with (root/'runs.jsonl').open('x') as f:
        for t in data:
            arms = ['cheap','early','dp','switch','lookup',*nets]
            picks = {a:[] for a in arms}
            times = {a:[] for a in arms}
            for k in sizes:
                rng.shuffle(arms)
                for a in arms:
                    start = now()
                    j = choose(t['edges'],k,a,nets,table)
                    times[a].append(now()-start)
                    picks[a].append(j)
            r = labels(t)
            print(json.dumps(dict(task=t,picks=picks,ns=times,payloads=r['payloads'],
                                  counts=counts(t,r,False))),file=f)


if __name__=='__main__':
    run(Path(sys.argv[1]))
