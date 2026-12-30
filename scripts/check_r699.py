"""Check selected rules against independent scalar scores and resample episodes."""
from pathlib import Path
import json
import random
import sys
from itertools import combinations
from math import sqrt,log
import numpy as np
from r699 import fits,tasks,REGIMES,CHANNELS,PAIRS,likelihood,save


def validate(e,arms,seed):
    w = fits(seed)
    rng = random.Random(e)
    u = [rng.random() for _ in range(128)]
    totals = []
    for k,arm in enumerate(arms):
        rates = CHANNELS[REGIMES[k]]
        weights = w+[[1,0,0,1]]
        for j,(a,b,choices,*_) in enumerate(arm['panels']):
            n = [4,16,64][j]
            bits = [v<rates[i%2] for i,v in enumerate(u[:2*n])]
            assert [a,b]==[sum(bits[::2]),sum(bits[1::2])]
            ll = [sum(v[2*(i%2)+(int(bit)^(i%2))] for i,bit in enumerate(bits)) for v in w]
            assert choices==[max((i,1-i),key=ll.__getitem__) for i in (0,1)]
            weights.append(likelihood((a+1)/(n+2),(b+1)/(n+2)))
        hits = [0]*6
        for t,(target,rows,priority) in enumerate(tasks(e+10000000)):
            active = [set(combinations(bag,2)) for bag,_,_ in rows]
            y = [int((PAIRS[target] in p)^(v<rates[0 if PAIRS[target] in p else 1]))
                 for p,(_,_,v) in zip(active,rows)]
            cells = []
            for pair in PAIRS:
                idx = [3-2*(pair in p)-bit for p,bit in zip(active,y)]
                cells.append([idx.count(i) for i in range(4)])
            for i,v in enumerate(weights):
                scores = [round(sum(x*z for x,z in zip(c,v)),10) for c in cells]
                first,second = sorted(priority,key=lambda j:-scores[j])[:2]
                pick = first if first==target else second
                assert pick==arm['outcomes'][i][0][t]
                hits[i] += pick==target
        totals.append(hits)
    return totals


def compare(d,threshold):
    rng = np.random.default_rng(69999)
    draws = rng.integers(100,size=(10000,5,100))
    samples = d.reshape(5,100)[np.arange(5)[:,None],draws].mean((1,2))
    lo,hi = np.percentile(samples,[2.5/6,100-2.5/6])
    return dict(delta=d.mean(),interval=[lo,hi],status='UNCERTAIN' if lo==hi else
                'PASS' if lo>=threshold else 'FAIL' if hi<threshold else 'UNCERTAIN')


def audit(root):
    episodes = []
    for seed in range(69901,69906):
        raw = json.loads((root/f'{seed}.json').read_text())
        for j,(e,arms) in enumerate(raw['episodes']):
            assert e==seed*100+j
            episodes.append((validate(e,arms,seed),arms))
    result = {}
    for k,key in enumerate(REGIMES):
        hits = np.array([h[k] for h,_ in episodes])
        stats = dict(matched=int(hits[:,k].sum()),stale=int(hits[:,1-k].sum()),
                     agreement=int(hits[:,2].sum()))
        for j,n in enumerate((8,32,128)):
            panels = [a[k]['panels'][j] for _,a in episodes]
            dec = np.array([p[2] for p in panels])
            switched = hits[np.arange(len(hits)),dec[:,1-k]]
            stable = hits[np.arange(len(hits)),dec[:,k]]
            stats[str(n)] = dict(switched=int(switched.sum()),stable=int(stable.sum()),
                rebuilt=int(hits[:,3+j].sum()),miss=int((dec[:,1-k]!=k).sum()),
                false=int((dec[:,k]!=k).sum()),median_ns=np.median([p[3:] for p in panels],axis=0).tolist())
            if n==32:
                stats['gain'] = compare((switched-hits[:,1-k])/20,.05)
                stats['retain'] = compare((switched-hits[:,k])/20,-.01)
                rate = stats['32']['false']/500
                radius = sqrt(log(240)/1000)
                stats['false'] = dict(rate=rate,interval=[max(0,rate-radius),min(1,rate+radius)],
                    status='PASS' if rate+radius<=.05 else 'FAIL' if rate-radius>.05 else 'UNCERTAIN')
        result[key] = stats
        print(key,stats)
    states = [s[m]['status'] for s in result.values() for m in ('gain','retain','false')]
    result['status'] = 'FAIL' if 'FAIL' in states else 'UNCERTAIN' if 'UNCERTAIN' in states else 'PASS'
    return result


if __name__=='__main__':
    root = Path(sys.argv[1])
    save(root/'report.json',audit(root))
