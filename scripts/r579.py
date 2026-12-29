"""Pack pending closure and charge the second edge only on demand."""
import sys
from pathlib import Path
from struct import Struct
import numpy as np
from scipy.stats import t
from r573 import initial,insert
from r576 import duel
from r578 import run,draw,make,retained
from r575 import load,ask_one

arms = ['duel','packed','cached','scan']


def packed(g,c):
    codec = Struct(f'<{2*c}H')
    root = [None,None,(g,codec.pack(*initial(c)))]
    count = 0

    def decide(ask):
        nonlocal count
        parent,i = root,2
        while True:
            node = parent[i]
            if type(node) is int:
                return node
            if type(node) is tuple:
                break
            parent,i = node,2 if ask(node[0],node[1]) else 3
        live,raw = node
        pred = list(codec.unpack(raw))
        if parent is not root:
            a,b = parent[:2]
            if i==3:
                a,b = b,a
            insert(pred,a,b)
        while True:
            count += 1
            live,pair = duel(live,pred)
            if pair is None:
                parent[i] = live[0]
                return live[0]
            a,b = pair
            branch = [a,b,None,None]
            parent[i] = branch
            parent,i = branch,2 if ask(a,b) else 3
            parent[5-i] = (live,codec.pack(*pred))
            if i==3:
                a,b = b,a
            insert(pred,a,b)

    decide.root = root
    decide.size = lambda:count
    return decide


def builder(m,g,c):
    return packed(g,c) if m=='packed' else make(m,g,c)


def summary(blocks,methods):
    assert len(blocks)==16
    result,times,sizes = {},{},{}
    for b in blocks:
        for x,y in zip(b['packed']['jobs'],b['duel']['jobs'],strict=True):
            assert x['answers']==y['answers'] and x['sizes']==y['sizes']
    for m in methods:
        jobs = [j for b in blocks for j in b[m]['jobs']]
        times[m] = np.array([np.mean([np.median(j['samples']) for j in b[m]['jobs']]) for b in blocks])
        sizes[m] = np.array([np.mean([j['bytes'] for j in b[m]['jobs']]) for b in blocks])
        samples = [v for j in jobs for v in j['samples']]
        result[m] = dict(typical_ns=times[m].mean(),mean_ns=np.mean(samples),
                         ns=np.quantile(samples,[0,.5,1]).tolist(),cache_bytes=sizes[m].mean(),
                         calls=np.mean([len(log) for j in jobs for _,log in j['answers']]))
    def ci(d):
        rad = t.ppf(.9875,15)*d.std(ddof=1)/4
        return [d.mean()-rad,d.mean(),d.mean()+rad]
    a = ci(1.05*times['duel']-times['packed'])
    b = ci(.60*sizes['duel']-sizes['packed'])
    result.update(time_margin_ns=a,byte_margin=b,status='FAIL' if min(a[2],b[2])<0 else
                  'PASS' if min(a[0],b[0])>=0 else 'UNCERTAIN')
    return result


if __name__=='__main__':
    if sys.argv[2:]==['check']:
        from check_r575 import audit
        audit(Path(sys.argv[1]),579,arms,builder,draw,summary)
    else:
        run(Path(sys.argv[1]),579,arms,builder,summary)
