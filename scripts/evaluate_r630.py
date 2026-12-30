"""Fit only on R628. Generate discrete tables offline, execute without networks."""
import json
from itertools import product
from pathlib import Path
import sys
from time import perf_counter_ns as now
import numpy as np
from scipy.optimize import linear_sum_assignment
from sklearn.neural_network import MLPClassifier
from r630 import r628, inventories, gen

hist = np.array([h for h in product(range(1,4),repeat=4) if sum(h)==6])


def features(x):
    pooled = np.concatenate([x.sum(axis=1),x.max(axis=1)],axis=1)
    local = np.log(x.reshape(-1,4))
    return dict(count=pooled,local=local,direct=np.c_[local,pooled.repeat(6,axis=0)])


def fit(seed):
    start = now()
    root = Path(__file__).resolve().parents[1]/'results/r628'
    records = [json.loads(line) for line in (root/'probes.jsonl').read_text().splitlines()]
    scores = {k:v for r in records if not r['nonce'] for k,v in r['scores'].items()}
    gold = {k:y for _,_,g in r628.inventories() for k,y in g.items()}
    assert set(scores)==set(gold)
    pool = [np.array([scores[k] for k,y in gold.items() if y==j]) for j in range(4)]
    rng = np.random.default_rng(seed)
    ids = rng.integers(len(hist),size=1024)
    tasks,labels = [],[]
    for h in hist[ids]:
        x = np.vstack([rng.choice(p,int(n),replace=False) for p,n in zip(pool,h)])
        order = rng.permutation(6)
        tasks.append(x[order])
        labels.extend(np.repeat(np.arange(4),h)[order])
    inputs = features(np.array(tasks))
    costs = dict(sampling=now()-start)
    models = {}
    for k,x in inputs.items():
        start = now()
        net = MLPClassifier(hidden_layer_sizes=(16,),max_iter=100,tol=0,
                            n_iter_no_change=101,random_state=seed)
        models[k] = net.fit(x,ids if k=='count' else labels)
        costs[k] = now()-start
        assert net.n_iter_==100
    return models,costs


def assign(x,h=None):
    z = np.log(x)
    if h is None:
        # Four mandatory slots and two slots free to take any relation.
        matrix = np.c_[z,z.max(axis=1),z.max(axis=1)]
        _,cols = linear_sum_assignment(-matrix)
        return np.where(cols<4,cols,z.argmax(axis=1))
    labels = np.repeat(np.arange(4),h)
    _,cols = linear_sum_assignment(-z[:,labels])
    return labels[cols]


def build(name,record,keys,models,oracle):
    x = np.array([record[k] for k in keys])
    if name in ('local','direct','count'):
        pred = models[name].predict(features(x[None])[name])
        return assign(x,hist[pred[0]]) if name=='count' else pred
    if name=='rounded':
        return assign(x,hist[np.argmin(((hist-x.sum(axis=0))**2).sum(axis=1))])
    if name=='oracle':
        return assign(x,oracle)
    return assign(x) if name=='presence' else x.argmax(axis=1)


def cases(seed,forms,gold):
    expanded = {r:g*(6//len(g)) for r,g in forms.items()}
    return list(r628.r626.stories(seed,expanded,gold,48))


def run(root,out):
    probes = iter(map(json.loads,(root/'probes.jsonl').read_text().splitlines()))
    with out.open('x') as f:
        for seed,forms,gold in inventories():
            a,b = next(probes),next(probes)
            keys = sorted(gold)
            models,costs = fit(seed)
            stories = cases(seed,forms,gold)
            rows = {}
            for name in ('raw','presence','rounded','count','direct','local','nonce','oracle'):
                record = (b if name=='nonce' else a)['scores']
                oracle = np.bincount(list(gold.values())) if name=='oracle' else None
                start = now()
                y = build(name,record,keys,models,oracle)
                mid = now()
                table = dict(zip(keys,y.tolist(),strict=True))
                execute = r628.frame.executor(table,gen.REL)
                ready = now()
                answers = [v for s in stories for v in execute(s)[1]]
                rows[name] = dict(table=table,answers=answers,ns=[mid-start,ready-mid,now()-ready])
            print(json.dumps(dict(seed=seed,fit=costs,rows=rows)),file=f,flush=True)


if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]))
