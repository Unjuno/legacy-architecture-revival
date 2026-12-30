"""Verify archived decisions by exhaustive optimization and independent DFS."""
from pathlib import Path
from itertools import product
import json
import sys
import numpy as np
from scipy.stats import t
from check_r621 import follows
from evaluate_r630 import cases, inventories, r628, hist, fit, build


def audit(root,refit=False):
    def read(file):
        return [json.loads(line) for line in (root/file).read_text().splitlines()]
    probes = read('probes.jsonl')
    assert len(probes)==24
    assignments = np.array(list(product(range(4),repeat=6)))
    counts = np.stack([(assignments==j).sum(axis=1) for j in range(4)],axis=1)
    records = read('rows.jsonl')
    metrics,times = {},{}
    for i,((seed,forms,gold),record) in enumerate(zip(inventories(),records,strict=True)):
        assert record['seed']==seed
        keys = sorted(gold)
        a,b = probes[2*i:2*i+2]
        for j,p in enumerate((a,b)):
            assert p['seed']==seed and p['nonce']==bool(j) and sorted(p['scores'])==keys
            assert all(len(v)==4 and min(v)>0 and abs(sum(v)-1)<1e-5 for v in p['scores'].values())
        x = np.array([a['scores'][k] for k in keys])
        scores = np.log(x)[np.arange(6),assignments].sum(axis=1)
        truth = np.array([gold[k] for k in keys])
        target = np.bincount(truth)
        stories = cases(seed,forms,gold)
        def answers(table):
            return np.array([follows(s,[table[r628.frame.key(f)] for f in s['facts']],q)
                             for s in stories for q in s['queries']])
        reference = answers(gold)
        assert reference.tolist()==[True,False]*48
        rows = record['rows']
        baseline = answers(rows['raw']['table'])==reference
        if refit:
            models,_ = fit(seed)
        for name,row in rows.items():
            table = row['table']
            assert sorted(table)==keys
            y = np.array([table[k] for k in keys])
            h = np.bincount(y,minlength=4)
            if name in ('raw','nonce'):
                source = a if name=='raw' else b
                assert all(np.argmax(source['scores'][k])==table[k] for k in keys)
            if name in ('count','local','direct') and refit:
                assert np.array_equal(y,build(name,a['scores'],keys,models,None))
            if name in ('count','rounded','presence','oracle'):
                assert min(h)>0
                mask = counts.min(axis=1)>0 if name=='presence' else (counts==h).all(axis=1)
                assert np.isclose(np.log(x)[np.arange(6),y].sum(),scores[mask].max())
                if name=='oracle':
                    assert np.array_equal(h,target)
                if name=='rounded':
                    assert np.isclose(np.linalg.norm(h-x.sum(axis=0)),min(np.linalg.norm(v-x.sum(axis=0)) for v in hist))
            pred = answers(table)
            assert pred.tolist()==row['answers']
            hits = pred==reference
            metrics.setdefault(name,[]).append([int(hits.sum()),int((y!=truth).sum()),int(np.array_equal(h,target)),
                int((hits&~baseline).sum()),int((~hits&baseline).sum()),int(np.array_equal(y,truth))])
            times.setdefault(name,[]).append(row['ns'])
    assert len(records)==12
    d = (np.array(metrics['count'])[:,0]-np.array(metrics['presence'])[:,0])/96
    radius = t.ppf(.975,11)*d.std(ddof=1)/np.sqrt(12)
    lo,hi = d.mean()-radius,d.mean()+radius
    def stats(values):
        return np.percentile(np.array(values)/1e6,[0,50,100],axis=0).tolist()
    return dict(metrics=metrics,totals={k:np.sum(v,axis=0).tolist() for k,v in metrics.items()},
                primary=dict(delta=d.mean(),interval=[lo,hi],status='UNCERTAIN' if radius==0 else
                             'PASS' if lo>=.02 else 'FAIL' if hi<.02 else 'UNCERTAIN'),
                ms={k:stats(v) for k,v in times.items()},
                fit_ms={k:stats([r['fit'][k] for r in records]) for k in records[0]['fit']},
                probe_ms=[stats([p['ns'] for p in probes[j::2]]) for j in range(2)])


if __name__=='__main__':
    root = Path(sys.argv[1])
    report = audit(root,'--refit' in sys.argv)
    path = root/'report.json'
    if path.exists():
        assert json.loads(path.read_text())==report
    else:
        with path.open('x') as out:
            print(json.dumps(report,indent=2),file=out)
    print(report['totals'],report['primary'],report['fit_ms'],report['probe_ms'])
