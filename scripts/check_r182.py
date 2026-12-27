"""Rebuild beams by filtering a complete canonical catalogue, audit exported models."""
import sys, json, hashlib
from pathlib import Path
import numpy as np
from scipy.special import expit
from dfa_five import catalogue, m, agreement

root = Path(sys.argv[1])
rows = list(map(json.loads,open('results/r180/tasks.jsonl')))
logs = list(map(json.loads,(root/'runs.jsonl').open()))
old = list(map(json.loads,open('results/r181/scores.jsonl')))
assert len(rows)==len(logs)==len(old)==384
t,valid = catalogue()
# For each BFS prefix, take the first completion. A path is determined
# iff the largest edge index encountered is smaller than the prefix length.
end = np.zeros((511,len(t)),np.uint8)
needed = np.zeros_like(end)
for q in range(1,511):
    parent = (q-1)//2
    edge = 2*end[parent]+(q-1)%2
    end[q] = t[np.arange(len(t)),edge]
    needed[q] = np.maximum(needed[parent],edge+1)
levels = []
for j in range(1,11):
    first = np.r_[0,np.flatnonzero(np.any(t[1:,:j]!=t[:-1,:j],axis=1))+1]
    if j>1:
        levels.append((first,np.searchsorted(prev,first,side='right')-1))
    prev = first
assert np.all(t[1:,0]>=t[:-1,0])
target_index = {tuple(u):i for i,u in enumerate(t)}
masks = np.arange(1,31)
bits = (masks>>np.arange(5)[:,None])&1


def replay(r,log,cost):
    q,y = np.array(r['trace']).T
    target,mask = r['gold']
    assert valid[target_index[tuple(target)],mask-1]
    keep = np.ones(2,bool)
    dropped = 0
    assert log['counts'][0]==2
    for j,(first,parent) in enumerate(levels,2):
        loc = np.flatnonzero(keep[parent])
        ids = first[loc]
        assert len(ids)==log['counts'][j-1]
        if j<=5:
            assert len(ids)<=256
            keep = np.ones(len(first),bool)
            continue
        ix = np.ix_(q,ids)
        state = end[ix]
        state[needed[ix]>j] = 5
        bins = np.bincount((state+6*y[:,None]+12*np.arange(len(ids))).ravel(),
                           minlength=12*len(ids)).reshape(-1,2,6)
        if j==10:
            break
        score = 4*np.min(bins[:,:,:5],1).sum(1)+bins[:,:,5].sum(1)
        prior = cost[np.arange(j),t[ids,:j]].sum(1)
        top = np.argsort(score*1000+prior,kind='stable')[:256]
        keep = np.zeros(len(first),bool)
        keep[loc[top]] = True
        if not dropped and not (t[ids[top],:j]==target[:j]).all(1).any():
            dropped = j
    assert not bins[:,:,5].any()
    loss = bins[:,0,:5]@bits+bins[:,1,:5]@(1-bits)
    loss[~valid[ids]] = 41
    a,b = np.unravel_index(loss.ravel().argsort(kind='stable')[:1024],loss.shape)
    idx = ids[a]
    err = loss[a,b]
    assert max(err)<=40
    pool = np.column_stack((err,t[idx],masks[b])).astype(np.uint8)
    assert hashlib.sha256(pool.tobytes()).hexdigest()==log['digest']
    votes = (masks[b,None]>>end[:,idx].T)&1
    assert len(log['trace'])==16
    for k,(word,y) in enumerate(log['trace']):
        top = sorted(range(len(pool)),key=err.__getitem__)[:16]
        v = votes[top]
        count = v.sum(0)
        assert word==np.argmax(np.where(v[0]!=v[1],count*(16-count),-1))
        assert y==m.accepts(target,mask,m.WORDS[word])^r['noise'][40+k]
        err += votes[:,word]!=y
    assert err.argmin()==log['selected']
    model = pool[err.argmin(),1:].tolist()
    assert model==log['model']
    winner = model[:10],model[10]
    exact = m.equivalent(winner,r['gold'])
    assert exact==(winner==tuple(r['gold']))
    inc = bool(((idx==target_index[tuple(target)])&(masks[b]==mask)).any())
    assert not inc or not dropped
    return dict(drop=dropped,included=inc,exact=int(exact),accuracy=agreement(winner,r['gold']))


report = {}
bounds = []
with (root/'scores.jsonl').open('x') as fh:
    for block,seed in enumerate(range(18201,18204)):
        a,b,c,d = np.load(f'results/r181/{seed-100}.npz').values()
        records = []
        for i in range(128):
            pos = 128*block+i
            r,log = rows[pos],logs[pos]
            assert log['key']==r['key']==old[pos]['key']
            x = np.zeros((1,511),np.float32)
            for q,y in r['trace']:
                x[0,q] = 2*y-1
            p = expit(np.maximum(x@a+c,0)@b+d)[0,:50].astype(float)
            cost = np.rint(-1000*np.log(p.clip(min=1e-7))).astype(int).reshape(10,5)
            rec = dict(key=r['key'],W=old[pos]['W'],previous=old[pos]['G'])
            for arm in 'CG':
                rec[arm] = replay(r,log[arm],cost if arm=='G' else cost*0)
            records.append(rec)
            print(json.dumps(rec),file=fh)
        stats = report[seed] = {}
        for arm in 'CG':
            stats[arm] = dict(included=sum(r[arm]['included'] for r in records),
                              exact=sum(r[arm]['exact'] for r in records),
                              accuracy=np.mean([r[arm]['accuracy'] for r in records]))
        delta = np.array([r['G']['exact']-r['C']['exact'] for r in records])
        ci = np.quantile(np.random.default_rng(seed).choice(delta,(10000,128)).mean(1),[.025,.975])
        stats.update(gain=delta.mean(),ci=ci.tolist(),wins=int(sum(delta>0)),losses=int(sum(delta<0)))
        bounds.append(ci)
report['decision'] = ('PASS' if all(l>=.03 for l,h in bounds) else
                      'FAIL' if all(h<.03 for l,h in bounds) else 'UNCERTAIN')
print(json.dumps(report,indent=2))
