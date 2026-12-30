"""Conditional cohort bootstrap and per-process physical catalogue costs."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np


def report(root):
    meta = json.loads((root/'meta.json').read_text())
    with gzip.open(root/'tasks.jsonl.gz','rt') as src:
        rows = list(map(json.loads,src))
    assert len(rows)==384
    arms,data = {},{}
    for a,d in zip('FHQS',(1,2,4,16)):
        runs = [z for z in meta['runs'] if z['arm']==a]
        assert [z['seed'] for z in runs]==[38101,38102,38103]
        assert all(z['graphs']==160675//d for z in runs)
        assert len({z['catalogue_bytes'] for z in runs})==1
        group = [r[a] for r in rows]
        exact = np.array([int(z['exact']) for z in group])
        acc = np.array([z['correct'] for z in group])/128
        data[a] = dict(exact=exact,accuracy=acc)
        times = np.array([z['total'] for z in group])
        hits = 0
        for r in rows:
            t,b = r['gold']
            bank = np.frombuffer(bytes.fromhex(r[a]['pool']),np.uint8).reshape(1024,12)
            hits += int((bank[:,1:]==t+[b]).all(1).any())
        arms[a] = dict(graphs=runs[0]['graphs'],catalogue_bytes=runs[0]['catalogue_bytes'],
                       peak_kib=[v['peak_kib'] for v in runs],target_hits=hits,
                       exact=int(exact.sum()),by_seed=exact.reshape(3,128).sum(1).tolist(),
                       accuracy=acc.mean(),accuracy_by_seed=acc.reshape(3,128).mean(1).tolist(),
                       task_ns_min_median_max=np.percentile(times,[0,50,100]).tolist(),
                       setup_ns=sum(v['setup_ns'] for v in runs),
                       native_total_ns=int(times.sum())+sum(v['setup_ns'] for v in runs),
                       **{k+'_ns':sum(z[k] for z in group) for k in ('retrieval','selection','build','execute')})
    ix = np.random.default_rng(381).integers(8,size=(10000,3,8))
    ix += np.arange(3)[None,:,None]*8
    tests = {}
    for k,target in [('accuracy',-.01),('exact',-.05)]:
        diff = data['H'][k]-data['F'][k]
        samples = diff.reshape(24,16).mean(1)[ix].mean((1,2))
        lo,hi = np.quantile(samples,[.0125,.9875])
        status = ('UNCERTAIN' if lo==hi else 'PASS' if lo>=target else
                  'FAIL' if hi<target else 'UNCERTAIN')
        tests[k] = dict(delta=diff.mean(),lo=lo,hi=hi,status=status,
                        gains=int(sum(diff>0)),losses=int(sum(diff<0)),same=int(sum(diff==0)))
    savings = 1-np.array(arms['H']['peak_kib'])/np.array(arms['F']['peak_kib'])
    status = 'PASS' if min(savings)>=.3 else 'FAIL' if max(savings)<.3 else 'UNCERTAIN'
    tests['memory'] = dict(savings=savings.tolist(),status=status)
    return dict(arms=arms,tests=tests)


if __name__=='__main__':
    print(json.dumps(report(Path(sys.argv[1])),indent=2))
