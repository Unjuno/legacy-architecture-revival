"""Exact per-task product counts and paired intervals relative to compilation."""
from pathlib import Path
import sys
import json
import numpy as np
from r251_exact import count


def evaluate(r):
    e = r['evidence']
    target = bytes([*r['gold'][0],r['gold'][1]])
    pool = bytes.fromhex(e['final'])
    tables = [pool[i+1:i+12] for i in range(0,192,12)]
    hits = {t:count(t,target,70) for t in tables}
    arms = dict(r['arms'],compiled=dict(table=r['table'],ns=sum(r['ns'][2:])))
    out = {}
    for name,x in arms.items():
        t = bytes.fromhex(x['table'])
        if name!='generate':
            assert t in hits
        out[name] = dict(hits=hits[t] if t in hits else count(t,target,70),
                         exact=t==target,readout=x['ns'],outside=t not in tables,
                         nonminimum=t in tables and e['loss'][tables.index(t)]>min(e['loss']))
    out['oracle'] = dict(hits=max(hits.values()))
    return out


def summarize(seed0=27801,seed=278,registered=('raw','penalty')):
    root = Path(sys.argv[1])
    meta = json.loads((root/'meta.json').read_text())
    with (root/'runs.jsonl').open() as f:
        rows = list(map(json.loads,f))
    assert [r['key'] for r in rows]==[s*10000+i for s in range(seed0,seed0+3) for i in range(512)]
    data = [evaluate(r) for r in rows]
    shared = np.array([sum(r['ns'][:2]) for r in rows])+(meta['setup_ns']+meta['load_ns'])/len(rows)
    report = dict(fit_ms=meta['fit_ns']/1e6,shared_ms=shared.mean()/1e6)
    base = [r['compiled']['hits'] for r in data]
    for name in data[0]:
        items = [r[name] for r in data]
        delta = np.array([(x['hits']-b)*100/2**70 for x,b in zip(items,base)])
        result = report[name] = dict(accuracy=sum(x['hits'] for x in items)/len(rows)/2**70,
            delta_pp=delta.mean(),by_seed_pp=delta.reshape(3,512).mean(1).tolist(),
            better=int(sum(delta>0)),worse=int(sum(delta<0)))
        if name=='oracle':
            continue
        read = np.array([x['readout'] for x in items])
        total = (shared+read)/1e6
        result.update(readout_us=read.mean()/1000,mean_ms=total.mean(),
                      min_median_max_ms=np.quantile(total,[0,.5,1]).tolist(),
                      **{k:sum(x[k] for x in items) for k in ('exact','outside','nonminimum')})
        if name in registered:
            rng = np.random.default_rng(seed)
            draws = []
            for _ in range(20):
                ix = rng.integers(512,size=(1000,3,512))+512*np.arange(3)[None,:,None]
                draws.extend(delta[ix].mean((1,2)))
            lo,hi = np.quantile(draws,[.0125,.9875])
            result.update(ci=[lo,hi],H06='UNCERTAIN' if lo==hi else
                          'PASS' if lo>=.1 else 'FAIL' if hi<.1 else 'UNCERTAIN')
    return report,data


if __name__=='__main__':
    print(json.dumps(summarize()[0],indent=2))
