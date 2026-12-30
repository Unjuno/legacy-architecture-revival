"""Block-paired linear comparisons with simultaneous intervals."""
from check_r887 import check,records,rates
from r901 import Path,sys,json,np,arms,panels,prior
from check_r854 import median


def audit(root):
    study = 901
    rows = records(root,'runs')
    meta = json.loads((root/'meta.json').read_text())
    times,counts = [],[]
    diff = {a:[0,0] for a in arms[2:]}
    for seed,info in zip(range(study*1000+1,study*1000+25),meta['training'],strict=True):
        assert seed==info['seed']
        ps = [prior(seed,n)[0] for n in (128,1024)]
        assert ps==[info[a][-1] for a in arms[1:3]]
        assert [info[a][-1] for a in arms[3:]]==[.5,.8]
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
                row['fit'] = row['fit128']
                opts = [[k for k in range(1,7) if all(not b or (d>=k)==(b>0)
                         for d,b in enumerate(v,1))] for v in job[0][1]]
                for a,p in zip(arms[2:],(ps[1],.5,.8)):
                    assert row[a][0]==median(opts,p)
                    diff[a][0] += sum(u!=v for u,v in zip(row[a][0],row['fit'][0]))
                    diff[a][1] += (row[a][1]^row['fit'][1]).bit_count()
                counts.append(check(job,q,row,ps[0],(),arms[2:]))
    assert next(rows,None) is None
    c = np.array(counts).reshape(24,5,128,6).sum(2)
    acc = 100*(1-c[:,:,1:]/c[:,:,:1])
    ns = np.array(times).reshape(24,40,5).mean(1)
    ids = np.random.default_rng(study).integers(24,size=(10000,24))
    b = ns[ids].mean(1)
    out = dict(arms=arms,rates=rates,counts=c.sum(0).tolist(),
               accuracy=acc.mean(0).tolist(),mean_ns=ns.mean(0).tolist(),
               range_ns=np.percentile(times,[0,50,100],axis=0).tolist())
    def verdict(val,draws,target):
        lo,hi = np.percentile(draws,[1.25,98.75])
        return [val,lo,hi,'PASS' if lo>=target else 'FAIL' if hi<target else 'UNCERTAIN']
    j = 1
    d = (acc[:,:,3]-acc[:,:,j]).mean(1)
    out['gain_pp'] = verdict(d.mean(),d[ids].mean(1),-.10)
    out['saving'] = verdict(1-ns[:,3].mean()/ns[:,j].mean(),1-b[:,3]/b[:,j],-.05)
    out['diff_vs_fit128'] = diff
    return out


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
