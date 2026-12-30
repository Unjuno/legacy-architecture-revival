"""Conditional decision risk on the R858 corpus."""
from r858 import weights,permutations,json,sys,Path,np
from check_r856 import gzip,posterior,combinations


def audit(root):
    priors = [np.array(sorted(set(permutations(w))))/40 for w in weights]
    stats = np.zeros((2,8))
    path = root/'runs.jsonl'
    with (path.open() if path.exists() else gzip.open(root/'runs.jsonl.gz','rt')) as file:
        for row in map(json.loads,file):
            f = row['f']
            for r in row['tasks']:
                opts = [[k for k in range(6) if all(not v or (d>=k)==(v==1)
                         for d,v in enumerate(obs))] for obs in r['z']]
                _,prob = posterior(opts,priors[f])
                edges = {e for e,b in zip(combinations(range(12),2),r['x']) if b}
                deg = [sum(i in e for e in edges) for i in range(12)]
                good,bad = r['AB'[f]],r['AB'[1-f]]
                stats[f,0] += sum(a!=b for a,b in zip(good[0],bad[0]))
                for j,t in enumerate(r['q']):
                    if len(set(t))==3:
                        continue
                    u = t[1]
                    cross = any(pair in edges for pair in combinations(t,2))
                    p = 1. if cross else prob[u,:deg[u]].sum()
                    y = cross or deg[u]>=r['ks'][u]
                    a,b = [(arm[1]>>j)&1 for arm in (good,bad)]
                    risks = [1-p if v else p for v in (a,b)]
                    assert risks[0]<=risks[1]+1e-10
                    stats[f,1:] += [1,a!=y and b==y,a==y and b!=y,a==b,
                                    *risks,int(a!=b and abs(p-.5)<1e-10)]
    out = {}
    for name,x in zip('AB',stats):
        assert x[1]==sum(x[2:5]) and x[1]>0
        delta = (x[6]-x[5])/x[1]
        out[name] = dict(counts=x.tolist(),excess=delta,
                         status='PASS' if 0<delta<=.0025 else 'FAIL')
    return out


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root)
    with (root/'risk.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
