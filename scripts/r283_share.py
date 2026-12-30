"""Post hoc common-kernel sensitivity, conditional on teacher measurements."""
import json
from pathlib import Path
import sys
import numpy as np


def report(root):
    def read(name):
        with (root/name).open() as f:
            return list(map(json.loads,f))
    inputs = read('inputs.jsonl')
    width = len(inputs)//3
    samples = []
    for run in (0,1):
        times = []
        for r,x in zip(inputs,read(f'run{run}.jsonl'),strict=True):
            assert r['key']==x['key']
            times.append([sum(t for a,t in x['samples'] if a==k) for k in 'gjc'])
        samples.append(times)
    raw = np.mean(samples,axis=0).reshape(3,width,3)
    shared = np.array([len(r['model']['j'])==26 for r in inputs]).reshape(3,width)
    assert all(r['model']['j'][4:]==r['model']['c'] for r in inputs if len(r['model']['j'])==26)
    data = np.concatenate([raw,raw[:,:,:2]*shared[:,:,None]],axis=2)

    def ratios(x):
        fast = x[:,:,:2].argmin(2)
        def selected(offset):
            return np.take_along_axis(x,(fast+offset)[:,:,None],2).sum((1,2))
        return selected(0)/x[:,:,2].sum(1),selected(0)/selected(3)

    actual,bound = ratios(data.sum(1)[None])
    summary = json.loads((root/'summary.json').read_text())
    assert abs(actual[0]-summary['narrow']['speed'])<1e-10
    rng = np.random.default_rng(283)
    draws = []
    for _ in range(100):
        ix = rng.integers(width,size=(100,3,width))
        draws.extend(ratios(data[np.arange(3)[None,:,None],ix].sum(2))[1])
    return dict(tasks=len(inputs),shared=int(shared.sum()),actual=actual[0],
                matched_ceiling=bound[0],ci95=np.quantile(draws,[.025,.975]).tolist())


paths = [Path('results/r264'),Path('results/r268/after'),Path(sys.argv[1])]
print(json.dumps({key:report(p) for key,p in zip(('r264','r268_after','r283'),paths)},indent=2))
