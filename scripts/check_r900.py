"""Block-paired linear comparisons with simultaneous intervals."""
from check_r887 import check,records,rates
from r900 import Path,sys,json,np,arms,panels,prior,train,reference,compile_probes
from check_r899 import integrate
from check_r854 import median


def audit(root):
    study = 900
    rows = records(root,'runs')
    meta = json.loads((root/'meta.json').read_text())
    times,counts = [],[]
    grammar = compile_probes(0.)
    for seed,info in zip(range(study*1000+1,study*1000+25),meta['training'],strict=True):
        assert seed==info['seed']
        ps = [prior(seed,n)[0] for n in (128,1024)]
        assert ps==[info[a][-1] for a in arms[1:3]]
        models = {a:train(seed,a,grammar)[0] for a in arms[3:]}
        for rate,i,q,jobs in panels(seed):
            refs = {a:reference(jobs,*model) for a,model in models.items()}
            r = next(rows)
            assert (r['seed'],r['rate'],r['i'])==(seed,rate,i)
            trials = r['trials']
            assert len(trials)==5 and all(set(t)==set(arms) and min(t.values())>0 for t in trials)
            times.append(np.median([[t[a] for a in arms] for t in trials],axis=0))
            vals = r['outputs']
            assert set(vals)==set(arms) and all(len(v)==16 for v in vals.values())
            for j,job in enumerate(jobs):
                row = {a:v[j] for a,v in vals.items()}
                row['fit'] = row['fit128']
                opts = [[k for k in range(1,7) if all(not b or (d>=k)==(b>0)
                         for d,b in enumerate(v,1))] for v in job[0][1]]
                assert row['fit1024'][0]==median(opts,ps[1])
                for a in arms[3:]:
                    raw = refs[a][j]
                    if a.endswith('128'):
                        raw = [[0 if d<min(o) else 1 if d>=max(o) else v
                                for d,v in enumerate(y,1)] for o,y in zip(opts,raw)]
                    assert raw==row[a][0]
                e = check(job,q,row,ps[0],arms[3:],('fit1024',))
                counts.append(e[:3]+e[-1:]+e[3:-1])
    assert next(rows,None) is None
    c = np.array(counts).reshape(24,5,128,7).sum(2)
    acc = 100*(1-c[:,:,1:]/c[:,:,:1])
    ns = np.array(times).reshape(24,40,6).mean(1)
    ids = np.random.default_rng(study).integers(24,size=(10000,24))
    b = ns[ids].mean(1)
    out = dict(arms=arms,rates=rates,counts=c.sum(0).tolist(),
               accuracy=acc.mean(0).tolist(),mean_ns=ns.mean(0).tolist(),
               range_ns=np.percentile(times,[0,50,100],axis=0).tolist())
    def verdict(val,draws,target):
        lo,hi = np.percentile(draws,[1.25,98.75])
        return [val,lo,hi,'PASS' if lo>=target else 'FAIL' if hi<target else 'UNCERTAIN']
    j = 2
    d = (acc[:,:,1]-acc[:,:,j]).mean(1)
    out['gain_pp'] = verdict(d.mean(),d[ids].mean(1),-.10)
    out['saving'] = verdict(1-ns[:,1].mean()/ns[:,j].mean(),1-b[:,1]/b[:,j],-.05)
    total = integrate(root,arms,study,out['counts'])
    pooled = total.sum(0)
    assert pooled[6]>pooled[1]
    recovery = (pooled[6]-pooled[3])/(pooled[6]-pooled[1])
    out.update(expected=total.tolist(),risk_columns=['queries','bayes',*arms],
               recovery=[recovery,'PASS' if recovery>=.5 else 'FAIL'])
    return out


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
