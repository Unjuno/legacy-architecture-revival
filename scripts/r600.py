"""R599 paired coordinate and sample-size ablation."""
from pathlib import Path
from time import perf_counter_ns as now
import json
import os
import random
import subprocess
import sys

import numpy as np
import scipy
from scipy.stats import t
import sklearn
from sklearn.neural_network import MLPRegressor
from r599 import split, index, task, policy, evaluate, masks, trees, families, route

bits = np.array(masks)
power = np.array([16,8,4,2,1])
ids = {tree:i for i,tree in enumerate(trees)}
codes = np.array(trees)
seeds = range(60001,60005)
arms = ['greedy','vector','exact','raw100','aligned100','raw400','aligned400']


def alignment(h):
    ones = h @ bits
    flip = ones > 12
    order = np.minimum(ones,24-ones).argsort(kind='stable')
    mapped = ((bits ^ flip)[:,order]) @ power
    canonical = np.empty_like(h)
    canonical[mapped] = h
    return canonical,order,flip


def restore(tree,order,flip):
    a,b,c = order[list(tree)].tolist()
    return (a,c,b) if flip[a] else (a,b,c)


def train(groups,seed,idx):
    rng = random.Random(seed)
    models,charges = {},{}
    data = {k:[] for k in ['raw','aligned']}
    costs = [0,0]
    for n,extra in [(100,100),(400,300)]:
        for group in groups[:22]:
            for _ in range(extra):
                start = now()
                h,w = task(group,rng)
                winners = np.take_along_axis(idx,h[idx].argmax(2)[...,None],axis=2)
                y = w[winners].sum(axis=(1,2))/160
                data['raw'].append((h,y))
                middle = now()
                z,order,flip = alignment(h)
                a,b,c = order[codes].T
                remap = 25*a+5*np.where(flip[a],c,b)+np.where(flip[a],b,c)
                data['aligned'].append((z,y[lookup[remap]]))
                costs[0] += middle-start
                costs[1] += now()-middle
        charges[str(n)] = costs.copy()
        for kind,rows in data.items():
            start = now()
            x,y = zip(*rows)
            model = MLPRegressor(hidden_layer_sizes=(32,),activation='tanh',max_iter=100,
                                 random_state=seed).fit(np.array(x)/6,np.array(y))
            key = kind+str(n)
            models[key] = model
            charges[key] = [now()-start,model.n_iter_]
    return models,charges


lookup = np.full(125,-1)
for i,(a,b,c) in enumerate(trees):
    lookup[25*a+5*b+c] = i


def choose(arm,h,idx,models):
    if arm in ('exact','greedy'):
        return policy(arm,h,idx,models)
    if arm=='vector':
        a = int(abs(2*(h@bits)-24).argmin())
        scores = abs((np.array([1-bits[:,a],bits[:,a]])*h) @ (2*bits-1))
        scores[:,a] = 25
        tree = (a,*scores.argmin(1).tolist())
    else:
        aligned = arm.startswith('aligned')
        if aligned:
            z,order,flip = alignment(h)
        tree = trees[models[arm].predict((z if aligned else h)[None,:]/6).argmax()]
        if aligned:
            tree = restore(tree,order,flip)
    leaves = {}
    for cell in idx[ids[tree]]:
        m = masks[cell[h[cell].argmax()]]
        leaves[route(tree,m.__getitem__)] = m
    return tree,leaves


def cases(groups,seed,graphs):
    rng = random.Random(-seed)
    for i in range(22,38):
        for _ in range(24):
            h,w = task(groups[i],rng)
            yield i,h,w,rng.choice(graphs),rng.sample(arms,len(arms))


def run(root,groups,keys,graphs):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    start = now()
    idx = index()
    meta = dict(index_ns=now()-start,signatures=keys,training=[],python=sys.version,
                revision=subprocess.getoutput('git rev-parse HEAD'),numpy=np.__version__,
                scipy=scipy.__version__,sklearn=sklearn.__version__,cpu=list(os.sched_getaffinity(0)),
                hw=subprocess.getoutput("grep -m2 -E 'model name|MHz' /proc/cpuinfo"))
    with (root/'runs.jsonl').open('x') as f:
        for seed in seeds:
            models,charges = train(groups,seed,idx)
            meta['training'].append(charges)
            for i,h,w,x,order in cases(groups,seed,graphs):
                row = dict(seed=seed,family=i,h=h.tolist(),weights=w.tolist(),graph=x)
                for arm in order:
                    start = now()
                    tree,leaves = choose(arm,h,idx,models)
                    elapsed = now()-start
                    records = evaluate(x,tree,leaves)
                    row[arm] = [tree,elapsed,[r[1] for r in records],
                                [r[3]+r[4] for r in records]]
                assert row['vector'][0]==row['greedy'][0]
                print(json.dumps(row),file=f)
            (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')


if __name__=='__main__':
    base,keys = split()
    groups = dict(zip(keys,base))
    keys.sort()
    random.Random(600).shuffle(keys)
    graphs = [x for g in families()[21:] for x in g]
    run(Path(sys.argv[1]),[groups[k] for k in keys],keys,graphs)
