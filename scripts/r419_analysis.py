"""R419 paired bootstrap conditional on fixed fits and measured costs."""
import json
from pathlib import Path
import sys
import numpy as np


def report(root):
    with (root/'audit.jsonl').open() as src:
        data = list(map(json.loads,src))
    fits = json.loads((root/'meta.json').read_text())['fits']
    ix = np.random.default_rng(419).integers(128,size=(10000,3,128))+np.arange(3)[None,:,None]*128
    result = {}
    for n in (10,20,40,80):
        rows = [r for r in data if r['n']==n]
        assert len(rows)==384
        d,t = np.array([r['ns'] for r in rows]).transpose(2,0,1)
        loss = np.array([r['excess'][1:] for r in rows])
        training = np.array([f['teacher_ns']+f['fit_ns']+f['pack_ns'] for f in fits if f['n']==n])
        stats = dict(excess=loss.mean(0).tolist(),optimal=(loss==0).sum(0).tolist(),
                     D_ns=d.sum(0).tolist(),T_ns=t.sum(0).tolist(),ratio=d.sum()/t.sum(),
                     training_ns=training.tolist())
        if n==80:
            def sample(x):
                return x.mean(1)[ix].mean((1,2))
            lo,hi = np.quantile(sample(loss),[.0125,.9875])
            slow,fast = np.quantile(sample(d)/sample(t),[.0125,.9875])
            status = 'PASS' if hi<=.01 and slow>=2 else 'FAIL' if lo>.01 or fast<2 else 'UNCERTAIN'
            stats.update(loss_interval=[lo,hi],speed_interval=[slow,fast],status=status)
            if status=='PASS' and np.all((d-t).mean(0)>0):
                stats['payback'] = np.ceil(training/(d-t).mean(0)).astype(int).tolist()
        result[n] = stats
    return result


if __name__=='__main__':
    root = Path(sys.argv[1])
    with (root/'summary.json').open('x') as dst:
        print(json.dumps(report(root),indent=2),file=dst)
