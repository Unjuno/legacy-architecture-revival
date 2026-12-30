"""Reallocate the matched budget within every paired bootstrap sample."""
from pathlib import Path
import json
import sys
import numpy as np

root = Path(sys.argv[1])
scores,runs = [list(map(json.loads,(root/(name+'.jsonl')).read_text().splitlines()))
               for name in ('scores','runs')]
assert len(scores)==len(runs)==768
assert [s['key'] for s in scores]==[r['key'] for r in runs]


def allocate(ties,ix):
    n = ties[ix]
    k = np.minimum((n==2).sum(1),(n>=3).sum(1))
    out = []
    for valid in (n==2,n>=3):
        positions = np.argsort(np.where(valid,n,1025),axis=1,kind='stable')
        out.append(np.take_along_axis(ix,positions,axis=1))
    return k,out


def summarize(rows,logs,ids):
    chosen = [rows[i] for i in ids]
    out = {a:sum(r[a] for r in chosen) for a in ('base','target','random','expected','eligible','reachable')}
    for arm in ('target','random'):
        out[arm+'_ns'] = sum(logs[i][arm]['ns'] for i in ids)
        out[arm+'_gains'] = sum(s[arm]>s['base'] for s in chosen)
        out[arm+'_losses'] = sum(s[arm]<s['base'] for s in chosen)
    return out


blocks = []
plans = []
for i in range(3):
    seed = 21701+i
    rows = scores[i*256:(i+1)*256]
    logs = runs[i*256:(i+1)*256]
    assert [r['key'] for r in rows]==list(range(seed*1000,seed*1000+256))
    ties = np.array([r['ties'] for r in rows])
    k,ordered = allocate(ties,np.arange(256)[None,:])
    block = dict(seed=seed,calls=int(k[0]),base=sum(s['base'] for s in rows))
    for name,order in zip(('pairs','larger'),ordered):
        ids = order[0,:k[0]]
        assert ids.tolist()==sorted((j for j,n in enumerate(ties) if
            (n==2 if name=='pairs' else n>=3)),key=lambda j:ties[j])[:k[0]]
        block[name] = summarize(rows,logs,ids)
        plans.append(dict(seed=seed,arm=name,keys=[rows[j]['key'] for j in ids]))
    ix = np.random.default_rng(seed).integers(256,size=(10000,256))
    delta = np.array([r.get('target',0)-r.get('expected',0) for r in rows])
    gain = np.array([r.get('target',r['base'])-r['base'] for r in rows])
    budget,(pair,large) = allocate(ties,ix)
    mask = np.arange(256)<budget[:,None]
    for name,values in [('primary',delta[large]),('large_minus_pair',gain[large]-gain[pair])]:
        block[name] = np.quantile((values*mask).mean(1),[.025,.975]).tolist()
    blocks.append(block)

decision = ('PASS' if all(.01<=b['primary'][0]<b['primary'][1] for b in blocks) else
            'FAIL' if all(b['primary'][1]<.01 for b in blocks) else 'UNCERTAIN')
ns = [r['scan_ns']+r['base_ns'] for r in runs]
summary = dict(decision=decision,base=sum(b['base'] for b in blocks),
               calls=sum(b['calls'] for b in blocks),blocks=blocks,
               base_ns=dict(total=sum(ns),median=float(np.median(ns)),span=[min(ns),max(ns)]))
for arm in ('pairs','larger'):
    summary[arm] = {k:sum(b[arm][k] for b in blocks) for k in blocks[0][arm]}
with (root/'plans.json').open('x') as out:
    json.dump(plans,out,indent=2)
with (root/'summary.json').open('x') as out:
    json.dump(summary,out,indent=2)
print({k:v for k,v in summary.items() if k!='blocks'})
for b in blocks:
    print(b['seed'],b['calls'],b['primary'],b['large_minus_pair'])
