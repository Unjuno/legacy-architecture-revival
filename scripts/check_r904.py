"""Reconstruct likelihoods and posterior medians without compiled CDFs."""
from check_r887 import check,records
from r904 import Path,sys,json,np,random,centers,base,sample,grid


def compatible(z):
    v = np.asarray(z)
    hit = np.arange(1,6)[:,None]>=np.arange(1,7)
    return ((v[...,None]==0)|((v[...,None]>0)==hit)).all(-2)


def components(p):
    return np.array([np.bincount(c,minlength=7)[1:]*p/len(c)+(1-p)/6 for c in centers])


def audit(root,study=904):
    from r904 import rates,arms,panels
    if study==905:
        from r905 import rates,arms,panels
    rows = records(root,'runs')
    meta = json.loads((root/'meta.json').read_text())
    counts = np.zeros((24,4,5),int)
    times = np.zeros((24,4,8,4))
    estimates = np.zeros((24,4))
    nodes,w = np.polynomial.legendre.leggauss(9)
    uniform = np.vstack([components(.5+x*.5) for x in nodes]),np.kron(w*.5,base)
    seen = set()
    for seed,p,fitted,scores,t in meta['training']:
        s,h = seed-study*1000-1,rates.index(p)
        assert 0<=s<24 and (s,h) not in seen
        seen.add((s,h))
        rng = random.Random(f'train/{seed}/{p}')
        valid = compatible([sample(rng,p,7)[1] for _ in range(128)])
        likelihoods = [np.log((valid@components(x).T).prod(1)@base).sum() for x in grid]
        np.testing.assert_allclose(likelihoods,scores,rtol=1e-12)
        assert grid[np.argmax(likelihoods)]==fitted
        estimates[s,h] = fitted
        models = [(components(.5),base),(components(fitted),base),uniform,(components(p),base)]
        for i,q,jobs in panels(seed,p):
            r = next(rows)
            assert (seed,p,i)==(r['seed'],r['p'],r['i'])
            trials = r['trials']
            assert len(trials)==5 and all(set(t)==set(arms) and min(t.values())>0 for t in trials)
            times[s,h,i] = np.median([[t[a] for a in arms] for t in trials],axis=0)
            vals = r['outputs']
            assert set(vals)==set(arms) and all(len(v)==16 for v in vals.values())
            valid = compatible([z for (_,z),_ in jobs])
            if study==905:
                models[2] = components(0),base
            for a,(emission,prior) in zip(arms,models):
                likelihood = valid@emission.T
                rest = likelihood.prod(1,keepdims=True)/likelihood
                mass = ((rest*prior)@emission)*valid
                cuts = 1+(mass.cumsum(2)<mass.sum(2,keepdims=True)*(.5-5e-13)).sum(2)
                assert cuts.tolist()==[v[0] for v in vals[a]]
            for j,job in enumerate(jobs):
                counts[s,h] += check(job,q,{a:v[j] for a,v in vals.items()},None,(),arms,())
    assert len(seen)==96 and next(rows,None) is None
    acc = 100*(1-counts[:,:,1:]/counts[:,:,:1])
    ids = np.random.default_rng(study).integers(24,size=(10000,24))
    out = dict(arms=arms,rates=rates,accuracy=acc.mean(0).tolist(),
               counts=counts.sum(0).tolist(),mean_ns=times.mean((0,2)).tolist(),
               estimates=estimates.mean(0).tolist(),
               range_ns=np.percentile(times,[0,50,100],axis=(0,2)).tolist())
    for i,a in enumerate(arms[:3 if study==904 else 2]):
        d = (acc[:,:,i]-acc[:,:,3]).mean(1)
        tail = 100/120 if study==904 else 1.25
        lo,hi = np.percentile(d[ids].mean(1),[tail,100-tail])
        out[a] = [d.mean(),lo,hi,'PASS' if lo>=-.1 else 'FAIL' if hi<-.1 else 'UNCERTAIN']
    return out


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
