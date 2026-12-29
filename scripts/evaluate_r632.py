"""Compile R632 policies. Only the support diagnostic receives the true label set."""
from itertools import combinations, product
import json
from pathlib import Path
import sys
from time import perf_counter_ns as now
import numpy as np
from scipy.optimize import linear_sum_assignment
from sklearn.linear_model import LogisticRegression
from r632 import inventories,r628,gen

arms = ['raw','linear','mandatory','soft','support']


def calibrator():
    root = Path(__file__).resolve().parents[1]/'results/r628'
    rows = map(json.loads,(root/'probes.jsonl').read_text().splitlines())
    pool = {k:v for row in rows if not row['nonce'] for k,v in row['scores'].items()}
    gold = {k:y for _,_,g in r628.inventories() for k,y in g.items()}
    assert set(pool)==set(gold) and len(pool)==64
    net = LogisticRegression(C=1,solver='lbfgs',max_iter=1000)
    net.fit(np.log(list(pool.values())),[gold[k] for k in pool])
    assert net.n_iter_.max()<1000
    return net


def decode(name,x,net,support=None):
    if name=='raw':
        return x.argmax(axis=1)
    z = net.predict_log_proba(np.log(x))
    if name=='linear':
        return z.argmax(axis=1)
    labels = np.array(sorted(support) if name=='support' else list(range(4)))
    scores = z[:,labels]
    # Each mandatory slot may be used once. For soft coverage add six
    # free slots so any bonus slot can be skipped.
    soft = name=='soft'
    free = len(x) if soft else len(x)-len(labels)
    matrix = np.c_[scores+int(soft),np.repeat(scores.max(axis=1)[:,None],free,axis=1)]
    _,cols = linear_sum_assignment(-matrix)
    local = np.where(cols<len(labels),cols,scores.argmax(axis=1))
    return labels[local]


def accuracy(errors):
    p = 1-errors/6
    return [(1+p**d-(1-p)*p**(d-1)/3)/2 for d in (2,3,4)]


def run(root):
    start = now()
    net = calibrator()
    fit_ns = now()-start
    rows = [r for r in map(json.loads,(root/'probes.jsonl').read_text().splitlines()) if not r['nonce']]
    with (root/'rows.jsonl').open('x') as out:
        for (seed,_,gold),probe in zip(inventories(),rows,strict=True):
            assert seed==probe['seed'] and sorted(probe['scores'])==sorted(gold)
            for keys in combinations(sorted(gold),6):
                x = np.array([probe['scores'][k] for k in keys])
                truth = [gold[k] for k in keys]
                support = set(truth)
                results = {}
                for name in arms:
                    start = now()
                    y = decode(name,x,net,support if name=='support' else None)
                    mid = now()
                    table = dict(zip(keys,y.tolist(),strict=True))
                    r628.frame.executor(table,gen.REL)
                    elapsed = now()-mid
                    errors = int((y!=truth).sum())
                    results[name] = dict(y=y.tolist(),errors=errors,accuracy=accuracy(errors),
                                         ns=[mid-start,elapsed])
                print(json.dumps(dict(seed=seed,keys=keys,truth=truth,arms=results)),file=out)
    (root/'fit.json').write_text(json.dumps(dict(fit_ns=fit_ns))+'\n')


if __name__=='__main__':
    run(Path(sys.argv[1]))
