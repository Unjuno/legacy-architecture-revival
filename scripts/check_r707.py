"""Check integrals via latent-count expansion and all ranked outputs via scalar replay."""
from math import comb,log
from pathlib import Path
from itertools import combinations
import json
import random
import sys
import numpy as np
from r707 import task,GRID,SELF,PAIRS,save


def exact(x):
    coeff = np.array([1.])
    for ratio in np.exp(x):
        coeff = np.convolve(coeff,[1,ratio])
    mass = coeff/[comb(32,i) for i in range(33)]
    return mass@np.arange(1,34)/(34*sum(mass))


def evidence(rows):
    active = [set(combinations(bag,2)) for bag,y,u in rows]
    labels = [bool(y)^(u<.2) for bag,y,u in rows]
    return [4**sum((pair in a)==y for a,y in zip(active,labels)) for pair in PAIRS]


def check(root):
    hits,errors,costs = [],[],[]
    for seed in range(70701,70706):
        raw = json.loads((root/f'{seed}.json').read_text())
        rng = random.Random(seed+1000)
        for j,r in enumerate(raw['episodes']):
            batch = [task(rng,GRID[j//30]) for _ in range(52)]
            calibration = np.array([evidence(rows) for key,rows,order in batch[:32]])
            a = calibration[:,SELF].sum(1)
            ratios = np.sort(np.log(2*a/(calibration.sum(1)-a)))
            assert np.allclose(ratios,r['x'],atol=1e-9,rtol=0)
            assert abs(exact(ratios)-r['priors'][1])<1e-9
            errors.append(abs(np.array(r['priors'])-GRID[j//30]))
            costs.append(r['ns'])
            tasks = []
            for (key,rows,priority),(target,tops) in zip(batch[32:],r['test'],strict=True):
                assert key==target
                scores = evidence(rows)
                for p,top in zip(r['priors'],tops,strict=True):
                    rank = sorted(priority,key=lambda i:-round(log(scores[i])+log(2*p/(1-p))*(i in SELF),10))
                    assert rank[:2]==top
                tasks.append([[key==v[0],key in v] for v in tops])
            hits.append(np.mean(tasks,axis=0))
    h = np.array(hits).reshape(5,5,30,4,2)
    report = dict(hits=np.rint(h.sum((0,2))*20).astype(int).tolist(),
                  mae=np.mean(errors,axis=0).tolist(),ns=np.median(costs,axis=0).tolist())
    rng = np.random.default_rng(70799)
    for i,threshold in ((1,.02),(2,.01)):
        d = (h[...,i,1]-h[...,i-1,1]).reshape(25,30)
        samples = []
        for _ in range(100):
            draws = rng.integers(30,size=(100,25,30))
            samples.extend(d[np.arange(25)[:,None],draws].mean((1,2)))
        lo,hi = np.percentile(samples,[1.25,98.75])
        report[str(i)] = dict(delta=d.mean(),interval=[lo,hi],status='UNCERTAIN' if lo==hi
                              else 'PASS' if lo>=threshold else 'FAIL' if hi<threshold else 'UNCERTAIN')
    return report


if __name__=='__main__':
    root = Path(sys.argv[1])
    report = check(root)
    save(root/'report.json',report)
    print(report)
