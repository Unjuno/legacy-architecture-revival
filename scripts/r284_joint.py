"""Joint teacher quality and vote-time share screen for nested budgets."""
import json
from pathlib import Path
import sys
import numpy as np


def read(path):
    with path.open() as src:
        return list(map(json.loads,src))


def metrics(totals):
    # Each block independently chooses its faster teacher, even in resamples.
    chosen = totals[:,:,:2].argmin(2)[:,:,None]
    total = np.take_along_axis(totals,chosen,2).sum((1,2))
    voting = np.take_along_axis(totals,chosen+2,2).sum((1,2))
    return np.column_stack((totals[:,:,4].sum(1)/(64*768),voting/total))


def evaluate(folder,common):
    inputs = read(folder/'inputs.jsonl')
    summary = json.loads((folder/'summary.json').read_text())
    values = []
    for i,(r,a,b) in enumerate(zip(inputs,read(folder/'run0.jsonl'),
                                  read(folder/'run1.jsonl'),strict=True)):
        assert r['key']==a['key']==b['key']==(38501+i//256)*1000+i%256
        assert r['key_source']==(28301+i//256)*10000+i%256
        assert common.setdefault(i,r['truth'])==r['truth']
        yes = len(bytes.fromhex(r['model']['j']))>13
        if not yes:
            assert r['model']['j'][4:]==r['model']['c']==r['model']['d']
            assert len(set(r['labels'].values()))==1
        elapsed = [sum(t for k,t in a['samples']+b['samples'] if k==arm) for arm in 'gj']
        hits = sum(x==y for x,y in zip(bytes.fromhex(r['truth']),bytes.fromhex(r['labels']['j']),strict=True))
        values.append(elapsed+[v*yes for v in elapsed]+[hits])
    x = np.array(values).reshape(3,256,5)
    quality,share = metrics(x.sum(1)[None])[0]
    assert quality==summary['accuracy']['j'] and 0<=share<=1
    rng = np.random.default_rng(284)
    draws = []
    for _ in range(100):
        ix = rng.integers(256,size=(100,3,256))
        draws.append(metrics(x[np.arange(3)[None,:,None],ix].sum(2)))
    alpha = .05/36
    lo,hi = np.quantile(np.vstack(draws),[alpha,1-alpha],axis=0)
    cut = np.array([.95,.5])
    status = 'PASS' if np.all(lo>=cut) else 'FAIL' if np.any(hi<cut) else 'UNCERTAIN'
    s = summary['narrow']
    return dict(quality=quality,share=share,quality_ci=[lo[0],hi[0]],share_ci=[lo[1],hi[1]],
                diagnostic=status,actual_speed=s['speed'],H2=s['H2'],voting=768-s['majority'],
                compiled=summary['accuracy']['c'],direct=summary['accuracy']['d'],
                cost_ms={k:np.mean([r[k+'_ns'] for r in inputs])/1e6
                         for k in ('prefix','pack','compile','build')})


if __name__=='__main__':
    common = {}
    report = {n:evaluate(Path(sys.argv[1])/str(n),common) for n in range(40,49)}
    statuses = {v['diagnostic'] for v in report.values()}
    decision = 'PASS' if 'PASS' in statuses else 'FAIL' if statuses=={'FAIL'} else 'UNCERTAIN'
    print(json.dumps(dict(decision=decision,budgets=report),indent=2))
