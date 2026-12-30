"""Finite output-space limits. Never write unseen label names or source text."""
from pathlib import Path
from collections import Counter
import sys
import numpy as np
from check_r638 import data,read,contrast,publish


def study(cache,source,models):
    train,test,vocab,_,truth = data(cache)
    counts = Counter(k for row in train for k in row['labels'])
    ranked = sorted(counts,key=lambda k:(-counts[k],k))
    assert ranked[:16]==vocab==read(source/'targets.json')['vocab']
    groups = [row['group'] for row in test]
    _,ids = np.unique(groups,return_inverse=True)
    sizes = np.bincount(ids)
    draw = np.random.default_rng(63704).integers(len(sizes),size=(10000,len(sizes)))
    report = dict(train_predicates=len(counts),coverage={},actual={},comparisons={})
    full = [set(row['labels']) for row in test]
    for n in sorted({8,16,32,64,len(ranked)}):
        bank = set(ranked[:n])
        missing = [len(row-bank) for row in full]
        possible = np.array(missing)==0
        totals = np.bincount(ids,weights=possible)
        bs = totals[draw].sum(axis=1)/sizes[draw].sum(axis=1)
        report['coverage'][str(n)] = dict(exact=int(possible.sum()),rate=possible.mean(),
            interval=np.percentile(bs,[2.5,97.5]).tolist(),omissions=missing)
    report['decision'] = 'PASS' if report['coverage']['16']['rate']>=.9 else 'FAIL'
    arms = {name:np.array(row['pred']) for name,row in read(models/'models.json').items() if isinstance(row,dict)}
    for k in ('dense','mlp63701','mlp63702','mlp63703'):
        arms[k] = np.array(read(source/(k+'.json'))['pred'])
        result = contrast(truth,arms['sparse'],arms[k],groups)
        result.pop('status')
        report['comparisons'][k] = result
    for k,p in arms.items():
        actual = np.array([{vocab[j] for j in np.flatnonzero(v)}==g for v,g in zip(p,full,strict=True)])
        partial = (truth==p).all(axis=1)
        assert np.array_equal(actual,partial&(np.array(report['coverage']['16']['omissions'])==0))
        report['actual'][k] = dict(full=int(actual.sum()),projected=int(partial.sum()),
                                  lost=int((partial&~actual).sum()))
    return report


if __name__=='__main__':
    cache,source,models,out = map(Path,sys.argv[1:])
    publish(out,study(cache,source,models))
