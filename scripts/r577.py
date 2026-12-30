"""Fresh paired duel confirmation on sixteen streams."""
from pathlib import Path
import sys
from itertools import permutations
import numpy as np
from scipy.stats import t
from r576 import make,run,datasets,signature,relabel

arms = ['cached','duel','lazy']


def draw(number):
    previous = {}
    for n in [575,576]:
        for _,_,data in datasets(n,(8,)):
            for g,_ in data:
                previous.setdefault(signature(g,8),set()).add(tuple(sorted(g)))
    for c,seed,data in datasets(number,(8,),16):
        for g,_ in data:
            pool = previous.get(signature(g,c))
            assert not pool or not any(tuple(sorted(relabel(g,p))) in pool for p in permutations(range(c)))
        yield c,seed,data


def summarize(blocks,methods):
    assert len(blocks)==16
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
        rad = t.ppf(.9875,15)*d.std(ddof=1)/4
        return [d.mean()-rad,d.mean(),d.mean()+rad]
    a = ci(.95*times['cached']-times['duel'])
    b = ci(calls['cached']-calls['duel'])
    status = 'FAIL' if a[2]<0 or b[2]<2 else 'PASS' if a[0]>=0 and b[0]>=2 else 'UNCERTAIN'
    return dict(stats=stats,margin_ns=a,saved_calls=b,status=status)


if __name__=='__main__':
    if sys.argv[2:]==['check']:
        from check_r575 import audit
        audit(Path(sys.argv[1]),577,arms,make,draw,summarize)
    else:
        run(Path(sys.argv[1]),577,arms,make,draw,summarize)
