"""Reweight common-lower histograms and cross-check all sizes."""
from math import comb
from pathlib import Path
import json
import sys
import numpy as np

root = Path(sys.argv[1])
root.mkdir()
sizes = [2,6,16,64]
weights = [[comb(i,k-1) for i in range(256)] for k in sizes]
den = [comb(256,k) for k in sizes]
bits = np.arange(256)[:,None] >> np.arange(8) & 1
samples = []
with (root/'counts.jsonl').open('x') as f:
    for line in Path('results/r507/runs.jsonl').read_text().splitlines():
        row = json.loads(line)
        t = row['task']
        perms = [t['order']]+[[v//2 for v in bytes.fromhex(h)] for h in row['payloads']]
        ranks = (bits==(np.array(t['d'])>0))[:,np.array(perms)] @ (128>>np.arange(8))
        z = ranks[ranks[:,0].argsort(),1:]
        common = np.tril(z.T[:,:,None]>z.T[:,None,:],-1).sum(axis=2)
        counts = [[sum(w[i] for i in r) for r in common] for w in weights]
        assert counts[1]==row['counts']
        print(json.dumps(counts),file=f)
        rates = np.array([[v/d for v in c] for c,d in zip(counts,den)])
        scores = {name:rates[:,j+1] for name,j in row['picks'].items()}
        for name in ('gain','split'):
            scores[name] = np.mean([v for k,v in scores.items() if k.startswith(name)],axis=0)
        scores.update(none=rates[:,0],oracle=rates[:,1:].max(axis=1))
        samples.append(scores)

assert len(samples)==512
data = {k:np.stack([s[k] for s in samples]) for k in samples[0]}
index = np.random.default_rng(50800).integers(512,size=(10000,512))
delta = (data['gain']-data['early'])[:,[0,2,3]]
ci = np.percentile(delta[index].mean(axis=1),[.83,99.17],axis=0)
status = 'PASS' if ci[0].min()>=-.01 else 'FAIL' if ci[1].min()<-.01 else 'UNCERTAIN'
report = dict(status=status,sizes=sizes,means={k:v.mean(axis=0).tolist() for k,v in data.items()},
              delta=delta.mean(axis=0).tolist(),ci=ci.tolist())
(root/'report.json').write_text(json.dumps(report,indent=2)+'\n')
print(status,report['delta'],report['ci'])
