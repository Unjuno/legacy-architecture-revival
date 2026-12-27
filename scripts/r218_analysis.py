"""Budget-matched paired replay with reallocation per bootstrap draw."""
from pathlib import Path
import json
import sys
import numpy as np

root = Path(sys.argv[1])
scores,runs = [list(map(json.loads,(root/(name+'.jsonl')).read_text().splitlines()))
               for name in ('scores','runs')]
assert len(scores)==len(runs)==768
assert [s['key'] for s in scores]==[r['key'] for r in runs]


def allocation(ties,ix):
    n = ties[ix]
    pair = n==2
    large = n>=3
    budget = 2*(np.minimum(pair.sum(1),large.sum(1))//2)
    def order(mask):
        rank = np.argsort(np.where(mask,n,1025),kind='stable',axis=1)
        return np.take_along_axis(ix,rank,axis=1)
    return budget,order(pair),order(large)


blocks = []
plans = []
arms = ('pairs','broad','fixed','adaptive')
for i in range(3):
    seed = 21801+i
    rows = scores[i*256:(i+1)*256]
    logs = runs[i*256:(i+1)*256]
    assert [s['key'] for s in rows]==list(range(seed*1000,seed*1000+256))
    ties = np.array([s['ties'] for s in rows])
    k,p,l = allocation(ties,np.arange(256)[None,:])
    calls = int(k[0])
    block = dict(seed=seed,calls=calls,base=sum(s['base'] for s in rows))
    for arm in arms:
        mode = arm if arm in ('fixed','adaptive') else 'target'
        ids = (p if arm=='pairs' else l)[0,:calls if mode=='target' else calls//2]
        chosen = [rows[j] for j in ids]
        assert all(s['ties']==2 if arm=='pairs' else s['ties']>=3 for s in chosen)
        plans.append(dict(seed=seed,arm=arm,keys=[s['key'] for s in chosen]))
        block[arm] = dict(eligible=sum(s['eligible'] for s in chosen),
            gains=sum(s[mode]>s['base'] for s in chosen),
            losses=sum(s[mode]<s['base'] for s in chosen),
            extra_ns=sum(logs[j]['target']['ns']+(0 if mode=='target' else
                logs[j]['prepare_ns']+logs[j][mode]['ns']) for j in ids))
    block['diagnostic'] = dict(triples=sum(s['ties']==3 for s in chosen),
        different_questions=sum(s['changed_query'] for s in chosen),
        different_outputs=sum(s['changed_output'] for s in chosen))
    ix = np.random.default_rng(seed).integers(256,size=(10000,256))
    k,p,l = allocation(ties,ix)
    def gain(mode,order,budget):
        delta = np.array([s.get(mode,s['base'])-s['base'] for s in rows])
        return (delta[order]*(np.arange(256)<budget[:,None])).mean(1)
    adaptive = gain('adaptive',l,k//2)
    block['ci'] = [np.quantile(adaptive-control,[.0125,.9875]).tolist()
                   for control in (gain('target',p,k),gain('fixed',l,k//2))]
    blocks.append(block)
lo,hi = np.array([b['ci'] for b in blocks]).transpose(2,0,1)
decision = ('PASS' if ((lo>=.01)&(hi>lo)).all() else
            'FAIL' if (hi<.01).all(axis=0).any() else 'UNCERTAIN')
ns = [r['scan_ns']+r['base_ns'] for r in runs]
result = dict(decision=decision,base=sum(b['base'] for b in blocks),
              calls=sum(b['calls'] for b in blocks),
              base_ns=dict(total=sum(ns),median=float(np.median(ns)),span=[min(ns),max(ns)]))
for name in (*arms,'diagnostic'):
    result[name] = {k:sum(b[name][k] for b in blocks) for k in blocks[0][name]}
print(result)
for b in blocks:
    print(b['seed'],b['calls'],b['ci'])
with (root/'summary.json').open('x') as out:
    json.dump(dict(result,blocks=blocks),out,indent=2)
with (root/'plans.json').open('x') as out:
    json.dump(plans,out,indent=2)
