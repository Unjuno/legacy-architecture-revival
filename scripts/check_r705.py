"""Recompute policy values and paired comparisons, preserving episode dependence."""
from pathlib import Path
import sys
import numpy as np
from r705 import RATES,EXTRA,read,save


def audit(root):
    runs = [read(root/f'{s}.json') for s in range(70501,70506)]
    names = ['policy','hard','drift','verify_fixed','force','verify_new','rebuild']
    records = []
    for run in runs:
        a,b = np.indices((65,65)).reshape(2,-1)
        ll = np.array([a*np.log(p)+(64-a)*np.log1p(-p)+b*np.log(q)+(64-b)*np.log1p(-q)
                       for p,q in RATES.values()]).T
        totals = np.array(run['train'])
        for key,values in [('lookup',np.exp(ll-ll.max(1,keepdims=True))@totals),
                           ('hard',totals[ll.argmax(1)])]:
            choice = np.frombuffer(bytes.fromhex(run[key]),dtype=np.uint8)
            assert np.allclose(values[np.arange(4225),choice],values.max(1),rtol=0,atol=1e-8)
        for episode in run['records']:
            row = []
            for regime in RATES|EXTRA:
                a,b,idx,opt,hard,drift,ns,seq = episode[regime]
                assert opt==bytes.fromhex(run['lookup'])[65*a+b]
                assert hard==bytes.fromhex(run['hard'])[65*a+b]
                assert all(len(v)==20 and set(v)<={0,1,2} for v in seq)
                counts = []
                for action in (opt,hard,drift,0,1,2,3):
                    v = seq[action//2]
                    counts.append([20-v.count(0),v.count(0),0] if action%2 else
                                  [v.count(2),0,20-v.count(2)])
                row.append(counts)
            records.append(row)
    x = np.array(records)
    assert x.shape==(500,9,7,3)
    result = {}
    for k,part in [('known',x[:,:5]),('off_grid',x[:,5:])]+[(k,x[:,i:i+1]) for i,k in enumerate(RATES|EXTRA)]:
        totals = part.sum((0,1))
        result[k] = {name:dict(counts=v.tolist(),coverage=1-v[2]/sum(v),
                     utility=[(v[0]-w*v[1])/sum(v) for w in (.25,1,2)])
                     for name,v in zip(names,totals)}
    u = (x[:,:5,:,0]-x[:,:5,:,1]).mean(1)/20
    samples = np.random.default_rng(70599).integers(100,size=(10000,5,100))
    for j in (2,5):
        d = (u[:,0]-u[:,j]).reshape(5,100)
        lo,hi = np.percentile(d[np.arange(5)[:,None],samples].mean((1,2)),[1.25,98.75])
        result['vs_'+names[j]] = dict(delta=d.mean(),interval=[lo,hi],
             status='UNCERTAIN' if lo==hi else 'PASS' if lo>=.02 else 'FAIL' if hi<.02 else 'UNCERTAIN')
    return result


if __name__=='__main__':
    root = Path(sys.argv[1])
    r = audit(root)
    save(root/'report.json',r)
    for k in ('known','off_grid'):
        print(k,[(name,v['counts'],round(v['utility'][1],4)) for name,v in r[k].items()])
    print(r['vs_drift'],r['vs_verify_new'])
