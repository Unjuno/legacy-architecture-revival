"""Supervised question choice using exact common-winner counts."""
import json
from math import comb
import os
from pathlib import Path
import random
import subprocess
import sys
import warnings
import numpy as np
import sklearn
from sklearn.neural_network import MLPRegressor
from r504 import axes,pairs,signature,missing,closure,local,dp,build,now

den = comb(256,6)
weights = np.array([comb(i,5) for i in range(256)],dtype=np.int64)
bits = np.arange(256)[:,None] >> np.arange(8) & 1


def generate():
    seen = {signature(json.loads(s)['edges']) for k in (502,504)
            for s in Path(f'results/r{k}/tasks.jsonl').read_text().splitlines()}
    rng = random.Random(50700)
    out = []
    for trial in range(200000):
        o = rng.sample(axes,8)
        e = [(i,j) if o.index(i)<o.index(j) else (j,i) for i,j in rng.sample(pairs,14)]
        sig = signature(e)
        if sig in seen:
            continue
        seen.add(sig)
        out.append(dict(order=o,edges=e,d=rng.choices([-1,1],k=8),trial=trial,
                        groups=[rng.sample(range(256),6) for _ in range(64)]))
        if len(out)==512:
            return out
    raise RuntimeError('signature budget')


def labels(t):
    e,d,o = t['edges'],t['d'],t['order']
    rules = [o]
    payloads = []
    for q in [None]+missing(e):
        added = []
        if q:
            i,j = q
            added = [q if o.index(i)<o.index(j) else (j,i)]
        blob,valid,_ = build('balance',d,e+added)
        assert valid
        payloads.append(blob.hex())
        rules.append([v//2 for v in blob])
    order = np.array(rules)
    ranks = (bits==(np.array(d)>0))[:,order] @ (128>>np.arange(8))
    gold = ranks[:,0]
    # Sort candidates by gold and count earlier candidates lower in each reconstruction.
    z = ranks[gold.argsort(),1:]
    common = np.tril(z.T[:,:,None]>z.T[:,None,:],-1).sum(axis=2)
    counts = weights[common].sum(axis=1)
    out = dict(counts=counts.tolist(),payloads=payloads)
    if t['groups']:
        groups = np.array(t['groups'])
        out['winners'] = ranks[groups].argmax(axis=1).T.tolist()
    return out


def pick(e,name,nets):
    if name=='dp':
        n,m = dp(e)
        return int(np.argmin(abs(2*np.array(m)-n)))
    if name=='cheap':
        return int(np.argmin(local(e,True)))
    if name=='early':
        g = closure(e)
        s = [sum(i in row for row in g)-len(g[i]) for i in axes]
        opts = [(int(i in g[j] or j in g[i]),max(s[i],s[j]),abs(s[i]-s[j]),k)
                for k,(i,j) in enumerate(missing(e))]
        return min(opts)[-1]
    a,b,c,d = nets[name]
    z = np.maximum(0,local(e)@a+c)@b+d
    score = np.floor(z*1e10+.5)
    return int(score.argmax() if name.startswith('gain') else score.argmin())


def run(root):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
                numpy=np.__version__,sklearn=sklearn.__version__,cpu=list(os.sched_getaffinity(0)),
                host=subprocess.getoutput('grep -m1 "model name" /proc/cpuinfo'),
                MHz=subprocess.getoutput('grep -m1 MHz /proc/cpuinfo'),fits={})
    src = Path('results/r504')
    train = [json.loads(l) for l in (src/'tasks.jsonl').read_text().splitlines()[:1024]]
    for t in train:
        t['edges'] = list(map(tuple,t['edges']))
    start = now()
    x = np.vstack([local(t['edges']) for t in train])
    meta['features_ns'] = now()-start
    start = now()
    supervision = [labels(t) for t in train]
    counts = np.array([r['counts'] for r in supervision])
    y = 10*(counts[:,1:]-counts[:,[0]]).ravel()/den
    meta['label_ns'] = now()-start
    (root/'labels.json').write_text(json.dumps(supervision)+'\n')
    nets = {}
    for seed in range(50401,50404):
        start = now()
        net = MLPRegressor(hidden_layer_sizes=(16,),random_state=seed,max_iter=40,n_iter_no_change=41)
        with warnings.catch_warnings(record=True) as logs:
            net.fit(x,y)
        meta['fits'][seed] = dict(ns=now()-start,loss=net.loss_curve_,warnings=[str(w.message) for w in logs])
        params = net.coefs_+net.intercepts_
        np.savez(root/f'{seed}.npz',*params)
        nets[f'gain{seed}'] = params
        with np.load(src/f'{seed}.npz') as w:
            nets[f'split{seed}'] = [w[f'arr_{i}'] for i in range(4)]
    start = now()
    data = generate()
    meta['generate_ns'] = now()-start
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    rng = random.Random(50705)
    with (root/'runs.jsonl').open('x') as f:
        for t in data:
            arms = ['cheap','early','dp',*nets]
            rng.shuffle(arms)
            picks,times = {},{}
            for name in arms:
                start = now()
                picks[name] = pick(t['edges'],name,nets)
                times[name] = now()-start
            print(json.dumps(dict(task=t,picks=picks,ns=times,**labels(t))),file=f)


if __name__=='__main__':
    run(Path(sys.argv[1]))
