"""Verify splits and archived membership sets. Report subject-cluster uncertainty."""
import json
from pathlib import Path
import sys
import numpy as np
from evaluate_r638 import data,split


def read(path):
    return json.loads(path.read_text())


def summarize(y,train,p):
    empty = ~y.any(axis=1)
    seen = set(map(tuple,train))
    novel = np.array([tuple(row) not in seen for row in y])
    exact = (y==p).all(axis=1)
    result = dict(exact=exact.mean(),micro_f1=2*(p*y).sum()/(p.sum()+y.sum()),
                  predicted_empty=(~p.any(axis=1)).mean(),positives=int(p.sum()))
    for label,mask in [('empty',empty),('nonempty',~empty),('unseen',novel)]:
        result[label] = [int(mask.sum()),float(exact[mask].mean()) if mask.any() else None]
    return result


def contrast(y,p,q,groups):
    d = (p==y).all(axis=1).astype(int)-(q==y).all(axis=1).astype(int)
    _,ids = np.unique(groups,return_inverse=True)
    totals = np.bincount(ids,weights=d)
    sizes = np.bincount(ids)
    draw = np.random.default_rng(63704).integers(len(sizes),size=(10000,len(sizes)))
    bs = totals[draw].sum(axis=1)/sizes[draw].sum(axis=1)
    lo,hi = np.percentile(bs,[2.5,97.5])
    return dict(delta=d.mean(),interval=[lo,hi],gains=int((d==1).sum()),losses=int((d==-1).sum()),
                status='UNCERTAIN' if hi==lo else 'PASS' if lo>=-.01 else 'FAIL' if hi<-.01 else 'UNCERTAIN')


def audit(cache,root):
    train,test,vocab,y,t = data(cache)
    target = read(root/'targets.json')
    assert target['vocab']==vocab and y.tolist()==target['train'] and t.tolist()==target['truth']
    assert target['groups']==[r['group'] for r in test]
    for key in ('subject','norm','group'):
        assert {r[key] for r in train}.isdisjoint(r[key] for r in test)
    assert {k for r in train for k in r['triples']}.isdisjoint(k for r in test for k in r['triples'])
    from scipy.cluster.hierarchy import DisjointSet
    ds = DisjointSet(r['subject'] for r in test)
    seen = {}
    for r in test:
        for k in [r['norm'],*r['triples']]:
            ds.merge(r['subject'],seen.setdefault(k,r['subject']))
    components = [ds[r['subject']] for r in test]
    result = dict(groups=len(set(target['groups'])),components=len(set(components)),
                  largest=max(components.count(k) for k in set(components)))
    arms = {}
    for name in ['sparse','dense','fusion','mlp63701','mlp63702','mlp63703']:
        p = np.array(read(root/(name+'.json'))['pred'])
        assert p.shape==t.shape and np.isin(p,[0,1]).all()
        arms[name] = p
        result[name] = summarize(t,y,p)
    result['primary'] = contrast(t,arms['sparse'],arms['fusion'],target['groups'])
    result['component_sensitivity'] = contrast(t,arms['sparse'],arms['fusion'],components)
    result['component_sensitivity']['status'] = 'descriptive'
    return result


def publish(out,report):
    if out.exists():
        assert read(out)==report
    else:
        with out.open('x') as f:
            print(json.dumps(report,indent=2),file=f)
    print(json.dumps(report))


if __name__=='__main__':
    root = Path(sys.argv[2])
    publish(root/'report.json',audit(Path(sys.argv[1]),root))
