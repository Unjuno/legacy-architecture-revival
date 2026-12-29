"""Two-reply ceiling and fixed-executor policy transfer."""
from pathlib import Path
import json
import math
import os
import random
import subprocess
import sys
from time import perf_counter_ns as now
import numpy as np
from r531 import extensions,balance
from r504 import local,missing,dp

names = ['cheap','dp']+[f'multi{i}' for i in range(50901,50904)]


def select(edges,name,models):
    qs = missing(edges)
    if name=='cheap':
        return qs[np.argmin(local(edges,True))]
    if name=='dp':
        n,counts = dp(edges)
        return qs[np.argmin(abs(2*np.array(counts)-n))]
    w = models[name]
    x = local(edges)
    h = np.zeros((len(qs),32),dtype=np.float32)
    for a,v in zip(w[:288].reshape(9,32),[*x.T.astype(np.float32),np.full(len(qs),6,np.float32)]):
        h += v[:,None]*a
    terms = np.maximum(h+w[320:352],0)*w[288:320]
    y = np.full(len(qs),w[-1],np.float32)
    for col in terms.T:
        y += col
    return qs[np.floor(y.astype(float)*1e10+.5).argmax()]


def tree(edges,name,models,depth=0,budget=2):
    node = dict(rule=balance(edges))
    if depth<budget:
        q = select(edges,name,models)
        node['q'] = q
        node['branches'] = [tree(edges+[e],name,models,depth+1,budget)
                            for e in [q,q[::-1]] if balance_valid(edges,e)]
    return node


def balance_valid(edges,e):
    # No cycle can be introduced into a compatible order.
    todo = [e[1]]
    seen = set()
    while todo:
        x = todo.pop()
        if x==e[0]:
            return False
        if x not in seen:
            seen.add(x)
            todo.extend(b for a,b in edges if a==x)
    return True


def ceiling(labels,parts,all_orders):
    masks = {}
    for i,label in enumerate(labels):
        masks[label] = masks.get(label,0)|(1<<i)
    if len(masks)==1:
        return [len(labels)]*2
    def value(sub):
        return max((sub&m).bit_count() for m in masks.values())
    def step(sub):
        return max(value(sub&p)+value(sub&~p) for p in parts)
    one = step(all_orders)
    two = max(step(p)+step(all_orders^p) for p in parts)
    assert one<=two<=len(labels)
    return [one,two]


def analyze(row,groups,models,rng):
    t = row['task']
    edges = list(map(tuple,t['edges']))
    qs = missing(edges)
    policies = {}
    costs = {}
    for name in rng.sample(names,len(names)):
        start = now()
        node = tree(edges,name,models)
        costs[name] = now()-start
        assert qs.index(node['q'])==row['picks'][name][3]
        policies[name] = node
    start = now()
    pool = extensions(edges)
    n = len(pool)
    ranks = np.argsort(pool,axis=1)
    bits = ((np.array(groups)[:,:,None]>>np.arange(8))&1)*t['d']
    labels = (bits@(128>>ranks.T)).argmax(axis=1)
    parts = [sum(1<<i for i,v in enumerate(ranks[:,a]<ranks[:,b]) if v) for a,b in qs]
    limits = [ceiling(l.tolist(),parts,(1<<n)-1) for l in labels]
    oracle_ns = now()-start
    def hits(node,indices,depth):
        if depth==0:
            w = (bits[:,:,node['rule']]@(128>>np.arange(8))).argmax(axis=1)
            return (labels[:,indices]==w[:,None]).sum(axis=1)
        a,b = node['q']
        yes = ranks[indices,a]<ranks[indices,b]
        sides = [s for s in (indices[yes],indices[~yes]) if len(s)]
        return sum(hits(c,s,depth-1) for c,s in zip(node['branches'],sides,strict=True))
    scores = {name:np.stack([hits(node,np.arange(n),d) for d in (1,2)],axis=1).tolist()
              for name,node in policies.items()}
    assert all(np.all(np.array(s)<=limits) for s in scores.values())
    return dict(n=n,trees=policies,ns=costs,oracle_ns=oracle_ns,limits=limits,scores=scores)


def summarize(rows):
    def rate(key):
        return np.array([np.array(r['limits'] if key=='limits' else r['scores'][key])/r['n'] for r in rows])
    data = {k:rate(k) for k in names+['limits']}
    data['mlp'] = np.mean([data[k] for k in names[2:]],axis=0)
    means = {k:v.mean(axis=(0,1)).tolist() for k,v in data.items()}
    radius = math.sqrt(math.log(40)/(2*512*32))
    best = means['limits'][1]
    gap = means['mlp'][1]-means['cheap'][1]
    costs = {k:np.quantile([r['ns'][k] for r in rows],[0,.5,1]).tolist() for k in names}
    return dict(means=means,radius=radius,gap=gap,tree_ns=costs,oracle_ns=sum(r['oracle_ns'] for r in rows),
                limit='PASS' if best+radius<.99 else 'FAIL' if best-radius>=.99 else 'UNCERTAIN',
                transfer='PASS' if gap-2*radius>=.01 else 'FAIL' if gap+2*radius<.01 else 'UNCERTAIN')


def main(root):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    rngs = [random.Random(i) for i in range(53201,53233)]
    order = random.Random(53200)
    models = {k:np.fromfile(f'results/r516/{k[5:]}.bin',dtype='<f4') for k in names[2:]}
    rows = []
    with (root/'runs.jsonl').open('x') as f:
        for i,line in enumerate(Path('results/r509/runs.jsonl').read_text().splitlines()):
            r = analyze(json.loads(line),[g.sample(range(256),64) for g in rngs],models,order)
            rows.append(r)
            print(json.dumps(dict(graph=i,**r)),file=f,flush=True)
    assert len(rows)==512
    report = summarize(rows)
    report.update(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,numpy=np.__version__,
                  cpu=list(os.sched_getaffinity(0)),hw=subprocess.getoutput('grep -m1 "model name" /proc/cpuinfo'),
                  MHz=subprocess.getoutput('grep -m1 MHz /proc/cpuinfo'))
    (root/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report)


if __name__=='__main__':
    main(Path(sys.argv[1]))
