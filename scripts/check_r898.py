"""Block-paired linear comparisons with simultaneous intervals."""
from check_r887 import check,records,rates
from r898 import Path,sys,json,np,arms,panels


def audit(root):
    study = 898
    rows = records(root,'runs')
    meta = json.loads((root/'meta.json').read_text())
    times,counts = [],[]
    stats = np.zeros((3,4),dtype=int)
    for seed,info in zip(range(study*1000+1,study*1000+25),meta['training'],strict=True):
        assert seed==info['seed']
        for rate,i,q,jobs in panels(seed):
            r = next(rows)
            assert (r['seed'],r['rate'],r['i'])==(seed,rate,i)
            trials = r['trials']
            assert len(trials)==5 and all(set(t)==set(arms) and min(t.values())>0 for t in trials)
            times.append(np.median([[t[a] for a in arms] for t in trials],axis=0))
            vals = r['outputs']
            assert set(vals)==set(arms) and all(len(v)==16 for v in vals.values())
            for j,job in enumerate(jobs):
                row = {a:v[j] for a,v in vals.items()}
                errors = check(job,q,row,None,arms,controls=())
                counts.append(errors)
                for n,(a,b) in enumerate(zip(arms[::2],arms[1::2])):
                    for z,raw,fixed in zip(job[0][1],row[a][0],row[b][0],strict=True):
                        lo = 1+max((i for i,v in enumerate(z,1) if v<0),default=0)
                        hi = min((i for i,v in enumerate(z,1) if v>0),default=6)
                        assert fixed==[0 if i<lo else 1 if i>=hi else v
                                       for i,v in enumerate(raw,1)]
                        stats[n,0] += raw!=sorted(raw)
                        stats[n,1] += raw!=fixed
                        stats[n,2] += fixed!=sorted(fixed)
                    changed = (row[a][1]^row[b][1]).bit_count()
                    assert changed==errors[1+2*n]-errors[2+2*n]
                    stats[n,3] += changed
    assert next(rows,None) is None
    c = np.array(counts).reshape(24,5,128,7).sum(2)
    acc = 100*(1-c[:,:,1:]/c[:,:,:1])
    ns = np.array(times).reshape(24,40,6).mean(1)
    ids = np.random.default_rng(study).integers(24,size=(10000,24))
    b = ns[ids].mean(1)
    out = dict(stats=stats.tolist(),arms=arms,rates=rates,counts=c.sum(0).tolist(),
               accuracy=acc.mean(0).tolist(),mean_ns=ns.mean(0).tolist(),
               range_ns=np.percentile(times,[0,50,100],axis=0).tolist())
    def verdict(val,draws,target):
        lo,hi = np.percentile(draws,[1.25,98.75])
        return [val,lo,hi,'PASS' if lo>=target else 'FAIL' if hi<target else 'UNCERTAIN']
    j = 4
    d = (acc[:,:,3]-acc[:,:,j]).mean(1)
    out['gain_pp'] = verdict(d.mean(),d[ids].mean(1),-.10)
    out['saving'] = verdict(1-ns[:,3].mean()/ns[:,j].mean(),1-b[:,3]/b[:,j],-.05)
    return out


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
