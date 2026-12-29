"""Offline generation of voting masks. All method inputs are observations and arity."""
import json
from pathlib import Path
import sys
from time import perf_counter_ns as now
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

BITS = 1 << np.arange(10)
SPACE = np.arange(1024)
X = ((SPACE[:,None]&BITS)>0).astype(int)


def bank(k):
    return SPACE[X.sum(1)==k]


def sample(rng, mask):
    ids = rng.choice(1024,32,replace=False)
    return ids, (2*(X[ids]@X[mask])>int(mask).bit_count()).astype(int)


def features(x,y):
    freq = x.mean(0)
    return np.c_[(x==y[:,None]).mean(0),freq,np.full(x.shape[1],y.mean()),abs(freq-.5)]


def train(rng):
    start = now()
    examples,labels = [],[]
    for mask in np.r_[bank(3),bank(7)]:
        ids,y = sample(rng,mask)
        examples.append(features(X[ids],y))
        labels.extend(X[mask])
    mid = now()
    head = make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000))
    head.fit(np.vstack(examples),labels)
    return head,[mid-start,now()-mid]


def build(method,ids,y,k,head,rng):
    x = X[ids]
    if method=='full':
        pool = bank(k)
    elif method=='random':
        pool = rng.choice(bank(k),min(16,len(bank(k))),replace=False)
    else:
        scores = (head.decision_function(features(x,y)) if method.startswith('learned')
                  else (x==y[:,None]).mean(0))
        rank = np.argsort(-scores,kind='stable')
        mask = int(BITS[rank[:k]].sum())
        if not method.endswith('16'):
            return mask,[mask]
        swaps = sorted((scores[i]-scores[j],int(mask^BITS[i]^BITS[j]))
                       for i in rank[:k] for j in rank[k:])
        pool = np.array([mask]+[m for _,m in swaps[:15]])
    votes = 2*(X[pool]@x.T)>k
    pick = int(pool[(votes==y).sum(1).argmax()])
    return pick,pool


def validate(mask,k):
    if type(mask)!=int or not 0<mask<1024 or mask.bit_count()!=k:
        raise ValueError('invalid voting rule')


def study(seed):
    tr,te,rd,order = [np.random.default_rng(s) for s in np.random.SeedSequence(seed).spawn(4)]
    head,costs = train(tr)
    methods = ['full','random','hand','hand16','learned','learned16']
    for m in bank(1):
        ids,y = sample(tr,m)
        for method in methods:
            validate(build(method,ids,y,1,head,rd)[0],1)
    rows = []
    for mask in bank(5):
        ids,y = sample(te,mask)
        arms = {}
        for method in order.permutation(methods):
            start = now()
            pick,pool = build(method,ids,y,5,head,rd)
            validate(pick,5)
            elapsed = now()-start
            arms[str(method)] = dict(pick=pick,ns=elapsed,hit=bool(mask in pool),
                                     pool=None if method=='full' else list(map(int,pool)))
        rows.append(dict(mask=int(mask),ids=ids.tolist(),labels=y.tolist(),arms=arms))
    return dict(seed=seed,offline_ns=costs,rows=rows)


if __name__=='__main__':
    for seed in range(67301,67306):
        run = study(seed)
        with (Path(sys.argv[1])/f'{seed}.json').open('x') as f:
            print(json.dumps(run),file=f)
