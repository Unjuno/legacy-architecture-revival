"""Fit one shared linear calibrator, then replay the frozen R630 cases."""
import json
import sys
from pathlib import Path
from time import perf_counter_ns as now
import numpy as np
from scipy.stats import t
from sklearn.linear_model import LogisticRegression
from evaluate_r630 import assign, cases, gen, inventories, r628
from check_r621 import follows


def study():
    root = Path(__file__).resolve().parents[1]/'results'
    def read(path):
        return list(map(json.loads,(root/path).read_text().splitlines()))
    train = read('r628/probes.jsonl')
    test = read('r630/probes.jsonl')[::2]
    prior = read('r630/rows.jsonl')
    start = now()
    lookup = {k:v for p in train if not p['nonce'] for k,v in p['scores'].items()}
    labels = {k:y for _,_,g in r628.inventories() for k,y in g.items()}
    net = LogisticRegression(C=1,solver='lbfgs',max_iter=1000)
    net.fit(np.log(list(lookup.values())),[labels[k] for k in lookup])
    costs = dict(fit_ns=now()-start,blocks=[])
    assert net.n_iter_.max()<1000 and len(lookup)==64
    rows = []
    for (seed,forms,gold),p,ref in zip(inventories(),test,prior,strict=True):
        assert seed==p['seed']==ref['seed'] and set(gold).isdisjoint(lookup)
        keys = sorted(gold)
        stories = cases(seed,forms,gold)
        truth = [True,False]*48
        direct = ref['rows']['direct']['answers']
        row = dict(seed=seed,direct=sum(a==b for a,b in zip(direct,truth)))
        times = {}
        for name in ('linear','presence'):
            start = now()
            x = np.log([p['scores'][k] for k in keys])
            prob = net.predict_proba(x)
            y = assign(prob) if name=='presence' else prob.argmax(axis=1)
            table = dict(zip(keys,y.tolist(),strict=True))
            run = r628.frame.executor(table,gen.REL)
            ready = now()
            answers = [v for s in stories for v in run(s)[1]]
            times[name] = [ready-start,now()-ready]
            assert answers==[follows(s,[table[r628.frame.key(f)] for f in s['facts']],q)
                             for s in stories for q in s['queries']]
            delta = [int(a==b)-int(c==b) for a,b,c in zip(answers,truth,direct,strict=True)]
            row[name] = dict(table=table,answers=answers,
                             metrics=[row['direct']+sum(delta),sum(table[k]!=gold[k] for k in keys),
                                      delta.count(1),delta.count(-1)])
        costs['blocks'].append(times)
        rows.append(row)
    d = np.array([r['linear']['metrics'][0]-r['direct'] for r in rows])/96
    radius = t.ppf(.975,11)*d.std(ddof=1)/np.sqrt(12)
    lo,hi = d.mean()-radius,d.mean()+radius
    totals = {k:np.sum([r[k]['metrics'] for r in rows],axis=0).tolist() for k in times}
    summary = dict(totals=totals,delta=d.mean(),interval=[lo,hi],
                   status='UNCERTAIN' if radius==0 else 'PASS' if lo>=-.01 else 'FAIL' if hi<-.01 else 'UNCERTAIN')
    return dict(summary=summary,rows=rows),costs


if __name__=='__main__':
    path = Path(sys.argv[1])
    report,costs = study()
    if path.exists():
        assert json.loads(path.read_text())['report']==report
    else:
        with path.open('x') as out:
            print(json.dumps(dict(report=report,costs=costs)),file=out)
    print(report['summary'],costs['fit_ns'])
