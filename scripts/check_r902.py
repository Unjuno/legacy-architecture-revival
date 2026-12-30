"""Recompute each marginal from leave-one-out likelihoods and replay triples."""
from check_r887 import check,records
from r902 import Path,sys,json,np,arms,families,panels,fit,base,weights,centers


def audit(root,study=902,arms=arms):
    rows = records(root,'runs')
    meta = json.loads((root/'meta.json').read_text())
    counts = np.zeros((24,4,6),int)
    times = np.zeros((24,4,8,5))
    # Integer conditional masses on denominator 30.
    emission = np.array([[1+24*(k in c)//len(c) for k in range(1,7)] for c in centers])
    seen = set()
    for seed,family,t,saved in meta['training']:
        s,h = seed-study*1000-1,families.index(family)
        assert 0<=s<24 and (s,h) not in seen
        seen.add((s,h))
        learned,_ = fit(seed,family)
        np.testing.assert_allclose(learned,saved,rtol=1e-12)
        priors = np.array([base,learned,weights(family if study==902 else 'single')])
        np.testing.assert_allclose(priors.sum(1),1)
        for i,q,jobs in panels(seed,family):
            r = next(rows)
            assert (seed,family,i)==(r['seed'],r['family'],r['i'])
            trials = r['trials']
            assert len(trials)==5 and all(set(t)==set(arms) and min(t.values())>0 for t in trials)
            times[s,h,i] = np.median([[t[a] for a in arms] for t in trials],axis=0)
            vals = r['outputs']
            assert set(vals)==set(arms) and all(len(v)==16 for v in vals.values())
            for j,job in enumerate(jobs):
                row = {a:v[j] for a,v in vals.items()}
                row['fit'] = row['half']
                counts[s,h] += check(job,q,row,.5,(),arms[2:])
                z = job[0][1]
                valid = np.array([[all(not b or (d>=k)==(b>0) for d,b in enumerate(v,1))
                                   for k in range(1,7)] for v in z])
                likelihood = (valid@emission.T)/30.
                rest = likelihood.prod(0)/likelihood
                scores = ((rest*priors[:,None,:])@emission)*valid
                cuts = 1+(scores.cumsum(2)<scores.sum(2,keepdims=True)*(.5-5e-13)).sum(2)
                assert cuts.tolist()==[row[a][0] for a in arms[2:]]
    assert len(seen)==96 and next(rows,None) is None
    acc = 100*(1-counts[:,:,1:]/counts[:,:,:1])
    ids = np.random.default_rng(study).integers(24,size=(10000,24))
    out = dict(arms=arms,families=families,accuracy=acc.mean(0).tolist(),
               counts=counts.sum(0).tolist(),mean_ns=times.mean((0,2)).tolist(),
               range_ns=np.percentile(times,[0,50,100],axis=(0,2)).tolist())
    if study==903:
        i = families.index('pair')
        for j,name,target in [(4,'coverage',.10),(3,'vs_em',-.10)]:
            d = acc[:,i,2]-acc[:,i,j]
            lo,hi = np.percentile(d[ids].mean(1),[1.25,98.75])
            out[name] = [d.mean(),lo,hi,'PASS' if lo>=target else 'FAIL' if hi<target else 'UNCERTAIN']
        return out
    for i,name in enumerate(families):
        d = acc[:,i,1]-acc[:,i,3]
        lo,hi = np.percentile(d[ids].mean(1),[.625,99.375])
        out[name] = [d.mean(),lo,hi,'PASS' if lo>=-.1 else 'FAIL' if hi<-.1 else 'UNCERTAIN']
    return out


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
