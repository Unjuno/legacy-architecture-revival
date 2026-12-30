"""Paired descriptive changes on identical requests, by deployment route."""
import json
from pathlib import Path
import sys
import numpy as np
from r251_exact import count

root = Path(sys.argv[1])
before,after = [list(map(json.loads,open(root/name/'inputs.jsonl')))
                for name in ('before','after')]
assert len(before)==len(after)==384
assert all(a['key']==b['key'] and a['truth']==b['truth'] for a,b in zip(before,after))
idx = np.random.default_rng(268).integers(128,size=(10000,3,128))
idx = (idx+128*np.arange(3)[None,:,None]).reshape(10000,384)
report = {}
for arm in 'jdc':
    def correct(row):
        return sum(x==y for x,y in zip(bytes.fromhex(row['truth']),
                                     bytes.fromhex(row['labels'][arm]),strict=True))
    diff = np.array([correct(b)-correct(a) for a,b in zip(before,after)])
    report[arm] = dict(net_words=int(diff.sum()),pp=diff.mean()*100/64,
                       ci95=np.quantile(diff[idx].mean(1)*100/64,[.025,.975]).tolist(),
                       wins_ties_losses=[int(sum(np.sign(diff)==s)) for s in (1,0,-1)])
targets = list(map(json.loads,open('results/r267/selected.jsonl')))
for phase,rows in [('before',before),('after',after)]:
    delta = []
    for r,x in zip(rows,targets,strict=True):
        assert r['key']==x['key']
        target = bytes((*x['gold'][0],x['gold'][1]))
        c,d = [count(bytes.fromhex(r['model'][a]),target,70) for a in 'cd']
        delta.append(100*(c-d)/2**70)
    delta = np.array(delta)
    report[phase+'_compiled_minus_direct_uniform'] = dict(
        pp=delta.mean(),ci95=np.quantile(delta[idx].mean(1),[.025,.975]).tolist(),
        wins_ties_losses=[int(sum(np.sign(delta)==s)) for s in (1,0,-1)])
print(json.dumps(report,indent=2))
