"""Replay proposal costs with a conservative tie fallback."""
from pathlib import Path
from time import perf_counter_ns as now
import json
import sys
import numpy as np
from r673 import BITS, X, build, train, validate
from r665 import save


class Compiled:
    def __init__(self,head):
        self.head = head
        self.w = head[-1].coef_[0]/head[0].scale_
        self.b = head[-1].intercept_[0]-self.w@head[0].mean_

    def decision_function(self,x):
        scores = x@self.w+self.b
        v = np.sort(scores)
        costs = np.sort((v[5:,None]-v[None,:5]).ravel())
        self.fallback = min(np.diff(v).min(),np.diff(costs).min())<=1e-10
        return self.head.decision_function(x) if self.fallback else scores


def neighborhood(ids,y):
    x = X[ids]
    scores = (x==y[:,None]).mean(0)
    rank = np.argsort(-scores,kind='stable')
    mask = int(BITS[rank[:5]].sum())
    swaps = sorted((scores[i]-scores[j],int(mask^BITS[i]^BITS[j]))
                   for i in rank[:5] for j in rank[5:])
    pool = np.array([mask]+[m for _,m in swaps])
    votes = 2*(X[pool]@x.T)>5
    return int(pool[(votes==y).sum(1).argmax()]),pool


def replay(seed):
    raw = json.loads(Path(f'results/r673/{seed}.json').read_text())
    head,_ = train(np.random.default_rng(np.random.SeedSequence(seed).spawn(4)[0]))
    start = now()
    compact = Compiled(head)
    compile_ns = now()-start
    rng = np.random.default_rng(seed+100)
    rows = []
    for r in raw['rows']:
        ids,y = np.array(r['ids']),np.array(r['labels'])
        times = {name:[] for name in ['hand16','full','compiled','hand26']}
        for _ in range(3):
            for name in rng.permutation(list(times)):
                start = now()
                if name=='hand26':
                    p,pool = neighborhood(ids,y)
                elif name=='compiled':
                    p,pool = build('learned16',ids,y,5,compact,None)
                else:
                    p,pool = build(name,ids,y,5,None,None)
                validate(p,5)
                times[name].append(now()-start)
                if name=='hand26':
                    original = r['arms']['hand16']['pool']
                    assert pool[:16].tolist()==original
                    assert set(pool)=={m for m in range(1024) if m.bit_count()==5 and
                                       (m^original[0]).bit_count()<=2}
                    assert p==min(pool,key=lambda m:sum(((int(i&m).bit_count()>=3)!=t)
                                                        for i,t in zip(ids,y)))
                    pick = p
                else:
                    ref = r['arms']['learned16' if name=='compiled' else name]
                    assert p==ref['pick']
                    if name!='full':
                        assert list(pool)==ref['pool']
        rows.append(dict(mask=r['mask'],hand26=pick,ns=times,fallback=bool(compact.fallback)))
    return dict(seed=seed,compile_ns=compile_ns,rows=rows)


if __name__=='__main__':
    for seed in range(67301,67306):
        save(Path(sys.argv[1])/f'{seed}.json',replay(seed))
