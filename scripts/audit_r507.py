"""Reconstruct winner counts using bit sets and verify selector inputs."""
import json
from math import comb
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
den = comb(256,6)
ways = [comb(i,5) for i in range(256)]
bits = [(np.arange(256)>>i)&1 for i in range(8)]


def graph(e):
    a = np.zeros((8,8),bool)
    for i,j in e:
        a[i,j] = True
    for _ in range(3):
        a |= a@a
    return a


def sig(e):
    g = graph(e)
    return tuple(sorted(zip(g.sum(0),g.sum(1))))


def rank(o,d):
    return sum((bits[i]==(d[i]>0))<<(7-k) for k,i in enumerate(o))


def check(t,row):
    o,d = t['order'],t['d']
    gold = rank(o,d)
    lower = [0]*256
    mask = 0
    for v in gold.argsort().tolist():
        lower[v] = mask
        mask |= 1<<v
    if t['groups']:
        assert gold[t['groups']].argmax(axis=1).tolist()==row['winners'][0]
    for j,h in enumerate(row['payloads']):
        blob = bytes.fromhex(h)
        p = [x//2 for x in blob]
        assert sorted(p)==list(range(8)) and all(2*(x%2)-1==d[x//2] for x in blob)
        score = rank(p,d)
        mask = total = 0
        for v in score.argsort().tolist():
            total += ways[(mask&lower[v]).bit_count()]
            mask |= 1<<v
        assert total==row['counts'][j]
        if t['groups']:
            assert score[t['groups']].argmax(axis=1).tolist()==row['winners'][j+1]


def load(path):
    return [json.loads(s) for s in Path(path).read_text().splitlines()]


prior = load('results/r504/tasks.jsonl')
seen = {sig(t['edges']) for t in prior+load('results/r502/tasks.jsonl')}
for t,row in zip(prior[:1024],json.loads((root/'labels.json').read_text()),strict=True):
    check(t,row)
rows = load(root/'runs.jsonl')
assert len(rows)==512
nets = {}
for kind,folder in [('gain',root),('split',Path('results/r504'))]:
    for seed in range(50401,50404):
        with np.load(folder/f'{seed}.npz') as w:
            nets[kind+str(seed)] = [w[f'arr_{i}'] for i in range(4)]
scores,changes,times = {},{},{}
for row in rows:
    t = row['task']
    e = t['edges']
    assert sig(e) not in seen
    seen.add(sig(e))
    check(t,row)
    g = graph(e)
    gaps = g.sum(0)-g.sum(1)
    options = [(i,j) for i in range(8) for j in range(i+1,8) if [i,j] not in e and [j,i] not in e]
    assert len(options)==14
    features,early = [],[]
    for k,(i,j) in enumerate(options):
        x = [abs(gaps[i]-gaps[j]),int(g[i,j] or g[j,i])]
        early.append((x[1],max(gaps[i],gaps[j]),x[0],k))
        for a in (g.T,g):
            x += [(a[i]|a[j]).sum(),(a[i]&a[j]).sum(),abs(a[i].sum()-a[j].sum())]
        features.append(x)
        if t['order'].index(i)>t['order'].index(j):
            i,j = j,i
        u = graph(e+[[i,j]])
        p = np.argsort(u.sum(0)-u.sum(1),kind='stable')
        assert p.tolist()==[b//2 for b in bytes.fromhex(row['payloads'][k+1])]
    assert min(early)[-1]==row['picks']['early']
    assert np.argmin(np.array(features)[:,0])==row['picks']['cheap']
    for name,(a,b,c,d) in nets.items():
        z = np.floor((np.maximum(0,np.array(features)@a+c)@b+d)*1e10+.5)
        assert int(z.argmax() if name.startswith('gain') else z.argmin())==row['picks'][name]
    winners = np.array(row['winners'])
    correct = winners[1:]==winners[0]
    for name,k in dict(row['picks'],none=-1,oracle=int(np.argmax(row['counts'][1:]))).items():
        scores.setdefault(name,[]).append(row['counts'][k+1]/den)
        changes.setdefault(name,[]).append(correct[k+1].astype(int)-correct[0])
        if name in row['ns']:
            times.setdefault(name,[]).append(row['ns'][name])
x = {k:np.array(v) for k,v in scores.items()}
for kind in ('gain','split'):
    x[kind] = np.mean([x[k] for k in nets if k.startswith(kind)],axis=0)
idx = np.random.default_rng(50704).integers(512,size=(10000,512))
gates = {}
for name in ('split','early'):
    delta = x['gain']-x[name]
    lo,hi = np.percentile(delta[idx].mean(axis=1),[1.25,98.75])
    gates[name] = [delta.mean(),lo,hi]
status = ('PASS' if min(v[1] for v in gates.values())>=.01 else
          'FAIL' if min(v[2] for v in gates.values())<.01 else 'UNCERTAIN')
print(json.dumps(dict(status=status,gates=gates,means={k:v.mean() for k,v in x.items()},
                      median_ns={k:float(np.median(v)) for k,v in times.items()},
                      changes={k:[int((np.array(v)==s).sum()) for s in (1,-1,0)]
                               for k,v in changes.items()}),indent=2))
