"""Replay via explicit pair sets and beta integrals over latent counts."""
from itertools import combinations
from math import comb
import json
import numpy as np
from r709 import GRID, RATES, SELF, OTHER, task, save, Path, random, sys
from r707 import PAIRS


def replay(batch, j, observed_rates=None):
    active, labels = [], []
    for key, rows, _ in batch:
        for bag, y, u in rows:
            pairs = set(combinations(bag,2))
            assert y == (PAIRS[key] in pairs)
            active.append([pair in pairs for pair in PAIRS])
            labels.append(y != (u < (observed_rates or RATES[j])[int(not y)]))
    v = np.array(active).reshape(52,8,15)
    y = np.array(labels).reshape(52,8,1)
    scores, masses = [], []
    for k,(miss,alarm) in enumerate(RATES):
        prob = np.where(v,1-miss,alarm)
        likelihood = np.prod(np.where(y,prob,1-prob),axis=1)
        if k == 0:
            fixed = likelihood[32:].copy()
        coeff = [1.]
        for row in likelihood[:32]:
            coeff = np.convolve(coeff,[row[OTHER].mean(),row[SELF].mean()])
        beta = coeff / [33*comb(32,i) for i in range(33)]
        masses.append(beta.sum())
        prior = beta @ np.arange(1,34)/(34*beta.sum())
        likelihood[:,SELF] *= prior/5
        likelihood[:,OTHER] *= (1-prior)/10
        scores.append(likelihood[32:])
    w = np.array(masses)/sum(masses)
    joint = np.average(scores,axis=0,weights=w)
    if observed_rates is not None:
        j = int(w.argmax())
    return w,np.round(np.log([fixed,scores[0],joint,scores[j]]),10)


def check(root):
    hits = []
    for seed in range(70901,70906):
        rng = random.Random(seed)
        data = json.loads((root/f'{seed}.json').read_text())
        assert len(data)==250
        for i,(weights,outputs) in enumerate(data):
            batch = [task(rng,GRID[i//50]) for _ in range(52)]
            w, rows = replay(batch,i//10%5)
            assert np.allclose(w,weights,rtol=0,atol=1e-10)
            for t,((key,_,order),(target,tops)) in enumerate(zip(batch[32:],outputs,strict=True)):
                assert target==key
                for row,top in zip(rows[:,t],tops,strict=True):
                    assert sorted(order,key=lambda x:-row[x])[:2]==top
                hits.append([[int(top[0]==key),int(key in top)] for top in tops])
    h = np.array(hits).reshape(5,5,5,10,20,4,2)
    a,b = h[...,1,0],h[...,2,0]
    d = (b-a).mean(-1).reshape(125,10)
    rng = np.random.default_rng(70999)
    samples = [d[np.arange(125)[:,None],rng.integers(10,size=(100,125,10))].mean((1,2))
               for _ in range(100)]
    lo,hi = np.quantile(samples,[.025,.975])
    status = ('UNCERTAIN' if lo==hi else 'PASS' if lo>=.02 else
              'FAIL' if hi<.02 else 'UNCERTAIN')
    report = dict(hits=h.sum((0,1,3,4)).tolist(),delta=d.mean(),interval=[lo,hi],
                  flips=[int((b>a).sum()),int((b<a).sum()),int((b==a).sum())],status=status)
    print(report)
    save(root/'report.json',report)


if __name__ == '__main__':
    check(Path(sys.argv[1]))
