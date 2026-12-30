"""Independent graph semantics and blocked factorial contrasts."""
import gzip
import numpy as np
from itertools import combinations
from r866 import Path,sys,json,inputs,random


def reference(ks,x,q):
    g = [set() for _ in ks]
    for (u,v),b in zip(combinations(range(12),2),x,strict=True):
        if b:
            g[u].add(v)
            g[v].add(u)
    return sum(1<<j for j,t in enumerate(q) if any(
        (len(g[u])>=ks[u] if u==v else v in g[u]) for u,v in combinations(t,2)))


def audit(root):
    path = root/'runs.jsonl'
    rng = random.Random(866)
    data = []
    with (path.open() if path.exists() else gzip.open(root/'runs.jsonl.gz','rt')) as file:
        for s in range(866001,866065):
            for f in range(2):
                for i,(ks,z,x,q) in enumerate(inputs(s,f)):
                    r = json.loads(next(file))
                    assert (r['seed'],r['f'],r['i'])==(s,f,i)
                    ref = reference(ks,x,q)
                    order = list(map(str,rng.sample(range(4),4)))
                    assert len(r['trials'])==4
                    for j,trial in enumerate(r['trials']):
                        assert list(trial)==order[j:]+order[:j]
                        assert all(ns>0 and out==ref for ns,out in trial.values())
                    data.append([np.median([t[str(a)][0] for t in r['trials']]) for a in range(4)])
        assert not file.read()
    x = np.array(data)
    avg = x.mean(0)
    b = x.reshape(64,32,4).mean(1)[np.random.default_rng(866).integers(64,size=(10000,64))].mean(1)
    out = dict(mean_ns=avg.tolist(),ranges=np.percentile(x,[0,50,100],axis=0).tolist())
    for name,left,right in [('packed',[0,2],[1,3]),('lanes',[0,1],[2,3])]:
        lo,hi = np.percentile(1-b[:,right].sum(1)/b[:,left].sum(1),[1.25,98.75])
        out[name] = dict(savings=[1-avg[right].sum()/avg[left].sum(),lo,hi],
                         simple=(1-avg[right]/avg[left]).tolist(),
                         status='PASS' if lo>=.1 else 'FAIL' if hi<.1 else 'UNCERTAIN')
    contrast = np.array([1,-1,-1,1])
    out['interaction_ns'] = [avg@contrast,*np.percentile(b@contrast,[2.5,97.5])]
    return out


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
