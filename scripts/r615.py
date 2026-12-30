"""Learn a two-action selector using measured R614 deletion costs."""
from collections import defaultdict
import json
from math import tanh
import os
from pathlib import Path
import random
import subprocess
import sys
from time import perf_counter_ns as now

import numpy as np
import scipy
from sklearn.neural_network import MLPRegressor
import sklearn
from r614 import remove, load_db, digest

fixed = ['list','group']
arms = fixed+['route','stump','neural','project','local']


def pools(graph):
    children = defaultdict(list)
    for u,parents in graph.items():
        for p in parents:
            children[p].append(u)
    top = set(sorted(children,key=lambda p:(-len(children[p]),p))[:10])
    bins = [[],[]]
    for u,ps in sorted(graph.items()):
        if ps:
            options = [i for i,p in enumerate(ps) if p in top]
            bins[bool(options)].append((u,ps,options or list(range(len(ps)))))
    return children,bins


def batches(bins,train):
    for seed in (range(61501,61517) if train else range(61517,61541)):
        rng = random.Random(seed)
        low,high = [[(u,ps,rng.choice(indices)) for u,ps,indices in rng.sample(pool,512)]
                    for pool in bins]
        levels = list(range(0 if train else 64,513,128))
        rng.shuffle(levels)
        for k in levels:
            edits = high[:k]+low[:512-k]
            rng.shuffle(edits)
            yield seed,k,edits


def score(weights,n):
    return weights['bias']+sum(v*tanh(w*(n/512)+b) for w,b,v in weights['hidden'])


def threshold(counts,savings):
    return int(((counts[None,:]<=np.arange(513)[:,None]) @ savings).argmax())


def fit(rows):
    counts = np.array([r['parents'] for r in rows])
    y = np.array([np.median(r['list'])-np.median(r['group']) for r in rows])/1e6
    start = now()
    stump = threshold(counts,y)
    middle = now()
    model = MLPRegressor(hidden_layer_sizes=(4,),activation='tanh',solver='lbfgs',
                         random_state=615,max_iter=1000).fit(counts[:,None]/512,y)
    weights = dict(hidden=np.column_stack((model.coefs_[0][0],model.intercepts_[0],
                                          model.coefs_[1][:,0])).tolist(),
                   bias=float(model.intercepts_[1][0]))
    trained = now()
    predicted = np.array([score(weights,n) for n in counts])
    project = threshold(counts,predicted)
    elapsed = [middle-start,trained-middle,now()-trained]
    expected = model.predict(np.arange(513)[:,None]/512)
    actual = np.array([score(weights,n) for n in range(513)])
    assert np.allclose(expected,actual) and np.array_equal(expected>0,actual>0)
    return dict(stump=stump,neural=weights,project=project),elapsed


def execute(children,edits,arm,models):
    if arm in ('list','group','route'):
        return remove(children,edits,arm)
    if arm=='local':
        groups = defaultdict(list)
        for u,ps,i in edits:
            groups[ps[i]].append(u)
        for p,items in groups.items():
            if len(items)<8:
                for u in items:
                    children[p].remove(u)
            else:
                pending = set(items)
                kept = []
                for u in children[p]:
                    if u in pending:
                        pending.remove(u)
                    else:
                        kept.append(u)
                if pending:
                    raise ValueError('missing edge')
                children[p] = kept
        return 'local'
    n = len({ps[i] for _,ps,i in edits})
    group = score(models[arm],n)>0 if arm=='neural' else n<=models[arm]
    return remove(children,edits,'group' if group else 'list')


def collect(path,children,bins,models=None):
    rows = []
    train = models is None
    methods = fixed if train else arms
    with path.open('x') as f:
        for seed,k,edits in batches(bins,train):
            rng = random.Random(seed*1024+k)
            touched = sorted({ps[i] for _,ps,i in edits})
            expected = {p:children[p].copy() for p in touched}
            assert len({u for u,_,_ in edits})==512
            for u,ps,i in edits:
                expected[ps[i]].remove(u)
            row = dict(seed=seed,hub=k,parents=len(touched),actions={})
            for _ in range(7):
                for arm in rng.sample(methods,len(methods)):
                    trial = {p:children[p].copy() for p in touched}
                    start = now()
                    action = execute(trial,edits,arm,models)
                    elapsed = now()-start
                    assert trial==expected and row['actions'].setdefault(arm,action)==action
                    row.setdefault(arm,[]).append(elapsed)
            print(json.dumps(row),file=f,flush=True)
            rows.append(row)
    return rows


def run(root,archive):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    _,graph,prep = load_db(archive)
    children,bins = pools(graph)
    start = now()
    train = collect(root/'train.jsonl',children,bins)
    collect_ns = now()-start
    models,fit_ns = fit(train)
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
                numpy=np.__version__,scipy=scipy.__version__,sklearn=sklearn.__version__,
                archive=digest,cpu=list(os.sched_getaffinity(0)),models=models,fit_ns=fit_ns,
                train_wall_ns=collect_ns,prep=prep,
                hardware=subprocess.getoutput("grep -m2 -E 'model name|MHz' /proc/cpuinfo"))
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    collect(root/'runs.jsonl',children,bins,models)


if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]))
