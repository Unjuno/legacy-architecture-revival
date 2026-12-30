"""Finite regrouping intervention. Preserve the archived score of every key."""
from itertools import product
from pathlib import Path
import json
import sys
import numpy as np
from scipy.optimize import linear_sum_assignment
from r628 import inventories, frame, gen, r626
from check_r621 import follows


def study():
    source = Path(__file__).resolve().parents[1]/'results/r628/probes.jsonl'
    scores = {k:v for r in map(json.loads,source.read_text().splitlines()) if not r['nonce']
              for k,v in r['scores'].items()}
    groups = [g for _,_,g in inventories()]
    moved = []
    for i,g in enumerate(groups):
        k = next(k for k in g if g[k]==i%4)
        moved.append((k,g.pop(k)))
    assignments = np.array(list(product(range(4),repeat=8)))
    counts = np.stack([(assignments==j).sum(axis=1) for j in range(4)],axis=1)
    rows = []
    used = set()
    for i,g in enumerate(groups):
        seed = 62901+i
        k,y = moved[i-1]
        g[k] = y
        assert used.isdisjoint(g)
        used.update(g)
        keys = sorted(g)
        forms = {}
        for j,r in enumerate(gen.REL):
            pool = [k for k in keys if g[k]==j]
            forms[r] = pool*(6//len(pool))
        cases = list(r626.stories(seed,forms,g,48))
        hist = np.bincount([g[k] for k in keys],minlength=4)
        assert sorted(hist)==[1,2,2,3]
        z = np.log([scores[k] for k in keys])
        ll = z[np.arange(8),assignments].sum(axis=1)
        soft = ll-np.maximum(counts-2,0).sum(axis=1)
        soft[counts.min(axis=1)==0] = -np.inf
        choices = dict(raw=z.argmax(axis=1),soft=assignments[soft.argmax()])
        for name,h in [('equal',[2]*4),('oracle',hist)]:
            labels = np.repeat(np.arange(4),h)
            _,cols = linear_sum_assignment(-z[:,labels])
            sol = labels[cols]
            assert np.isclose(z[np.arange(8),sol].sum(),max(ll[(counts==h).all(axis=1)]))
            choices[name] = sol
        arms = {}
        for name,sol in choices.items():
            table = dict(zip(keys,sol.tolist(),strict=True))
            execute = frame.executor(table,gen.REL)
            answers = []
            for s in cases:
                labels,a = execute(s)
                assert a==[follows(s,labels,q) for q in s['queries']]
                assert [follows(s,[g[frame.key(f)] for f in s['facts']],q) for q in s['queries']]==[True,False]
                answers.extend(a)
            hits = [int(a==b) for a,b in zip(answers,[True,False]*48,strict=True)]
            if name=='raw':
                baseline = hits
            delta = [x-y for x,y in zip(hits,baseline)]
            arms[name] = dict(table=table,answers=answers,metrics=[sum(hits),sum(table[k]!=g[k] for k in keys),
                delta.count(1),delta.count(-1)])
        assert arms['equal']['metrics'][1]>=1
        rows.append(dict(seed=seed,gold=g,arms=arms))
    assert used==set(scores) and len(used)==64
    totals = {k:np.sum([row['arms'][k]['metrics'] for row in rows],axis=0).tolist() for k in arms}
    diffs = [row['arms']['equal']['metrics'][0]-row['arms']['raw']['metrics'][0] for row in rows]
    d = sum(diffs)/768
    return dict(summary=dict(totals=totals,diffs=diffs,delta=d,status='PASS' if d>=.02 else 'FAIL'),rows=rows)


if __name__=='__main__':
    report = study()
    path = Path(sys.argv[1])
    if path.exists():
        assert json.loads(path.read_text())==report
    else:
        with path.open('x') as out:
            print(json.dumps(report),file=out)
    print(report['summary'])
