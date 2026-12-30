"""Predict the active relation set from pooled frame scores, without test labels."""
from itertools import product
import json
from pathlib import Path
import sys
from time import perf_counter_ns as now
import numpy as np
from scipy.stats import t
from sklearn.linear_model import LogisticRegression
from evaluate_r632 import accuracy,calibrator,decode,r628,gen


def features(p):
    return np.concatenate((p.max(axis=1),p.sum(axis=1)),axis=1)


def train(seed,pool):
    rng = np.random.default_rng(seed)
    tasks,targets = [],[]
    for _ in range(1024):
        missing = int(rng.integers(4)) if rng.integers(2) else 4
        active = [j for j in range(4) if j!=missing]
        y = active+rng.choice(active,6-len(active)).tolist()
        tasks.append(np.vstack([rng.choice(pool[j],y.count(j),replace=False) for j in active]))
        targets.append(missing)
    net = LogisticRegression(C=1,solver='lbfgs',max_iter=1000)
    net.fit(features(np.array(tasks)),targets)
    assert net.n_iter_.max()<1000
    return net


def study():
    root = Path(__file__).resolve().parents[1]/'results'
    def read(file):
        return list(map(json.loads,(root/file).read_text().splitlines()))
    start = now()
    linear = calibrator()
    scores = {k:v for p in read('r628/probes.jsonl') if not p['nonce'] for k,v in p['scores'].items()}
    labels = {k:j for _,_,g in r628.inventories() for k,j in g.items()}
    pool = [linear.predict_proba(np.log([scores[k] for k,j in labels.items() if j==i])) for i in range(4)]
    costs = dict(setup=now()-start,train=[],build=[])
    rows = read('r632/rows.jsonl')
    outputs = []
    all_y = np.array(list(product(range(4),repeat=6)))
    masks = {i:np.array([set(y)==set(range(4))-{i} for y in all_y]) for i in range(5)}
    for p in read('r632/probes.jsonl')[::2]:
        seed = p['seed']
        start = now()
        selector = train(seed,pool)
        costs['train'].append(now()-start)
        for row in rows:
            if row['seed']!=seed:
                continue
            keys = row['keys']
            assert set(keys).isdisjoint(scores)
            x = np.array([p['scores'][k] for k in keys])
            start = now()
            pr = linear.predict_proba(np.log(x))
            missing = int(selector.predict(features(pr[None]))[0])
            active = set(range(4))-{missing}
            y = decode('support',x,linear,active)
            r628.frame.executor(dict(zip(keys,y.tolist())),gen.REL)
            costs['build'].append(now()-start)
            z = np.log(pr)
            assert set(y)==active
            assert np.isclose(z[np.arange(6),y].sum(),z[np.arange(6),all_y[masks[missing]]].sum(axis=1).max())
            truth = set(row['truth'])
            prior = pr.argmax(axis=1)
            assert prior.tolist()==row['arms']['linear']['y']
            assert np.array_equal(prior,decode('support',x,linear,set(prior)))
            errors = int((y!=row['truth']).sum())
            outputs.append(dict(seed=seed,keys=keys,missing=missing,y=y.tolist(),full=len(truth)==4,
                values=[np.mean(accuracy(errors)),np.mean(row['arms']['linear']['accuracy']),
                        np.mean(row['arms']['support']['accuracy']),int(active==truth),int(set(prior)==truth)]))
    assert len(outputs)==336
    summary = {}
    differences = []
    for full,n in [(False,4),(True,24)]:
        x = np.array([r['values'] for r in outputs if r['full']==full]).reshape(12,n,5)
        summary['full' if full else 'missing'] = x.mean(axis=(0,1)).tolist()
        differences.append((x[:,:,0]-x[:,:,1]).mean(axis=1))
    d = np.mean(differences,axis=0)
    radius = t.ppf(.975,11)*d.std(ddof=1)/np.sqrt(12)
    lo,hi = d.mean()-radius,d.mean()+radius
    summary.update(delta=d.mean(),interval=[lo,hi],status='UNCERTAIN' if radius==0 else
                   'PASS' if lo>=.005 else 'FAIL' if hi<.005 else 'UNCERTAIN')
    return dict(summary=summary,rows=outputs),costs


if __name__=='__main__':
    path = Path(sys.argv[1])
    report,costs = study()
    if path.exists():
        assert json.loads(path.read_text())['report']==report
    else:
        with path.open('x') as out:
            print(json.dumps(dict(report=report,ns=costs)),file=out)
    print(report['summary'])
    for key in ('train','build'):
        print(key,np.percentile(costs[key],[0,50,100]))
