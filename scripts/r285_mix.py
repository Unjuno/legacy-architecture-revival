"""Post hoc mixture sensitivity for the grouped teacher and compiled model."""
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])


def read(name):
    with (root/name).open() as f:
        return list(map(json.loads,f))


data = []
for r,a,b in zip(read('inputs.jsonl'),read('run0.jsonl'),read('run1.jsonl'),strict=True):
    assert r['key']==a['key']==b['key']
    vote = int(len(bytes.fromhex(r['model']['j']))>13)
    accuracy = sum(x==y for x,y in zip(bytes.fromhex(r['labels']['j']),bytes.fromhex(r['truth']),strict=True))/64
    times = [sum(ns for arm,ns in a['samples']+b['samples'] if arm==k)/128000 for k in 'jc']
    data.append([vote,accuracy,*times])
data = np.array(data).reshape(3,768,4)


def stats(x):
    mask = x[:,:,:,0,None]
    def mean(w):
        return (w*x[:,:,:,1:]).sum((1,2))/w.sum((1,2))
    a,t,c = mean(1-mask).T
    b,u,d = mean(mask).T
    # For voting proportion p both constraints are linear in p.
    assert np.all(a>b) and np.all(u-2*d>t-2*c)
    maximum = (a-.95)/(a-b)
    minimum = (2*c-t)/(u-2*d-t+2*c)
    return np.column_stack((maximum,minimum,np.minimum(maximum,1)-np.maximum(minimum,0)))


rng = np.random.default_rng(285)
draws = []
for _ in range(100):
    ix = rng.integers(768,size=(100,3,768))
    draws.append(stats(data[np.arange(3)[None,:,None],ix]))
print(json.dumps(dict(fields=['quality_max','speed_min','overlap_margin'],
                      point=stats(data[None])[0].tolist(),
                      ci95=np.quantile(np.vstack(draws),[.025,.975],axis=0).tolist()),indent=2))
