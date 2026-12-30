"""Block-paired linear comparisons with simultaneous intervals."""
from check_r887 import check,records,rates
from r893 import Path,sys,json,np,arms,train,prior,panels
from r892 import design


def audit(root):
    rows = records(root,'runs')
    meta = json.loads((root/'meta.json').read_text())
    times,counts = [],[]
    flips = {a:[0,0] for a in arms[3:]}
    invalid = nonmonotone = 0
    for seed,info in zip(range(893001,893013),meta['training'],strict=True):
        p,cache,_ = prior(seed)
        (model,basis,table),_ = train(seed,'hot1024',cache)
        assert (seed,p)==(info['seed'],info['p'])
        for rate,i,q,jobs in panels(seed):
            r = next(rows)
            assert (r['seed'],r['rate'],r['i'])==(seed,rate,i)
            trials = r['trials']
            assert len(trials)==5 and all(set(t)==set(arms) and min(t.values())>0 for t in trials)
            times.append(np.median([[t[a] for a in arms] for t in trials],axis=0))
            vals = r['outputs']
            assert set(vals)==set(arms) and all(len(v)==16 for v in vals.values())
            scores = model.predict(design([z for (_,z),_ in jobs],table[0],basis)).reshape(16,12,5)
            for j,job in enumerate(jobs):
                row = {a:v[j] for a,v in vals.items()}
                errors = check(job,q,row,p,('direct',),arms[3:])
                counts.append(errors)
                for k,(z,y,v) in enumerate(zip(job[0][1],row['direct'][0],scores[j],strict=True)):
                    assert y==(v>.5).astype(int).tolist()
                    opts = [n for n in range(1,7) if all(not b or (d>=n)==(b>0)
                            for d,b in enumerate(z,1))]
                    first = (y+[1]).index(1)+1
                    invalid += first not in opts
                    nonmonotone += y!=sorted(y)
                    assert row['first'][0][k]==first
                    assert row['clip'][0][k]==min(opts,key=lambda n:abs(first-n))
                    def loss(n):
                        return sum((s-int(d>=n))**2 for d,s in enumerate(v,1))
                    assert row['nearest'][0][k]==min(opts,key=loss)
                for k,a in enumerate(arms[3:],4):
                    changed = (row[a][1]^row['direct'][1]).bit_count()
                    saved = (changed+errors[3]-errors[k])//2
                    flips[a][0] += saved
                    flips[a][1] += changed-saved
    assert next(rows,None) is None
    c = np.array(counts).reshape(12,5,128,7).sum(2)
    acc = 100*(1-c[:,:,1:]/c[:,:,:1])
    ns = np.array(times).reshape(12,40,6).mean(1)
    ids = np.random.default_rng(893).integers(12,size=(10000,12))
    b = ns[ids].mean(1)
    out = dict(flips=flips,invalid=invalid,nonmonotone=nonmonotone,arms=arms,rates=rates,counts=c.sum(0).tolist(),
               accuracy=acc.mean(0).tolist(),mean_ns=ns.mean(0).tolist(),
               range_ns=np.percentile(times,[0,50,100],axis=0).tolist())
    def verdict(val,draws,target):
        lo,hi = np.percentile(draws,[1.25,98.75])
        return [val,lo,hi,'PASS' if lo>=target else 'FAIL' if hi<target else 'UNCERTAIN']
    d = (acc[:,:,4]-acc[:,:,2]).mean(1)
    out['quality'] = verdict(d.mean(),d[ids].mean(1),-.05)
    out['saving'] = verdict(1-ns[:,4].mean()/ns[:,2].mean(),1-b[:,4]/b[:,2],.05)
    return out


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
