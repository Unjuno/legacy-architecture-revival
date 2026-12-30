"""Replay each answer by pair enumeration, bootstrap complete training blocks."""
from r887 import Path,sys,json,np,arms,rates,panels,prior,combinations
from check_r854 import median
from check_r877 import records


def check(job,q,outputs,p,heads=('sklearn',),cutoffs=(),controls=arms[:2]):
    (ks,z),x = job
    if controls:
        opts = [[k for k in range(1,7) if all(not b or (d>=k)==(b>0)
                 for d,b in enumerate(v,1))] for v in z]
        assert outputs['mid'][0]==[o[(len(o)-1)//2] for o in opts]
        assert outputs['fit'][0]==median(opts,p)
    for head in heads:
        raw = outputs[head][0]
        assert len(raw)==12 and all(len(v)==5 and set(v)<={0,1} for v in raw)
    edges = {e for e,b in zip(combinations(range(12),2),x,strict=True) if b}
    deg = [sum(u in e for e in edges) for u in range(12)]
    def mask(hits):
        return sum(1<<i for i,t in enumerate(q) if any(
            hits[u] if u==v else (u,v) in edges for u,v in combinations(t,2)))
    gold = mask([d>=k for d,k in zip(deg,ks)])
    repeated = sum(1<<i for i,t in enumerate(q) if len(set(t))<3)
    counts = [repeated.bit_count()]
    for a in (*controls,*heads,*cutoffs):
        rule,result = outputs[a]
        hits = [([0]+r+[1]*6)[d] if a in heads else d>=r for r,d in zip(rule,deg)]
        assert mask(hits)==result and not (result^gold)&~repeated
        counts.append((result^gold).bit_count())
    return counts


def audit(root,study=887,methods=arms):
    rows = records(root,'runs')
    meta = json.loads((root/'meta.json').read_text())
    times,counts = [],[]
    for seed,info in zip(range(study*1000+1,study*1000+13),meta['training'],strict=True):
        p = prior(seed)[0]
        assert info[:2]==[seed,p]
        for rate,i,q,jobs in panels(seed):
            r = next(rows)
            assert (r['seed'],r['rate'],r['i'])==(seed,rate,i)
            trials = r['trials']
            assert len(trials)==5 and all(set(t)==set(methods) for t in trials)
            if study in (888,889,890):
                assert all(ns>0 for t in trials for ns in t.values())
                trials = [{a:[ns] for a,ns in t.items()} for t in trials]
            else:
                assert all(0<u<v for t in trials for u,v in t.values())
            times.append(np.median([[t[a] for a in methods] for t in trials],axis=0))
            vals = r['outputs']
            if study in (888,889,890):
                vals['sklearn'] = vals.pop('dense' if study==888 else 'vector')
            assert all(len(vals[a])==16 for a in arms[:3])
            for j,job in enumerate(jobs):
                counts.append(check(job,q,{a:v[j] for a,v in vals.items()},p))
    assert next(rows,None) is None
    c = np.array(counts).reshape(12,5,128,4).sum(2)
    acc = 100*(1-c[:,:,1:]/c[:,:,:1])
    ns = np.array(times).reshape(12,40,5,-1).mean(1)
    ids = np.random.default_rng(study).integers(12,size=(10000,12))
    d = (acc[:,:,1]-acc[:,:,2]).mean(1)
    def saving(t):
        return 1-t[...,1,-1]/t[...,3:,-1].min(-1)
    out = dict(arms=methods,rates=rates,counts=c.sum(0).tolist(),
               accuracy=acc.mean(0).tolist(),mean_ns=ns.mean(0).tolist(),
               range_ns=np.percentile(times,[0,50,100],axis=0).tolist())
    for key,val,b,target in [('delta_pp',d.mean(),d[ids].mean(1),-.25),
                             ('saving',saving(ns.mean(0)),saving(ns[ids].mean(1)),.1)]:
        lo,hi = np.percentile(b,[1.25,98.75])
        out[key] = [val,lo,hi,'PASS' if lo>=target else 'FAIL' if hi<target else 'UNCERTAIN']
    return out


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
