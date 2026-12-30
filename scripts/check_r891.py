"""Block-paired width comparisons with simultaneous intervals."""
from check_r887 import check,records,rates
from r891 import Path,sys,json,np,arms,widths,prior,panels


def audit(root):
    rows = records(root,'runs')
    meta = json.loads((root/'meta.json').read_text())
    times,counts = [],[]
    for seed,info in zip(range(891001,891013),meta['training'],strict=True):
        p = prior(seed)[0]
        assert (seed,p)==(info['seed'],info['p'])
        for rate,i,q,jobs in panels(seed):
            r = next(rows)
            assert (r['seed'],r['rate'],r['i'])==(seed,rate,i)
            trials = r['trials']
            assert len(trials)==5 and all(set(t)==set(arms) and min(t.values())>0 for t in trials)
            times.append(np.median([[t[a] for a in arms] for t in trials],axis=0))
            vals = r['outputs']
            assert set(vals)==set(arms) and all(len(v)==16 for v in vals.values())
            for j,job in enumerate(jobs):
                counts.append(check(job,q,{a:v[j] for a,v in vals.items()},p,widths))
    assert next(rows,None) is None
    c = np.array(counts).reshape(12,5,128,6).sum(2)
    acc = 100*(1-c[:,:,1:]/c[:,:,:1])
    ns = np.array(times).reshape(12,40,5).mean(1)
    ids = np.random.default_rng(891).integers(12,size=(10000,12))
    b = ns[ids].mean(1)
    out = dict(arms=arms,rates=rates,counts=c.sum(0).tolist(),
               accuracy=acc.mean(0).tolist(),mean_ns=ns.mean(0).tolist(),
               range_ns=np.percentile(times,[0,50,100],axis=0).tolist())
    for i,a in enumerate(widths,2):
        d = (acc[:,:,i]-acc[:,:,1]).mean(1)
        lo,hi = np.percentile(d[ids].mean(1),[.625,99.375])
        low,high = np.percentile(1-b[:,i]/b[:,1],[.625,99.375])
        status = ('PASS' if lo>=-.25 and low>0 else
                  'FAIL' if hi<-.25 or high<=0 else 'UNCERTAIN')
        out[a] = dict(delta_pp=[d.mean(),lo,hi],
                      saving=[1-ns[:,i].mean()/ns[:,1].mean(),low,high],
                      status=status if a!='16' else 'descriptive')
    return out


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
