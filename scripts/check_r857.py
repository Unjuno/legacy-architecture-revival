"""Replay collision masks and estimate panel-level uncertainty."""
from itertools import product
from r857 import Path,sys,json,training,inputs,arms
from check_r856 import components,posterior,gzip,np,combinations
from scipy.stats import binomtest


def verify(row,s,m):
    assert (row['seed'],row['m'])==(s,m)
    data = training(s,m)
    a,b,p,t = row['stats']
    assert a==sum(u==v for y in data for u,v in combinations(y,2))/(1024*21)
    assert b==sum(u==v==w for y in data for u,v,w in combinations(y,3))/(1024*35)
    def probabilities(n,x):
        return components(n,np.sqrt(np.clip((6*x-1)/(6/n-1),0,.999999)))
    options = {n:probabilities(n,a) for n in (1,2,3)}
    assert p==min(options,key=lambda n:max(a-1/n,1/6-a,0))
    assert t==min(options,key=lambda n:abs(sum(v**3 for v in options[n][0])-b))
    probs = dict(pair=options[p],triple=options[t],informed=probabilities(m,.28),
                 empirical=np.array([[y.count(k)+.5 for k in range(1,7)] for y in data])/10)
    totals = np.zeros(6,dtype=int)
    for r,(y,z,x,q) in zip(row['tasks'],inputs(s,m),strict=True):
        assert [r[k] for k in ('y','z','x','q')]==[y,z,x,list(map(list,q))]
        feasible = [[k for k in range(6) if all(not v or (d>=k)==(v==1)
                     for d,v in enumerate(zr))] for zr in z]
        edges = {e for e,v in zip(combinations(range(12),2),x) if v}
        deg = [sum(k in e for e in edges) for k in range(12)]
        terms = [(any(e in edges for e in combinations(tr,2)),tr[1] if len(set(tr))<3 else None)
                 for tr in q]
        def mask(ks):
            return sum(1<<j for j,(hit,k) in enumerate(terms)
                       if hit or (k is not None and deg[k]>=ks[k]))
        gold = mask(y)
        totals[0] += sum(k is not None for _,k in terms)
        for j,arm in enumerate(arms,1):
            ks,out,_,_ = r[arm]
            expected = ([1+o[(len(o)-1)//2] for o in feasible] if arm=='mid'
                        else posterior(feasible,probs[arm])[0])
            assert ks==expected and out==mask(ks)
            totals[j] += (gold^out).bit_count()
    return [p,t,*totals]


def verdict(lo,hi,gate):
    return 'PASS' if lo>=gate else 'FAIL' if hi<gate else 'UNCERTAIN'


def audit(root):
    groups = {i:[] for i in (1,2,3)}
    path = root/'runs.jsonl'
    with (path.open() if path.exists() else gzip.open(root/'runs.jsonl.gz','rt')) as f:
        for row,(s,m) in zip(map(json.loads,f),product(range(85701,85765),groups),strict=True):
            groups[m].append(verify(row,s,m))
    ids = np.random.default_rng(857).integers(64,size=(10000,64))
    out = {}
    for m,rows in groups.items():
        x = np.array(rows)
        correct = int(sum(x[:,1]==m))
        lo,hi = binomtest(correct,64).proportion_ci(method='wilson')
        rec = dict(selected=np.bincount(x[:,1],minlength=4)[1:].tolist(),
                   pair=np.bincount(x[:,0],minlength=4)[1:].tolist(),
                   recovery=[correct/64,lo,hi,verdict(lo,hi,.9)])
        sums = x.sum(0)
        rec['accuracy'] = dict(zip(arms,1-sums[3:]/sums[2]))
        boot = x[ids].sum(1)
        lo,hi = np.percentile((boot[:,7]-boot[:,5])/boot[:,2],[2.5,97.5])
        rec['delta'] = [(sums[7]-sums[5])/sums[2],lo,hi,verdict(lo,hi,-.0025)]
        out[m] = rec
    return out


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
