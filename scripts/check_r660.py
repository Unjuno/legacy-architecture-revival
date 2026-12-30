"""Verify all legal prefix scores independently and report outcome by gold size."""
import sys
from pathlib import Path
import json
from collections import Counter
import math
import numpy as np


def stats(sets,gold,subset):
    a,b = [sets[i] for i in subset],[gold[i] for i in subset]
    denom = sum(map(len,a))+sum(map(len,b))
    return dict(n=len(a),exact=sum(x==y for x,y in zip(a,b)),
                size=sum(len(x)==len(y) for x,y in zip(a,b)),
                f1=2*sum(len(x&y) for x,y in zip(a,b))/denom if denom else None)


def compare(p,q,gold,groups,threshold=.02):
    d = np.array([int(x==g)-int(y==g) for x,y,g in zip(p,q,gold,strict=True)])
    _,idx = np.unique(groups,return_inverse=True)
    sizes = np.bincount(idx)
    totals = np.bincount(idx,weights=d)
    draw = np.random.default_rng(63704).integers(len(sizes),size=(10000,len(sizes)))
    lo,hi = np.percentile(totals[draw].sum(axis=1)/sizes[draw].sum(axis=1),[2.5,97.5])
    status = 'UNCERTAIN' if lo==hi or len(sizes)<30 or len(d)<100 else (
        'PASS' if lo>=threshold else 'FAIL' if hi<threshold else 'UNCERTAIN')
    return dict(delta=d.mean(),interval=[lo,hi],status=status,gains=int((d==1).sum()),losses=int((d==-1).sum()))


def audit(path):
    result = json.loads(path.read_text())['result']
    w = result['meta']['coefficients']
    rows = result['rows']
    assert len(rows)==len(set(r['id'] for r in rows))
    gold = [set(r['gold']) for r in rows]
    groups = [r['group'] for r in rows]
    outputs = {}
    for row,target in zip(rows,gold):
        s = row['scores']
        assert len(s)==217 and all(map(math.isfinite,s))
        ids = sorted(range(len(s)),key=lambda j:-s[j])
        v = [s[i] for i in ids]
        c = row['counts']
        assert c['threshold']==sum(x>=.5 for x in v)
        assert c['rounded']==max(0,min(217,round(sum(v))))
        assert c['capped']==min(3,max(1,c['rounded']))
        def score(k):
            last = v[k-1] if k else 0
            nxt = v[k] if k<len(v) else 0
            delta = k-sum(v)
            f = [k,k*k,math.log1p(k),-abs(delta),-delta**2,sum(v[:k]),last,nxt,last-nxt,-abs(k-sum(x>.5 for x in v))]
            return sum(a*b for a,b in zip(f,w,strict=True))
        assert max(range(218),key=score)==c['prefix']
        for name,n in (c|{'oracle':len(target)}).items():
            assert 0<=n<=217
            outputs.setdefault(name,[]).append(set(ids[:n]))
    primary = compare(outputs['prefix'],outputs['rounded'],gold,groups)
    subsets = dict(all=list(range(len(rows))),no_shared=[i for i,r in enumerate(rows) if not r['overlap']],
                   unseen_subject=[i for i,r in enumerate(rows) if not r['seen']])
    for n in sorted(set(map(len,gold))):
        subsets[str(n)] = [i for i,t in enumerate(gold) if len(t)==n]
    report = dict(primary=primary,subjects=len(set(groups)),covered=sum(max(t)<217 for t in gold))
    for k,indices in subsets.items():
        report[k] = {m:stats(sets,gold,indices) for m,sets in outputs.items()}
    return report


if __name__=='__main__':
    root = Path(sys.argv[1])
    report = audit(root/'run.json')
    path = root/'report.json'
    if path.exists():
        assert json.loads(path.read_text())==report
    else:
        with path.open('x') as f:
            print(json.dumps(report,indent=2),file=f)
    print(report['primary'],report['subjects'],report['covered'],report['all'])
    for k,v in list(report.items())[4:]:
        print(k,v['prefix']['n'],[r['exact'] for r in v.values()])
