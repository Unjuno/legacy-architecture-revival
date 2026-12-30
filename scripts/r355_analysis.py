"""Calibration is the resampling unit. All costs in ns."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np
from test_r355 import errors, load


def stats(x):
    return dict(zip(('min','median','max'),np.percentile(x,[0,50,100]).tolist()))


def report(root):
    meta = json.loads((root/'meta.json').read_text())
    with gzip.open(root/'tasks.jsonl.gz','rt') as f:
        rows = list(map(json.loads,f))
    test = rows
    old = Path('results/r354')
    train = load(old)[:4096]
    gold = [bytes(t+[b]) for t,b in (r['gold'] for r in train)]
    out = dict(setup=meta['setup'],arms={},contrasts={})
    scores = {}
    for a in 'STB':
        p = [r['pred'][a] for r in test]
        x = np.array([z['correct'] for z in p])/128
        scores[a] = x.reshape(3,16,16).mean(2)
        cost = [r['common']+r['acq']+z['build']+z['execute'] for r,z in zip(test,p)]
        record = out['arms'][a] = dict(accuracy=x.mean(),by_seed=scores[a].mean(1).tolist(),
            edges=sum(z['edges'] for z in p),exact=sum(z['exact'] for z in p),
            constant_masks=sum(bytes.fromhex(z['model'])[10] in (0,31) for z in p),
            batch128=stats(cost),online_sum=sum(cost)+sum(r.get('cal',0) for r in test),
            build=stats([z['build'] for z in p]),execute=stats([z['execute'] for z in p]))
        record['observed_errors'] = np.mean([errors(bytes.fromhex(z['model']),r['C'])
                                              for z,r in zip(p,test)])
        if a!='B':
            data = json.loads((old/'summary.json').read_text())['arms']['C']['data']
            record['training'] = []
            for seed in range(35501,35504):
                raw = (root/f'{a}{seed}.bin').read_bytes()
                models = [raw[i:i+11] for i in range(0,len(raw),11)]
                record['training'].append(dict(
                    exact=sum(t==u for t,u in zip(models,gold)),
                    edges=sum(t[:10]==u[:10] for t,u in zip(models,gold)),
                    errors=np.mean([errors(t,r['C']) for t,r in zip(models,train)])))
            fits = [v['ns'] for k,v in meta['fits'].items() if k.startswith(a)]
            record.update(data=data,fit=fits,total=meta['setup']+data+sum(fits)+record['online_sum'])
        else:
            record['total'] = meta['setup']+record['online_sum']
    ix = np.random.default_rng(355).integers(16,size=(10000,3,16))
    for a in 'SB':
        delta = scores['T']-scores[a]
        values = delta[np.arange(3)[:,None],ix].mean((1,2))
        lo,hi = np.percentile(values,[.5,99.5])
        threshold = -.01 if a=='B' else .01
        decision = ('UNCERTAIN' if lo==hi else 'PASS' if lo>=threshold else
                    'FAIL' if hi<threshold else 'UNCERTAIN')
        out['contrasts']['T-'+a] = dict(mean=delta.mean(),lo=lo,hi=hi,decision=decision)
    return out


if __name__=='__main__':
    print(json.dumps(report(Path(sys.argv[1])),indent=2))
