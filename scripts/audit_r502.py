"""Independent bitwise winner and subset-count verification with cluster inference."""
from functools import lru_cache
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
tasks = [json.loads(s) for s in (root/'tasks.jsonl').read_text().splitlines()]
rows = [json.loads(s) for s in (root/'runs.jsonl').read_text().splitlines()]
assert len(tasks)==2944 and [r['idx'] for r in rows]==list(range(2560,2944))
families = {}
seen = set()
for t in tasks:
    o,d = t['order'],t['d']
    word = tuple(d[i] for i in o)
    assert families.setdefault(word,t['family'])==t['family']
    assert (word,tuple(o)) not in seen
    seen.add((word,tuple(o)))
    assert len(t['edges'])==14 and all(o.index(i)<o.index(j) for i,j in t['edges'])
assert len(families)==256
values = {}
counts = []
for r in rows:
    t = tasks[r['idx']]
    o,d = t['order'],t['d']
    edges = t['edges']
    pairs = [(i,j) for i in range(8) for j in range(i+1,8)
             if [i,j] not in edges and [j,i] not in edges]
    assert len(pairs)==14
    @lru_cache(None)
    def count(mask):
        if not mask:
            return 1
        return sum(count(mask^(1<<i)) for i in range(8) if mask>>i&1 and
                   not any(mask>>j&1 for k,j in edges if i==k))
    assert count(255)==r['extensions']
    counts.append(count(255))
    for name,a in r['arms'].items():
        blob = bytes.fromhex(a['payload'])
        p = [x//2 for x in blob]
        assert sorted(p)==list(range(8)) and all(d[x//2]==2*(x%2)-1 for x in blob)
        assert a['bits']==[p.index(i)<p.index(j) for i,j in pairs]
        valid = all(p.index(i)<p.index(j) for i,j in edges)
        assert a.get('valid',valid)==valid
        if name=='oracle':
            assert p==o
        for group,w in zip(t['groups'],a['winners'],strict=True):
            assert w in group
            for v in group:
                if v!=w:
                    i = next(i for i in p if (v^w)>>i&1)
                    assert ((w>>i)&1)==int(d[i]>0)
        ref = r['arms']['oracle']
        win = [v==w for v,w in zip(a['winners'],ref['winners'])]
        acc = sum(b==c for b,c in zip(a['bits'],ref['bits']))/14
        values.setdefault(name,[]).append([acc,valid,p==o,sum(win)/16,a.get('build_ns',0),a['service_ns'],*win])

arrays = {k:np.array(v) for k,v in values.items()}
for method in ('direct','assist'):
    arrays[method] = np.mean([v for k,v in arrays.items() if k.startswith(method)],axis=0)
test = {k:v[128:] for k,v in arrays.items()}
assert [tasks[r['idx']]['family'] for r in rows[128:]]==list(np.repeat(range(192,256),4))
def summary(v):
    return dict(means=v[:,:4].mean(axis=0).tolist(),times=np.median(v[:,4:6],axis=0).tolist())
index = np.random.default_rng(50204).integers(64,size=(10000,64))
def gate(x,threshold):
    sample = x.reshape(64,4).mean(axis=1)[index].mean(axis=1)
    l,h = np.percentile(sample,[1.25,98.75])
    return dict(mean=x.mean(),ci=[l,h],status='PASS' if l>=threshold else 'FAIL' if h<threshold else 'UNCERTAIN',
                degenerate=bool(l==h))
changes = {}
for k,v in test.items():
    if k in ('direct','assist'):
        v = np.vstack([x for name,x in test.items() if name.startswith(k) and name!=k])
    diff = v[:,6:]-np.tile(test['balance'][:,6:],(len(v)//256,1))
    changes[k] = [int((diff==s).sum()) for s in (1,-1,0)]
pool = np.array(counts[128:])
print(json.dumps(dict(test={k:summary(v) for k,v in test.items()},
                      dev={k:summary(v[:128]) for k,v in arrays.items()},
                      extensions=[int(pool.min()),float(np.median(pool)),int(pool.max())],
                      unique=int((pool==1).sum()),uniform_exact=float(np.mean(1/pool)),
                      transitions=changes,
                      primary=gate(test['direct'][:,0]-test['balance'][:,0],.02),
                      H08=gate(test['direct'][:,1],.95)),indent=2))
