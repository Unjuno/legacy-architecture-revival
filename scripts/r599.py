"""Learn two-probe collision policies on held-out distance signatures."""
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import json
import os
import random
import subprocess
import sys
from time import perf_counter_ns as now

import numpy as np
import scipy
from scipy.stats import t
import sklearn
from sklearn.neural_network import MLPRegressor
from r598 import trees, masks, fit, evaluate, route, families

arms = ['fixed','greedy','exact','direct','assisted']
seeds = range(59901,59904)


def split():
    groups = defaultdict(list)
    for modes in combinations(range(32),4):
        sig = tuple(sorted((i^j).bit_count() for i,j in combinations(modes,2)))
        groups[sig].append(modes)
    keys = sorted(groups)
    assert len(keys)==38
    random.Random(599).shuffle(keys)
    return [groups[k] for k in keys], keys


def index():
    parts = []
    for tree in trees:
        buckets = defaultdict(list)
        for i,m in enumerate(masks):
            buckets[route(tree,m.__getitem__)].append(i)
        parts.append([buckets[k] for k in sorted(buckets)])
    return np.array(parts)


def task(group,rng):
    modes = rng.choice(group)
    w = np.array([33 if i in modes else 1 for i in range(32)])
    h = np.bincount(rng.choices(range(32),weights=w.tolist(),k=24),minlength=32)
    return h,w


def train(groups,idx,seed):
    rng = random.Random(seed)
    start = now()
    hist,features,targets = [],[],[]
    for group in groups[:22]:
        for _ in range(100):
            h,w = task(group,rng)
            cells = h[idx]
            winners = np.take_along_axis(idx,cells.argmax(2)[...,None],axis=2)
            targets.append(w[winners].sum(axis=(1,2))/160)
            features.append(np.sort(cells.max(2),axis=1))
            hist.append(h)
    y = np.array(targets)
    inputs = [np.array(hist)/6,np.array(features).reshape(-1,4)/6]
    costs = [now()-start]
    models = {}
    for arm,x,label in zip(arms[-2:],inputs,[y,y.ravel()]):
        start = now()
        model = MLPRegressor(hidden_layer_sizes=(32,),activation='tanh',max_iter=100,random_state=seed)
        model.fit(x,label)
        costs.append([now()-start,model.n_iter_])
        models[arm] = model
    return models,costs


def policy(arm,h,idx,models):
    if arm in ('fixed','greedy'):
        return fit(arm,Counter(dict(zip(masks,h.tolist()))))
    if arm=='direct':
        choice = models[arm].predict(h[None,:]/6).argmax()
    else:
        maxima = h[idx].max(2)
        if arm=='exact':
            choice = maxima.sum(1).argmax()
        else:
            choice = models[arm].predict(np.sort(maxima,axis=1)/6).argmax()
    tree = trees[choice]
    leaves = {}
    for cell in idx[choice]:
        m = masks[cell[h[cell].argmax()]]
        leaves[route(tree,m.__getitem__)] = m
    return tree,leaves


def cases(groups,seed,graphs):
    rng = random.Random(-seed-10000)
    for i in range(22,38):
        for _ in range(12):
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
            models,costs = train(groups,idx,seed)
            meta['training'].append(costs)
            for i,h,w,x,order in cases(groups,seed,graphs):
                row = dict(seed=seed,family=i,h=h.tolist(),weights=w.tolist(),graph=x)
                for arm in order:
                    start = now()
                    tree,leaves = policy(arm,h,idx,models)
                    elapsed = now()-start
                    row[arm] = [tree,elapsed,evaluate(x,tree,leaves)]
                print(json.dumps(row),file=f)
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')


def audit(root,groups,graphs):
    rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    cases_all = ((s,*case) for s in seeds for case in cases(groups,s,graphs))
    scores,build,online,changes = [defaultdict(list) for _ in range(4)]
    for row,(s,i,h,w,x,order) in zip(rows,cases_all,strict=True):
        assert (s,i,h.tolist(),w.tolist(),list(x))==(row['seed'],row['family'],row['h'],row['weights'],row['graph'])
        counts = Counter(dict(zip(masks,h.tolist())))
        for arm in arms:
            tree,ns,records = row[arm]
            assert tuple(tree) in trees and ns>0
            if arm in arms[:3]:
                assert tuple(tree)==fit('adaptive' if arm=='exact' else arm,counts)[0]
            build[arm].append(ns)
            totals = np.zeros(2)
            transitions = np.zeros(4,dtype=int)
            for k,(asked,guess,error,b,e) in enumerate(records):
                a,l,r = tree
                assert asked==[a,(l,r)[masks[k][a]]] and min(b,e)>0
                pool = [j for j,m in enumerate(masks) if all(m[q]==masks[k][q] for q in asked)]
                assert guess==max(pool,key=h.__getitem__) and error==(k^guess).bit_count()
                totals += np.array([error==0,1-error/5])*w[k]/160
                transitions[2*int(row['greedy'][2][k][2]==0)+int(error==0)] += w[k]
                online[arm].append(b+e)
            assert len(records)==32
            changes[arm].append(transitions)
            scores[arm].append(totals)
    report = {}
    for arm in arms:
        arr = np.array(scores[arm]).reshape(3,16,12,2)
        delta = (arr-np.array(scores['greedy']).reshape(arr.shape))[:,:,:,0].mean(axis=(0,2))
        rad = t.ppf(.975,15)*delta.std(ddof=1)/4
        report[arm] = dict(mean=arr.mean(axis=(0,1,2)).tolist(),seeds=arr.mean(axis=(1,2)).tolist(),
                           paired=[delta.mean()-rad,delta.mean(),delta.mean()+rad],
                           transitions=np.sum(changes[arm],axis=0).tolist(),
                           fit_ns=np.quantile(build[arm],[0,.5,1]).tolist(),
                           online_ns=np.quantile(online[arm],[0,.5,1]).tolist())
        print(arm,report[arm]['mean'],np.round(report[arm]['paired'],4),np.median(build[arm]),np.median(online[arm]))
    lo,_,hi = report['direct']['paired']
    report['status'] = 'PASS' if lo>=.02 else 'FAIL' if hi<.02 else 'UNCERTAIN'
    path = root/'report.json'
    if path.exists():
        assert json.loads(path.read_text())==report
    else:
        path.write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    root = Path(sys.argv[1])
    groups,keys = split()
    graphs = [x for group in families()[21:] for x in group]
    if sys.argv[2:]!=['check']:
        run(root,groups,keys,graphs)
    audit(root,groups,graphs)
