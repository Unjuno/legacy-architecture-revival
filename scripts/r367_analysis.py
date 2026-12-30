"""Attribute losses to acquisition vs construction on the same targets."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np


def report(root):
    prior = Path('results/r365')
    setup = json.loads((prior/'meta.json').read_text())['setup']
    with gzip.open(prior/'tasks.jsonl.gz','rt') as f:
        old = list(map(json.loads,f))
    rows = list(map(json.loads,(root/'tasks.jsonl').read_text().splitlines()))
    assert len(rows)==len(old)==384
    out = dict(arms={},tests={},moves={})
    data = {}
    for a in ('AB','AS','PB','PS'):
        times = []
        for r,z in zip(old,rows):
            shared = r.get('cal',0)
            runs = [t for t in r['times'] if t['arm']=='P']
            if a!='PS':
                shared += setup/384+np.mean([t['retrieve'] for t in runs])
            if a[0]=='A':
                shared += np.mean([t['common']+t['acquire'] for t in runs])
            else:
                shared += z['passive']
            if a[1]=='S':
                shared += z[a[0]+'weight']
            times.append(shared+z[a]['build']+z[a]['execute'])
        exact = np.array([z[a]['exact'] for z in rows],int)
        accuracy = np.array([z[a]['correct']/128 for z in rows])
        data[a] = dict(time=np.array(times),exact=exact,accuracy=accuracy)
        rec = out['arms'][a] = dict(exact=int(sum(exact)),accuracy=accuracy.mean(),
            by_seed=accuracy.reshape(3,128).mean(1).tolist(),total_ns=sum(times),
            build_ns=sum(z[a]['build'] for z in rows),
            task_ns_min_median_max=np.percentile(times,[0,50,100]).tolist())
        if a[1]=='S':
            rec['mean_nodes'] = np.mean([z[a]['visited'] for z in rows])
            rec['mean_leaves'] = np.mean([z[a]['leaves'] for z in rows])
    ix = np.random.default_rng(367).integers(8,size=(10000,3,8))+np.arange(3)[None,:,None]*8
    for k,a,b,limit in [('time','AB','PS',2),('accuracy','PS','AB',-.01),('exact','AS','AB',.01)]:
        x,y = [data[m][k].reshape(24,16).mean(1) for m in (a,b)]
        def contrast(u,v):
            return u/v if k=='time' else u-v
        lo,hi = np.quantile(contrast(x[ix].mean((1,2)),y[ix].mean((1,2))),[.005,.995])
        decision = ('UNCERTAIN' if lo==hi else 'PASS' if lo>=limit else
                    'FAIL' if hi<limit else 'UNCERTAIN')
        out['tests'][k] = dict(estimate=contrast(x.mean(),y.mean()),lo=lo,hi=hi,decision=decision)
    for a,b in [('AS','AB'),('PS','PB'),('PS','AS'),('PB','AB')]:
        d = data[a]['exact']-data[b]['exact']
        out['moves'][a+'-'+b] = dict(gains=int(sum(d>0)),losses=int(sum(d<0)),unchanged=int(sum(d==0)))
    return out


if __name__=='__main__':
    print(json.dumps(report(Path(sys.argv[1])),indent=2))
