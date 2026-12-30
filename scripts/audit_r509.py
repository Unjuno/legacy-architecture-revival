"""Independent signed winner counting, held-out checks and paired inference."""
from math import comb, log2
from pathlib import Path
import json
import sys
import numpy as np

root = Path(sys.argv[1])
sizes = (2,6,16,64,4,12,32,128)
ways = [[comb(i,k-1) for i in range(256)] for k in sizes]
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


def verify(t,payloads,counts):
    d = t['d']
    def rank(p):
        return sum((bits[i]==(d[i]>0))<<(7-j) for j,i in enumerate(p))
    lower = [0]*256
    mask = 0
    for v in rank(t['order']).argsort().tolist():
        lower[v] = mask
        mask |= 1<<v
    for h,totals in zip(payloads,zip(*counts),strict=True):
        b = bytes.fromhex(h)
        p = [x//2 for x in b]
        assert sorted(p)==list(range(8)) and all(2*(x%2)-1==d[x//2] for x in b)
        n = []
        mask = 0
        for v in rank(p).argsort().tolist():
            n.append((mask&lower[v]).bit_count())
            mask |= 1<<v
        for total,w in zip(totals,ways):
            assert total==sum(w[i] for i in n)


def load(path):
    return [json.loads(s) for s in Path(path).read_text().splitlines()]


prior = load('results/r504/tasks.jsonl')
seen = {sig(t['edges']) for t in prior+load('results/r502/tasks.jsonl')}
seen.update(sig(r['task']['edges']) for r in load('results/r507/runs.jsonl'))
labels = json.loads(Path('results/r507/labels.json').read_text())
for t,r,c in zip(prior[:1024],labels,json.loads((root/'counts.json').read_text()),strict=True):
    assert len(c)==4 and c[1]==r['counts']
    verify(t,r['payloads'],c)
rows = load(root/'runs.jsonl')
assert len(rows)==512
nets = {}
for seed in range(50901,50904):
    with np.load(root/f'{seed}.npz') as w:
        nets[f'multi{seed}'] = [w[f'arr_{i}'] for i in range(4)]
table = np.load(root/'lookup.npz')
lookup = dict(zip(map(tuple,table['keys']),table['values']))
fallback = 0
scores = []
for r in rows:
    t = r['task']
    e = t['edges']
    assert sig(e) not in seen
    seen.add(sig(e))
    assert len(r['counts'])==8
    verify(t,r['payloads'],r['counts'])
    g = graph(e)
    s = g.sum(0)-g.sum(1)
    options = [(i,j) for i in range(8) for j in range(i+1,8) if [i,j] not in e and [j,i] not in e]
    features,early = [],[]
    for k,(i,j) in enumerate(options):
        x = [abs(s[i]-s[j]),int(g[i,j] or g[j,i])]
        early.append((x[1],max(s[i],s[j]),x[0],k))
        for a in (g.T,g):
            x += [(a[i]|a[j]).sum(),(a[i]&a[j]).sum(),abs(a[i].sum()-a[j].sum())]
        features.append(tuple(x))
        if t['order'].index(i)>t['order'].index(j):
            i,j = j,i
        u = graph(e+[[i,j]])
        p = np.argsort(u.sum(0)-u.sum(1),kind='stable')
        assert p.tolist()==[b//2 for b in bytes.fromhex(r['payloads'][k+1])]
    miss = any(x not in lookup for x in features)
    fallback += miss
    for j,k in enumerate(sizes):
        switch = min(early)[-1] if k<=8 else int(np.argmin(np.array(features)[:,0]))
        assert switch==r['picks']['switch'][j]
        slot = min(range(4),key=lambda i:abs(log2(k/sizes[i])))
        predicted = switch if miss else int(np.argmax([round(lookup[x][slot]*1e10) for x in features]))
        assert predicted==r['picks']['lookup'][j]
        for a,(w,v,b,c) in nets.items():
            x = np.column_stack([features,np.full(14,log2(k))])
            y = np.maximum(0,x@w+b)@v+c
            assert int(np.floor(y*1e10+.5).argmax())==r['picks'][a][j]
    acc = np.array([[x/comb(256,k) for x in c] for k,c in zip(sizes,r['counts'])])
    scores.append(dict({a:acc[np.arange(8),np.array(p)+1] for a,p in r['picks'].items()},
                       none=acc[:,0],oracle=acc[:,1:].max(axis=1)))

data = {a:np.array([s[a] for s in scores]) for a in scores[0]}
for name in ('multi','gain'):
    data[name] = np.mean([v for a,v in data.items() if a.startswith(name)],axis=0)
idx = np.random.default_rng(50904).integers(512,size=(10000,512))
gates = {}
for name,start in [('seen',0),('unseen',4)]:
    delta = (data['multi']-data['switch'])[:,start:start+4].mean(axis=1)
    lo,hi = np.percentile(delta[idx].mean(axis=1),[1.25,98.75])
    gates[name] = [delta.mean(),lo,hi]
status = ('PASS' if min(v[1] for v in gates.values())>=.01 else
          'FAIL' if min(v[2] for v in gates.values())<.01 else 'UNCERTAIN')
print(json.dumps(dict(status=status,sizes=sizes,gates=gates,lookup_fallback_graphs=fallback,
                      means={a:v.mean(0).tolist() for a,v in data.items()},
                      median_ns={a:float(np.median([r['ns'][a] for r in rows])) for a in rows[0]['ns']}),indent=2))
