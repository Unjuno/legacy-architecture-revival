"""Audit all six R183 schedules, including independent exhaustive scoring."""
import json, sys, random
from pathlib import Path
import numpy as np
from scipy.special import expit
from prefix_replay import t,valid,end,replay,check_pool,m

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'tasks.jsonl').open()))
logs = list(map(json.loads,(root/'runs.jsonl').open()))
wide = json.load(open(root/'wide.json'))['logs']
assert len(rows)==len(logs)==len(wide)==384
assert len({tuple(r["gold"][0]) for r in rows})==384
seen = {tuple(r['gold'][0]) for p in Path('results/r176').glob('1760?.jsonl')
        for r in map(json.loads,p.open()) if r['target'] is None}
for cycle in range(178,181):
    seen.update(tuple(r['gold'][0]) for r in map(json.loads,open(f'results/r{cycle}/tasks.jsonl')))
with np.load('results/r181/train.npz') as train:
    seen.update(map(tuple,train['y'][:,:50].reshape(-1,10,5).argmax(2)))
panel = json.load(open('results/r152/panels.json'))['panel']
other = [q for q in range(511) if q not in panel]
widths = dict(B=(),S=(7,),E=(8,),J=(7,8),G=(7,))


def full(r,log):
    q,y = np.array(r['trace']).T
    states = end[q]
    # Increment the all-reject loss by the cost of accepting each state.
    scores = np.full((32,len(t)),sum(y),np.int16)
    for j in range(5):
        delta = (states[y==0]==j).sum(0,dtype=np.int16)-(states[y==1]==j).sum(0,dtype=np.int16)
        scores[2**j:2**(j+1)] = scores[:2**j]+delta
    loss = scores[1:31].T.copy()
    loss[~valid] = 41
    threshold = np.searchsorted(np.bincount(loss.ravel()).cumsum(),1024)
    ix = np.flatnonzero(loss.ravel()<=threshold)
    ix = ix[loss.ravel()[ix].argsort(kind='stable')[:1024]]
    a,b = np.unravel_index(ix,loss.shape)
    pool = np.column_stack((loss[a,b],t[a],b+1)).astype(np.uint8)
    return check_pool(r,log,pool,0)


def audit_block(block):
    seed = 18301+block
    a,b,c,d = np.load(f'results/r181/{seed-200}.npz').values()
    records = []
    for i in range(128):
        pos = 128*block+i
        r,log = rows[pos],logs[pos]
        key = seed*1000+i
        assert log['key']==r['key']==key and tuple(r['gold'][0]) not in seen
        seen.add(tuple(r['gold'][0]))
        rng = random.Random(key)
        assert r['noise']==[int(rng.random()<.05) for _ in range(56)]
        qs = panel+random.Random(key+1000000).sample(other,32)[:16]
        assert r['trace']==[[q,m.accepts(*r['gold'],m.WORDS[q])^z] for q,z in zip(qs,r['noise'])]
        x = np.zeros((1,511),np.float32)
        for q,y in r['trace']:
            x[0,q] = 2*y-1
        p = expit(np.maximum(x@a+c,0)@b+d)[0,:50].astype(float)
        cost = np.rint(-1000*np.log(p.clip(min=1e-7))).astype(int).reshape(10,5)
        rec = dict(key=key,W=full(r,wide[pos]))
        for arm,w in widths.items():
            assert log[arm]['counts'][-1]==1280
            rec[arm] = replay(r,log[arm],cost if arm=='G' else cost*0,w)
        records.append(rec)
    stats = {}
    for arm in 'BSEJGW':
        stats[arm] = dict(included=sum(r[arm]['included'] for r in records),
                          exact=sum(r[arm]['exact'] for r in records),
                          accuracy=np.mean([r[arm]['accuracy'] for r in records]))
    for u,v in ('SB','EB','JS','GS','JW'):
        delta = np.array([r[u]['exact']-r[v]['exact'] for r in records])
        ci = np.quantile(np.random.default_rng(seed).choice(delta,(10000,128)).mean(1),[.025,.975])
        stats[u+v] = dict(gain=delta.mean(),ci=ci.tolist(),wins=int(sum(delta>0)),losses=int(sum(delta<0)))
    return seed,stats,records


import multiprocessing as mp
report = {}
bounds = []
# Linux fork shares the immutable catalogue. Benchmark runs remain single threaded.
with mp.get_context('fork').Pool(3) as pool:
    blocks = pool.map(audit_block, range(3))
with (root/'scores.jsonl').open('x') as fh:
    for seed,stats,records in blocks:
        report[seed] = stats
        bounds.append(stats['SB']['ci'])
        for rec in records:
            print(json.dumps(rec),file=fh)
report['decision'] = ('PASS' if all(l>=.05 for l,h in bounds) else
                      'FAIL' if all(h<.05 for l,h in bounds) else 'UNCERTAIN')
print(json.dumps(report,indent=2))
