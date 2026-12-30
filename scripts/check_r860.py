"""Independent decision and risk audit of paired R860–861 trials."""
from itertools import permutations
from r858 import weights,inputs,random,Path,sys,json
from check_r856 import posterior,combinations,np,gzip


def verify(r,t,priors,rng,study):
    ks,z,x,q = t
    assert [r[k] for k in ('ks','z','x','q')]==[ks,z,x,list(map(list,q))]
    opts = [[k for k in range(6) if all(not v or (d>=k)==(v==1)
             for d,v in enumerate(row))] for row in z]
    active = {e for e,b in zip(combinations(range(12),2),x) if b}
    deg = [sum(i in e for e in active) for i in range(12)]
    terms = [(any(pair in active for pair in combinations(t,2)),
              t[1] if len(set(t))<3 else None) for t in q]
    def hits(y):
        return sum(1<<i for i,(hit,u) in enumerate(terms)
                   if hit or (u is not None and deg[u]>=y[u]))
    pairs = [posterior(opts,p) for p in priors]
    ans = [hits(y) for y,_ in pairs]
    diff = ans[0]^ans[1]
    assert len(r['trials'])==(3 if study==861 else 1)
    for trial in r['trials']:
        assert trial['full'][1:]==[diff,ans] and trial['full'][0]>0
    if study==861:
        eligible = any(not hit and u is not None and min(opts[u])<deg[u]<=max(opts[u])
                       for hit,u in terms)
        for trial in r['trials']:
            assert trial['gate'][1:]==[diff,ans if eligible else None] and trial['gate'][0]>0
        return [not eligible,bool(diff),*[np.median([trial[a][0] for trial in r['trials']])
                                         for a in ('full','gate')]]
    pool = [i for i,(_,u) in enumerate(terms) if u is not None]
    control = sum(1<<i for i in rng.sample(pool,diff.bit_count()))
    assert control==r['control'] and diff==diff&sum(1<<i for i in pool)
    f = r['f']
    gold = hits(ks)
    good,bad = ans[f]^gold,ans[1-f]^gold
    result = [len(pool),int(bool(diff)),diff.bit_count()]
    for selected in (diff,control):
        regret = 0.
        for i in pool:
            if selected & diff & (1<<i):
                hit,u = terms[i]
                assert not hit
                p = pairs[f][1][u,:deg[u]].sum()
                loss = (2*p-1)*(1 if ans[f]>>i&1 else -1)
                assert loss>=-1e-10
                regret += loss
        result.extend([regret,(selected&bad&~good).bit_count(),(selected&good&~bad).bit_count()])
    return result


def audit(root,study):
    rng = random.Random(study)
    seeds = range(86001,86129) if study==860 else range(86151,86183)
    priors = [np.array(sorted(set(permutations(w))))/40 for w in weights]
    data = []
    path = root/f'r{study}.jsonl'
    with (path.open() if path.exists() else gzip.open(str(path)+'.gz','rt')) as file:
        for s in seeds:
            for f in range(2):
                for i,t in enumerate(inputs(s,f)):
                    r = json.loads(next(file))
                    assert (r['seed'],r['f'],r['i'])==(s,f,i)
                    data.append(verify(r,t,priors,rng,study))
        assert next(file,None) is None
    x = np.array(data)
    n = len(seeds)
    ids = np.random.default_rng(study).integers(n,size=(10000,n))
    blocks = x.reshape(n,32,-1).sum(1)
    totals = blocks.sum(0)
    draws = blocks[ids].sum(1)
    if study==860:
        assert np.all(draws[:,2]>0)
        def metric(v):
            return (v[...,3]-v[...,6])/v[...,2]
        target = .01
        result = dict(totals=totals.tolist(),per_family=x.reshape(n,2,16,-1).sum((0,2)).tolist(),
                      expected=[totals[3]/totals[2],totals[6]/totals[2],totals[3]/totals[0]],
                      ns=None)
    else:
        def metric(v):
            return 1-v[...,3]/v[...,2]
        target = .20
        result = dict(counts=totals[:2].tolist(),mean_ns=x[:,2:].mean(0).tolist(),
                      ns=np.percentile(x[:,2:],[0,50,100],axis=0).tolist())
    lo,hi = np.percentile(metric(draws),[2.5,97.5])
    result['contrast'] = [metric(totals),lo,hi,'PASS' if lo>=target else 'FAIL' if hi<target else 'UNCERTAIN']
    return result


if __name__=='__main__':
    root = Path(sys.argv[1])
    out = {i:audit(root,i) for i in (860,861)}
    with (root/'summary.json').open('x') as f:
        print(json.dumps(out,indent=2),file=f)
