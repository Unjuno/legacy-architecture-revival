"""Independent likelihood and action replay. Cluster on calibration episode."""
import json
from pathlib import Path
import random
import sys
import numpy as np
from scipy.stats import binom
from r699 import tasks,fits,likelihood,noisy,save
from r694 import features
from r702 import RATES


def regions(n):
    raw = json.loads(Path(f'results/r702/{2*n}.json').read_text())
    tables = []
    x = np.arange(n+1)
    for i,row in enumerate(raw['runs']):
        reject = np.ones((n+1,n+1),bool)
        for w in fits(69901+i):
            a,b = [binom.logpmf(x,n,np.exp(w[k])) for k in (1,2)]
            maximum = binom.logpmf(x,n,x/n)
            divergence = (maximum-a)[:,None]+(maximum-b)[None,:]
            # Evaluate tied tails by summing all cells at least as extreme.
            prob = np.exp(a[:,None]+b[None,:])
            order = np.argsort(-divergence.ravel())
            tail = prob.ravel()[order].cumsum()
            cutoff = divergence.ravel()[order[np.searchsorted(tail,.025)]]
            reject &= divergence>cutoff+1e-10
        assert reject.tobytes().hex()==row['table']
        for k,(p,q) in RATES.items():
            expected = binom.pmf(x,n,p)@reject@binom.pmf(x,n,q)
            assert abs(expected-row['risks'][k])<1e-10
        tables.append(reject)
    return tables


def audit(root):
    regions(16)
    tables = regions(64)
    output = {k:[] for k in RATES}
    for i in range(5):
        seed = 70301+i
        data = json.loads((root/f'{seed}.json').read_text())
        w = fits(69901+i)
        for j in range(100):
            e = seed*100+j
            rng = random.Random(e)
            u = [rng.random() for _ in range(128)]
            batch = list(tasks(e+10000000))
            for k,p in RATES.items():
                a,b,idx,flag,ns,arms = data[k][j]
                assert [a,b]==[sum(v<p[h] for v in u[h::2]) for h in range(2)]
                assert idx==int(np.argmax(np.array(w)@[64-a,a,b,64-b]))
                assert flag==tables[i][a,b]
                weights = [w[idx],likelihood((a+1)/66,(b+1)/66),[1,0,0,1],likelihood(*p)]
                names = ['force','rebuild','match','oracle']
                cells = np.array([features(noisy(rows,p)) for t,rows,order in batch])
                scores = np.round(cells@np.array(weights).T,10)
                priority = np.array([o for t,rows,o in batch])
                ranked = np.take_along_axis(scores,priority[:,:,None],axis=1)
                order = np.argsort(-ranked,axis=1,kind='stable')
                ids = np.take_along_axis(priority[:,:,None],order,axis=1)
                gold = np.array([t for t,rows,o in batch])[:,None]
                picks = np.where(ids[:,0]==gold,gold,ids[:,1])
                for h,name in enumerate(names):
                    assert picks[:,h].tolist()==arms[name][0]
                hits = (picks==gold).sum(0).tolist()
                output[k].append([flag,*hits,hits[flag],*ns,arms[names[flag]][1]])
    report = {}
    for k,rows in output.items():
        arr = np.array(rows)
        stats = dict(counts=arr[:,:6].sum(0).tolist(),median_ns=np.median(arr[:,6:],axis=0).tolist())
        if k in ('miss','alarm','middle'):
            delta = (arr[:,5]-arr[:,1]).reshape(5,100)/20
            draws = np.random.default_rng(70399).integers(100,size=(10000,5,100))
            lo,hi = np.percentile(delta[np.arange(5)[:,None],draws].mean((1,2)),[2.5/3,100-2.5/3])
            threshold = .02 if k=='middle' else -.01
            stats.update(interval=[lo,hi],delta=delta.mean(),status='UNCERTAIN' if lo==hi else
                         'PASS' if lo>=threshold else 'FAIL' if hi<threshold else 'UNCERTAIN')
        report[k] = stats
        print(k,stats)
    return report


if __name__=='__main__':
    root = Path(sys.argv[1])
    save(root/'report.json',audit(root))
