"""Cut vote aggregation or stop dominance filtering at the first conflict."""
from pathlib import Path
from itertools import permutations
import json,sys
import numpy as np
from scipy.stats import t
from r575 import datasets,signature,relabel,run,cached,tree_policy
from r573 import step,fields

arms = ['lazy','first','duel','cached']


def draw(number):
    previous = {}
    for _,_,data in datasets(575,(8,)):
        for g,_ in data:
            previous.setdefault(signature(g,8),set()).add(tuple(sorted(g)))
    for c,seed,data in datasets(number,(8,)):
        for g,_ in data:
            pool = previous.get(signature(g,c))
            assert not pool or not any(tuple(sorted(relabel(g,p))) in pool for p in permutations(range(c)))
        yield c,seed,data


def duel(live,pred):
    x = live[0]
    for k in range(1,len(live)):
        y = live[k]
        diff = x^y
        a = b = None
        for i in fields(diff):
            if not pred[i]&diff:
                if x>>i&1:
                    if a is None:
                        a = i
                elif b is None:
                    b = i
                if a is not None and b is not None:
                    return [x]+live[k:],(min(a,b),max(a,b))
        if a is None:
            x = y
    return [x],None


def first(live,pred):
    return step(live,pred,False)


def make(m,g,c):
    if m=='cached':
        return cached(g,c)
    return tree_policy(g,False,c,dict(lazy=step,first=first,duel=duel)[m])


def summarize(blocks,methods):
    assert len(blocks)==4
    stats,times,calls = {},{},{}
    for m in methods:
        times[m] = np.array([np.mean([j['ns'] for j in b[m]['jobs']]) for b in blocks])
        calls[m] = np.array([np.mean([len(log) for j in b[m]['jobs'] for _,log in j['answers']]) for b in blocks])
        jobs = [j for b in blocks for j in b[m]['jobs']]
        stats[m] = dict(mean_ns=times[m].mean(),calls=calls[m].mean(),
                        ns=np.quantile([j['ns'] for j in jobs],[0,.5,1]).tolist(),
                        peak_KiB=[b[m]['peak'] for b in blocks])
        if m!='cached':
            stats[m]['nodes'] = np.mean([j['sizes'] for j in jobs],axis=0).tolist()
    def ci(d):
        rad = t.ppf(.9875,3)*d.std(ddof=1)/2
        return [d.mean()-rad,d.mean(),d.mean()+rad]
    a = ci(.8*times['lazy']-times['first'])
    b = ci(calls['first']-calls['lazy'])
    status = 'FAIL' if a[2]<0 or b[0]>1 else 'PASS' if a[0]>=0 and b[2]<=1 else 'UNCERTAIN'
    return dict(stats=stats,margin_ns=a,extra_calls=b,status=status)


if __name__=='__main__':
    if sys.argv[2:]==['check']:
        from check_r575 import audit
        audit(Path(sys.argv[1]),576,arms,make,draw,summarize)
    else:
        run(Path(sys.argv[1]),576,arms,make,draw,summarize)
