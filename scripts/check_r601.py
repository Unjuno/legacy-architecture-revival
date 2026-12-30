"""Independent recursive verification and paired summaries."""
from functools import lru_cache
from pathlib import Path
import json
import random
import sys
import numpy as np
from scipy.stats import t
from r601 import groups, seeds, arms, task, masks, families


def verify(row):
    h = row['h']
    @lru_cache(None)
    def best(pool,axes,depth,greedy):
        if not depth:
            j = max(pool,key=h.__getitem__)
            return (sum(h[i] for i in pool) if greedy else h[j]),j
        choices = []
        for a in axes:
            left,right = [tuple(j for j in pool if masks[j][a]==v) for v in [0,1]]
            rest = tuple(b for b in axes if b!=a)
            x,l = best(left,rest,depth-1,greedy)
            y,r = best(right,rest,depth-1,greedy)
            score = -abs(x-y) if greedy else x+y
            choices.append((score,x+y,[a,l,r]))
        _,value,tree = max(choices,key=lambda p:p[0])
        return value,tree
    for arm in arms:
        tree,guesses,times = row[arm]
        if arm!='neural':
            if arm=='greedy':
                # Greedy needs leaf mass instead of the winning mask count.
                best.cache_clear()
            assert tree==best(tuple(range(32)),tuple(range(5)),row['depth'],arm=='greedy')[1]
        assert len(times)==3 and all(b>0 and min(v)>0 and len(v)==32 for b,v in times)
        assert len(guesses)==32
        for j,m in enumerate(masks):
            node = tree
            asked = set()
            for _ in range(row['depth']):
                a = node[0]
                assert a in range(5) and a not in asked
                asked.add(a)
                node = node[1+m[a]]
            pool = [i for i,q in enumerate(masks) if all(q[a]==m[a] for a in asked)]
            assert node==guesses[j]==max(pool,key=h.__getitem__)
    best.cache_clear()


def audit(root):
    rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    data = groups()
    graphs = [x for g in families()[21:] for x in g]
    assert len(rows)==768
    report = {}
    for d in (2,3):
        subset = [r for r in rows if r['depth']==d]
        it = iter(subset)
        for seed in seeds:
            rng = random.Random(-seed)
            for i in range(22,38):
                for _ in range(6):
                    h,w = task(data[i],rng)
                    x = rng.choice(graphs)
                    for rep in range(3):
                        rng.sample(arms,len(arms))
                    r = next(it)
                    assert [seed,i,h.tolist(),w.tolist(),list(x)]==[r[k] for k in ('seed','family','h','w','graph')]
                    verify(r)
        stats = report[str(d)] = {}
        means = {}
        for arm in arms:
            accuracy,measurements = [],[]
            for r in subset:
                tree,guess,times = r[arm]
                accuracy.append(sum(r['w'][j] for j,g in enumerate(guess) if j==g)/160)
                measurements.append([[b,np.dot(v,r['w'])/160,b+np.dot(v,r['w'])/160] for b,v in times])
            typical = np.median(measurements,axis=1)
            means[arm] = typical[:,2].reshape(4,16,6).mean(axis=(0,2))
            stats[arm] = dict(exact=np.mean(accuracy),seed=np.array(accuracy).reshape(4,-1).mean(1).tolist(),
                              mean_ns=typical.mean(0).tolist(),range_ns=np.quantile(measurements,[0,.5,1],axis=(0,1)).tolist())
            print(d,arm,stats[arm]['exact'],typical.mean(0))
        delta = 1-means['dp']/means['enum']
        radius = t.ppf(.975,15)*delta.std(ddof=1)/4
        stats['saving'] = [delta.mean()-radius,delta.mean(),delta.mean()+radius]
        print(stats['saving'])
    lo,_,hi = report['3']['saving']
    report['status'] = 'PASS' if lo>=.5 else 'FAIL' if hi<.5 else 'UNCERTAIN'
    path = root/'report.json'
    if path.exists():
        assert json.loads(path.read_text())==report
    else:
        path.write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    audit(Path(sys.argv[1]))
