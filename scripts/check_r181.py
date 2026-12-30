"""Replay the slot models without sklearn inference or the production validator."""
import json, sys, random
from pathlib import Path
from scipy.special import expit
import numpy as np
from dfa_five import m, catalogue, agreement

root = Path(sys.argv[1])
rows = list(map(json.loads,open('results/r180/tasks.jsonl')))
wide = list(map(json.loads,open('results/r180/scores.jsonl')))
t,valid = catalogue()
code = 5**np.arange(10)
index = np.full(5**10,-1,np.int32)
index[t@code] = np.arange(len(t))
valid = np.pad(valid,((0,0),(1,1)))
data = np.load(root/'train.npz')
x,y = data['x'],data['y']
assert x.shape==(16384,511) and y.shape==(16384,55)
assert (np.count_nonzero(x,axis=1)==40).all()
assert (y[:,:50].reshape(-1,10,5).sum(2)==1).all()
train = y[:,:50].reshape(-1,10,5).argmax(2)
ids = index[train@code]
assert len(set(ids))==16384 and min(ids)>=0
assert valid[ids,y[:,50:]@(1<<np.arange(5))].all()
assert set(ids).isdisjoint(index[np.array([r['gold'][0] for r in rows])@code])
panel = json.load(open('results/r152/panels.json'))['panel']
other = sorted(set(range(511))-set(panel))
rng = random.Random(18100)
for i in range(len(x)):
    qs = panel+rng.sample(other,16)
    mask = int(y[i,50:]@(1<<np.arange(5)))
    for q in qs:
        assert x[i,q]==2*(m.accepts(train[i],mask,m.WORDS[q])^int(rng.random()<.05))-1


def sample(p,key,direct):
    u = np.random.default_rng(key).random((4096,15)) if not direct else None
    size = 1 if direct else 4096
    body = np.zeros((size,11),np.int64)
    maximum = np.zeros(size,int)
    for j in range(10):
        probs = np.tile(p[j*5:j*5+5].clip(min=1e-7),(size,1))
        probs[np.arange(5)>maximum[:,None]+1] = 0
        if j%2:
            probs[(maximum<min(4,(j+1)//2))[:,None] & (np.arange(5)<=maximum[:,None])] = 0
        if direct:
            v = probs.argmax(1)
        else:
            cdf = probs.cumsum(1)
            v = (cdf>u[:,j,None]*cdf[:,4,None]).argmax(1)
        body[:,j] = v
        maximum = np.maximum(maximum,v)
    body[:,10] = ((p[50:]>=.5) if direct else (u[:,10:]<=p[50:]))@(1<<np.arange(5))
    ids = index[body[:,:10]@code]
    assert min(ids)>=0
    return body,valid[ids,body[:,10]]


def replay(p,arm,r,log):
    body,ok = sample(p,r['key'],arm=='D')
    if arm=='D':
        assert body[0].tolist()==log['model']
        return int(ok[0]),1
    keys = body[:,:10]@code*32+body[:,10]
    _,ix = np.unique(keys[ok],return_index=True)
    assert sum(ok)==log['valid'] and len(ix)==log['unique']
    assert len(ix)>=16 and not log.get('fallback')
    pool = body[ok][np.sort(ix)[:1024]]
    n = len(pool)
    assert n==log['pool_size'] and len(log['trace'])==16
    levels = [np.zeros((n,1),np.int16)]
    for _ in range(8):
        idx = levels[-1][:,:,None]*2+np.array([0,1])
        levels.append(pool[np.arange(n)[:,None,None],idx].reshape(n,-1))
    votes = (pool[:,10,None]>>np.hstack(levels))&1
    q,y = np.array(r['trace']).T
    loss = (votes[:,q]!=y).sum(1)
    order = np.lexsort((np.arange(n),loss))
    votes,loss = votes[order],loss[order]
    for j,(q,y) in enumerate(log['trace']):
        top = sorted(range(n),key=loss.__getitem__)[:16]
        v = votes[top]
        count = v.sum(0)
        assert q==np.argmax(np.where(v[0]!=v[1],count*(16-count),-1))
        assert y==m.accepts(*r['gold'],m.WORDS[q])^r['noise'][40+j]
        loss += votes[:,q]!=y
    assert log['selected']==loss.argmin()
    assert pool[order[loss.argmin()]].tolist()==log['model']
    target = r['gold'][0]+[r['gold'][1]]
    return 1,int((pool==target).all(1).any())


report = {}
bounds = []
with (root/'scores.jsonl').open('x') as fh:
    for block,seed in enumerate(range(18101,18104)):
        a,b,c,d = np.load(root/f'{seed}.npz').values()
        logs = list(map(json.loads,(root/f'{seed}.jsonl').open()))
        assert len(logs)==128
        recs = []
        for i,log in enumerate(logs):
            j = block*128+i
            r = rows[j]
            assert r['key']==log['key']==wide[j]['key']
            rec = dict(key=r['key'],W=wide[j]['W'][1])
            for arm in 'DGUP':
                z = np.zeros((1,511),np.float32)
                if arm in 'DG':
                    for q,y in r['trace']:
                        z[0,q] = 2*y-1
                p = np.full(55,.5) if arm=='U' else expit(np.maximum(z@a+c,0)@b+d)[0]
                minimal,inc = replay(p,arm,r,log[arm])
                model = log[arm]['model']
                winner = model[:10],model[10]
                exact = m.equivalent(winner,r['gold'])
                assert exact==(winner==tuple(r['gold']))
                rec[arm] = int(exact)
                rec[arm+'_metrics'] = [minimal,int(exact) if arm=='D' else inc,agreement(winner,r['gold'])]
            recs.append(rec)
            print(json.dumps(rec),file=fh)
        stats = report[seed] = {}
        for arm in 'DGUPW':
            stats[arm] = sum(r[arm] for r in recs)
        for arm in 'UPW':
            delta = np.array([r['G']-r[arm] for r in recs])
            ci = np.quantile(np.random.default_rng(seed).choice(delta,(10000,128)).mean(1),[.025,.975])
            stats['G-'+arm] = [delta.mean(),*ci,int(sum(delta>0)),int(sum(delta<0))]
        bounds.append(stats['G-U'])
report['decision'] = ('PASS' if all(v[1]>=.05 for v in bounds) else
                      'FAIL' if all(v[2]<.05 for v in bounds) else 'UNCERTAIN')
report['replacement_quality'] = all(report[s]['G-W'][1]>=-.01 for s in range(18101,18104))
print(json.dumps(report,indent=2))
