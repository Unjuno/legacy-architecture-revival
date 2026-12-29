"""Synthetic inverse collision programs, with a hidden self-pair convention."""
from itertools import combinations, permutations, product
from pathlib import Path
from time import perf_counter_ns as clock
import json
import os
import random
import subprocess
import sys

import numpy as np
import scipy
from scipy.stats import t
import sklearn
from sklearn.neural_network import MLPClassifier

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments.faustus_minimal.collision_program import PATTERNS, compile_table

names = sorted(PATTERNS)
edges = list(combinations(range(5), 2))
arms = ['copy', 'fit', 'direct', 'project']
queries = {i: [(0, n, ()), (1, n, ())] for i, n in enumerate(names)}


def families():
    remaining = set(product(range(2), repeat=10)) - {(0,)*10}
    groups = []
    while remaining:
        x = min(remaining)
        graph = {e for e, bit in zip(edges, x) if bit}
        orbit = {tuple(int(tuple(sorted((p[i], p[j]))) in graph) for i,j in edges)
                 for p in permutations(range(5))}
        assert orbit <= remaining
        remaining -= orbit
        groups.append(sorted(orbit))
    assert len(groups) == 33
    random.Random(596).shuffle(groups)
    return groups


def truth(x):
    neighbors = [set() for _ in names]
    for (i,j), bit in zip(edges, x, strict=True):
        if bit:
            neighbors[i].add(j)
            neighbors[j].add(i)
    return tuple(int(len(s) >= 2) for s in neighbors)


def options(x):
    degree = [sum(bit for e,bit in zip(edges,x) if i in e) for i in range(5)]
    return [tuple(int(d >= k) for d in degree) for k in range(6)]


def loss(a,b):
    return sum(i != j for i,j in zip(a,b,strict=True))


def build(x, arm, model, threshold):
    start = clock()
    if arm == 'copy':
        y = (0,)*5
    elif arm == 'fit':
        y = options(x)[threshold]
    else:
        y = tuple(map(int, model.predict([x])[0]))
        if arm == 'project':
            y = min(options(x), key=lambda z: loss(z,y))
    table = tuple((names[i], names[j], ('hit',))
                  for (i,j), bit in zip(edges+[(i,i) for i in range(5)], x+y, strict=True) if bit)
    made = clock()
    execute = compile_table(table)
    ready = clock()
    outputs = execute(queries)
    observed = [row['concept'] for row in outputs]
    done = clock()
    assert observed == [i for i,b in enumerate(y) if b]
    return y, [made-start, ready-made, done-ready]


def run(root):
    root.mkdir()
    os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})
    start = clock()
    groups = families()
    train = [x for g in groups[:17] for x in g]
    labels = list(map(truth, train))
    data_ns = clock()-start
    start = clock()
    scores = [sum(loss(options(x)[k], y) for x,y in zip(train, labels)) for k in range(6)]
    threshold = scores.index(min(scores))
    fit_ns = clock()-start
    meta = dict(python=sys.version, numpy=np.__version__, scipy=scipy.__version__,
                sklearn=sklearn.__version__, revision=subprocess.getoutput('git rev-parse HEAD'),
                cpu=list(os.sched_getaffinity(0)), hw=subprocess.getoutput("grep -m2 -E 'model name|MHz' /proc/cpuinfo"),
                data_ns=data_ns, fit_ns=fit_ns, scores=scores, sizes=list(map(len, groups)), training=[])
    with (root/'runs.jsonl').open('x') as f:
        for seed in range(59601,59611):
            rng = random.Random(seed)
            start = clock()
            model = MLPClassifier((32,), activation='tanh', random_state=seed,
                                  max_iter=200, learning_rate_init=.01).fit(train,labels)
            meta['training'].append([seed,clock()-start,model.n_iter_])
            for i,g in enumerate(groups[21:],21):
                for x in g:
                    row = dict(seed=seed, family=i, x=x, gold=truth(x))
                    for arm in rng.sample(arms,4):
                        row[arm] = build(x,arm,model,threshold)
                    print(json.dumps(row),file=f)
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')


def audit(root):
    groups = families()
    rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    meta = json.loads((root/'meta.json').read_text())
    assert meta['scores'].index(0) == 2
    expected = [(s,i,list(x)) for s in range(59601,59611)
                for i in range(21,33) for x in groups[i]]
    assert [(r['seed'],r['family'],r['x']) for r in rows] == expected
    result = {}
    for arm in arms:
        metrics = np.zeros((10,12,4))
        times = []
        for r in rows:
            x = tuple(r['x'])
            y, ns = r[arm]
            gold = r['gold']
            assert tuple(gold) == options(x)[2] and min(ns)>0
            assert len(y)==5 and set(y)<={0,1}
            if arm=='copy':
                assert not any(y)
            if arm=='fit':
                assert y==gold
            if arm=='project':
                assert tuple(y)==min(options(x),key=lambda z:loss(z,r['direct'][0]))
            error = loss(y,gold)
            metrics[r['seed']-59601,r['family']-21] += np.array(
                [error==0,1-error/5,error==5,error/5])/len(groups[r['family']])
            times.append(ns+[sum(ns)])
        result[arm] = dict(macro=metrics.mean(axis=(0,1)).tolist(),
                           exact=metrics[:,:,0].mean(axis=1).tolist(),
                           ns=np.quantile(times,[0,.5,1],axis=0).tolist(),
                           mean_ns=np.mean(times,axis=0).tolist())
    status = []
    for arm,target in [('copy',.05),('fit',-.01)]:
        diff = np.subtract(result['direct']['exact'],result[arm]['exact'])
        radius = t.ppf(.9875,9)*diff.std(ddof=1)/np.sqrt(10)
        lo,hi = diff.mean()-radius,diff.mean()+radius
        result['vs_'+arm] = [lo,diff.mean(),hi]
        status.append('PASS' if lo>=target else 'FAIL' if hi<target else 'UNCERTAIN')
    result['status'] = 'FAIL' if 'FAIL' in status else 'PASS' if set(status)=={'PASS'} else 'UNCERTAIN'
    path = root/'report.json'
    if path.exists():
        assert result==json.loads(path.read_text())
    else:
        path.write_text(json.dumps(result,indent=2)+'\n')
    print(len(rows),result['status'],result['vs_copy'],result['vs_fit'])
    for arm in arms:
        print(arm,result[arm]['macro'],result[arm]['mean_ns'])
    print(meta['data_ns'],meta['fit_ns'],np.mean(meta['training'],axis=0),sum(meta['sizes'][:17]))


if __name__ == '__main__':
    root = Path(sys.argv[1])
    if sys.argv[2:] != ['check']:
        run(root)
    audit(root)
