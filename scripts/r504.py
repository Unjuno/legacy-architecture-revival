"""Amortized and exact acquisition using the R502 fixed executor."""
from functools import lru_cache
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import warnings
import numpy as np
import sklearn
from sklearn.neural_network import MLPRegressor
from r502 import axes,pairs,closure,extensions,build,evaluate,now


def signature(edges):
    g = closure(edges)
    return tuple(sorted((len(s),sum(i in t for t in g)) for i,s in enumerate(g)))


def generate():
    rng = random.Random(50400)
    seen = {signature(json.loads(line)['edges']) for line in open('results/r502/tasks.jsonl')}
    count = 0
    for trial in range(100000):
        o = rng.sample(axes,8)
        edges = [(i,j) if o.index(i)<o.index(j) else (j,i) for i,j in rng.sample(pairs,14)]
        sig = signature(edges)
        if sig in seen:
            continue
        seen.add(sig)
        test = count>=1024
        yield dict(order=o,d=rng.choices([-1,1],k=8),edges=edges,trial=trial,
                   groups=[rng.sample(range(256),6) for _ in range(64)] if test else [])
        count += 1
        if count==1536:
            return
    raise RuntimeError('signature budget')


def missing(edges):
    return [(i,j) for i,j in pairs if (i,j) not in edges and (j,i) not in edges]


def exact(edges):
    pool = extensions(closure(edges))
    return len(pool),[sum(o.index(i)<o.index(j) for o in pool) for i,j in missing(edges)]


def dp(edges):
    pred = [0]*8
    for i,j in edges:
        pred[j] |= 1<<i
    links = {}
    @lru_cache(None)
    def suffix(mask):
        if mask==255:
            return 1
        links[mask] = [(i,mask|1<<i) for i in axes if not (mask>>i)&1 and not pred[i]&~mask]
        return sum(suffix(n) for i,n in links[mask])
    total = suffix(0)
    prefix = [1]+[0]*255
    counts = [[0]*8 for _ in axes]
    for mask in sorted(links):
        for i,n in links[mask]:
            prefix[n] += prefix[mask]
            weight = prefix[mask]*suffix(n)
            for j in range(i+1,8):
                if not n>>j&1:
                    counts[i][j] += weight
    suffix.cache_clear()
    return total,[counts[i][j] for i,j in missing(edges)]


def local(edges,cheap=False):
    g = closure(edges)
    pre = [{j for j in axes if i in g[j]} for i in axes]
    score = [len(pre[i])-len(g[i]) for i in axes]
    rows = []
    for i,j in missing(edges):
        gap = abs(score[i]-score[j])
        if cheap:
            rows.append(gap)
            continue
        values = [gap,int(i in g[j] or j in g[i])]
        for sets in (pre,g):
            a,b = sets[i],sets[j]
            values.extend([len(a|b),len(a&b),abs(len(a)-len(b))])
        rows.append(values)
    return rows if cheap else np.asarray(rows,dtype=float)


def select(edges,arm,models):
    if arm in ('enum','dp'):
        n,m = (exact if arm=='enum' else dp)(edges)
        scores = [abs(2*x-n) for x in m]
    elif arm=='cheap':
        scores = local(edges,True)
    else:
        scores = models[arm].predict(local(edges))
    return min(range(14),key=scores.__getitem__)


def run(root):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    start = now()
    data = list(generate())
    meta = dict(generate_ns=now()-start,revision=subprocess.getoutput('git rev-parse HEAD'),
                python=sys.version,numpy=np.__version__,sklearn=sklearn.__version__,
                host=subprocess.getoutput('grep -m1 "model name" /proc/cpuinfo'),
                MHz=subprocess.getoutput('grep -m1 MHz /proc/cpuinfo'),
                cpu=list(os.sched_getaffinity(0)),fits={})
    with (root/'tasks.jsonl').open('x') as f:
        for t in data:
            print(json.dumps(t),file=f)
    start = now()
    labels = [exact(t['edges']) for t in data[:1024]]
    y = np.array([abs(2*v/n-1) for n,m in labels for v in m])
    meta['labels_ns'] = now()-start
    start = now()
    x = np.vstack([local(t['edges']) for t in data[:1024]])
    meta['features_ns'] = now()-start
    models = {}
    for seed in range(50401,50404):
        start = now()
        net = MLPRegressor(hidden_layer_sizes=(16,),random_state=seed,max_iter=40,n_iter_no_change=41)
        with warnings.catch_warnings(record=True) as logs:
            net.fit(x,y)
        meta['fits'][seed] = dict(ns=now()-start,loss=net.loss_curve_,warnings=[str(w.message) for w in logs])
        np.savez(root/f'{seed}.npz',*net.coefs_,*net.intercepts_)
        models[str(seed)] = net
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    rng = random.Random(50405)
    with (root/'runs.jsonl').open('x') as f:
        for t in data[1024:]:
            e = t['edges']
            n,m = exact(e)
            assert (n,m)==dp(e)
            arms = ['enum','dp','cheap',*models]
            picks = {a:select(e,a,models) for a in arms}
            times = {a:[] for a in arms}
            for _ in range(5):
                rng.shuffle(arms)
                for a in arms:
                    start = now()
                    idx = select(e,a,models)
                    times[a].append(now()-start)
                    assert idx==picks[a]
            branches = []
            for i,j in missing(e):
                answer = (i,j) if t['order'].index(i)<t['order'].index(j) else (j,i)
                payload,valid,ns = build('balance',t['d'],e+[answer])
                assert valid
                branches.append(dict(evaluate(payload,t),build_ns=ns))
            print(json.dumps(dict(n=n,m=m,picks=picks,times=times,branches=branches)),file=f)


if __name__=='__main__':
    run(Path(sys.argv[1]))
