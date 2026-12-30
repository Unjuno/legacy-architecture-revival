"""Enumerate latent values and score triples via pair disjunction."""
from math import prod
from r885 import Path,sys,json,np,arms,rates,inputs,combinations,fit
from check_r854 import median
from check_r877 import records


def replay(t,p,rate,ks,z,x,q,arms):
    opts = [[k for k in range(1,7) if all(not v or (d>=k)==(v==1)
             for d,v in enumerate(row,1))] for row in z]
    mid = [o[(len(o)-1)//2] for o in opts]
    fitted = median(opts,p)
    likelihood = sum(prod(sum(1-p+6*p*(k==l) for k in o) for o in opts)
                     for l in range(1,7))
    choices = dict(likelihood=likelihood>6*prod(map(len,opts)),
                   votes=any(mid.count(k)>=6 for k in range(1,7)))
    if 'original' in arms:
        choices = dict(likelihood=choices['likelihood'],original=choices['likelihood'])
    rules = dict(mid=mid,fit=fitted,known=median(opts,rate),gold=ks)
    for a,b in choices.items():
        rules[a] = fitted if b else mid
    edges = {uv for uv,v in zip(combinations(range(12),2),x,strict=True) if v}
    deg = [sum(u in uv for uv in edges) for u in range(12)]
    repeated = sum(1<<j for j,y in enumerate(q) if len(set(y))<3)
    errors = []
    for a in arms:
        assert t[a][2]==rules[a] and t[a][4] is choices.get(a)
        mask = sum(1<<j for j,y in enumerate(q) if any(
            deg[u]>=rules[a][u] if u==v else (u,v) in edges for u,v in combinations(y,2)))
        assert mask==t[a][3]
        diff = mask^t['gold'][3]
        assert not diff&~repeated
        errors.append(diff.bit_count())
    return [repeated.bit_count(),*choices.values(),*errors]


def audit(root,arms=arms,study=885):
    meta = json.loads((root/'meta.json').read_text())
    rows = records(root,'runs')
    counts,times = [],[]
    for seed,info in zip(range(study*1000+1,study*1000+33),meta['training'],strict=True):
        assert info[:2]==fit(seed)[:2]
        for rate,i,ks,z,x,q in inputs(seed):
            r = next(rows)
            assert (r['seed'],r['rate'],r['i'])==(seed,rate,i)
            trials = r['trials']
            assert len(trials)==3
            for t in trials:
                assert set(t)==set(arms)
                assert all(0<t[a][0]<t[a][1] and t[a][2:]==trials[0][a][2:] for a in arms)
            counts.append(replay(trials[0],info[1],rate,ks,z,x,q,arms))
            times.append(np.median([[t[a][:2] for a in arms] for t in trials],axis=0))
    assert next(rows,None) is None
    c = np.array(counts).reshape(32,5,32,-1).sum(2)
    acc = 100*(1-c[:,:,3:]/c[:,:,:1])
    ns = np.array(times).reshape(32,5,32,len(arms),2).mean(2)
    out = dict(arms=arms,rates=rates,counts=c.sum(0).tolist(),
               accuracy=acc.mean(0).tolist(),ns=ns.mean(0).tolist(),
               range_ns=np.percentile(times,[0,50,100],axis=0).tolist())
    ids = np.random.default_rng(study).integers(32,size=(10000,32))
    d = (acc[:,:,2]-acc[:,:,4]).mean(1)
    cost = ns[:,:,:,1].mean(1)
    b = cost[ids].mean(1)
    for key,val,draws,target in [
        ('accuracy_pp',d.mean(),d[ids].mean(1),-.25),
        ('saving',1-cost[:,2].mean()/cost[:,1].mean(),1-b[:,2]/b[:,1],.1)]:
        lo,hi = np.percentile(draws,[1.25,98.75])
        out[key] = [val,lo,hi,'PASS' if lo>=target else 'FAIL' if hi<target else 'UNCERTAIN']
    return out


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
