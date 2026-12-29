"""Refit all R648 interventions via Cholesky factors, without the influence matrix."""
from pathlib import Path
import sys
import random
import numpy as np
from scipy.linalg import cho_factor,cho_solve
from scipy.sparse import vstack
from r645 import ROOT,read,data,support,sparse


def check(cache):
    rows = read(ROOT/'results/r648/report.json')['report']['rows']
    source = read(ROOT/'results/r647/report.json')['report']['rows']
    hard,own,gold = [source[name]['labels'] for name in ('hard','self','projected')]
    train,test,_,_,_ = data(cache)
    extra = support(cache,test)
    labels = sorted({k for r in train for k in r['labels']})
    assert gold==[labels.index(r['labels'][0]) if r['labels'][0] in labels else -1 for r in extra]
    x,z,vec = sparse(train,test,True)
    x = vstack([x,vec.transform([r['text'] for r in extra])])
    k = (x@x.T).toarray()
    m = k.mean(axis=0)
    factor = cho_factor(k-m-m[:,None]+m.mean()+.1*np.eye(len(k)))
    y = np.zeros((len(k),len(labels)))
    for i,r in enumerate(train):
        y[i,[labels.index(v) for v in r['labels']]] = 1
    disagreement = {i for i,(a,b) in enumerate(zip(hard,own)) if a!=b}
    expected = dict(shared=[i for i,g in enumerate(gold) if i not in disagreement and hard[i]!=g],
                    disagree=sorted(disagreement),all=list(range(len(gold))))
    for mask in range(8):
        expected[str(mask)] = sorted(i for i in disagreement if mask & (
            1 if hard[i]==gold[i] else 2 if own[i]==gold[i] else 4))
    for seed in range(64801,64813):
        order = list(range(len(gold)))
        random.Random(seed).shuffle(order)
        expected['uniform'+str(seed)] = sorted(order[:63])
        expected['target'+str(seed)] = sorted([i for i in order if i in disagreement][:63])
    assert set(rows)==set(expected)
    for key,review in expected.items():
        assert review==rows[key]['indices']
        assigned = hard.copy()
        for i in review:
            assigned[i] = own[i] if key.isdigit() else gold[i]
        y[len(train):] = 0
        for i,j in enumerate(assigned,len(train)):
            if j>=0:
                y[i,j] = 1
        alpha = cho_solve(factor,y-y.mean(axis=0))
        alpha -= alpha.mean(axis=0)
        # Expand to primal, then score. No stored response coefficients.
        scores = z@(x.T@alpha)+y.mean(axis=0)-m@alpha
        hits = []
        for score,r in zip(scores,test,strict=True):
            n = max(1,min(3,round(sum(score))))
            top = np.argsort(-score,kind='stable')[:n]
            hits.append(int({labels[j] for j in top}==set(r['labels'])))
        assert hits==rows[key]['hits'] and sum(hits)==rows[key]['exact']
    print('All',len(rows),'refits reproduced every exact-set outcome')


if __name__=='__main__':
    check(Path(sys.argv[1]))
