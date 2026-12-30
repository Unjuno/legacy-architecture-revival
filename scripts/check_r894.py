"""Reconstruct the learned rows and replay cross and self pairs separately."""
from itertools import combinations
from r894 import Path,sys,json,np,prior,train,inputs,arms,prefix
from r892 import design
from check_r854 import median
from check_r877 import records


def verify(q,jobs,graphs,outputs,model,p):
    (ks,z),_ = jobs[0]
    ridge,basis,table = model
    direct = (ridge.predict(design([z],table[0],basis))>.5).astype(int).tolist()
    opts = [[k for k in range(1,7) if all(not b or (d>=k)==(b>0)
             for d,b in enumerate(v,1))] for v in z]
    first = [(v+[1]).index(1)+1 for v in direct]
    rules = dict(direct=direct,pad=[[0]+v+[1]*6 for v in direct],
                 first=first,clip=[min(o,key=lambda k:abs(k-r)) for o,r in zip(opts,first)],
                 fit=median(opts,p))
    assert set(outputs)==set(arms)
    for a in arms:
        assert rules[a]==outputs[a][0] and len(outputs[a][1])==128
    pairs = [set(combinations(t,2)) for t in q]
    self_masks = [sum(1<<j for j,t in enumerate(pairs) if (u,u) in t) for u in range(12)]
    repeated = sum(self_masks)
    errors = [0]*len(arms)
    flips = [0,0]
    for i,x in enumerate(graphs):
        edges = {e for e,b in zip(combinations(range(12),2),x,strict=True) if b}
        cross = sum(1<<j for j,t in enumerate(pairs) if t&edges)
        degrees = [sum(u in e for e in edges) for u in range(12)]
        def threshold(r):
            return cross | sum(m for m,d,k in zip(self_masks,degrees,r) if d>=k)
        gold = threshold(ks)
        answer = cross | sum(m for m,d,v in zip(self_masks,degrees,rules['pad']) if v[d])
        for j,a in enumerate(arms):
            mask = answer if j<2 else threshold(rules[a])
            assert outputs[a][1][i]==mask and not (mask^gold)&~repeated
            errors[j] += (mask^gold).bit_count()
            if a=='clip':
                flips[0] += ((answer^gold)&~(mask^gold)).bit_count()
                flips[1] += ((mask^gold)&~(answer^gold)).bit_count()
    return [128*repeated.bit_count(),*errors,*flips,sum(a!=b for a,b in zip(first,rules['clip']))]


def audit(root):
    rows = records(root,'runs')
    meta = json.loads((root/'meta.json').read_text())
    times,counts = [],[]
    for seed,info in zip(range(894001,894013),meta['training'],strict=True):
        p,cache,_ = prior(seed)
        assert (seed,p)==(info['seed'],info['p'])
        model,_ = train(seed,'hot1024',cache)
        for rate,i,q,jobs,graphs in inputs(seed):
            r = next(rows)
            assert (r['seed'],r['rate'],r['i'])==(seed,rate,i)
            trials = r['trials']
            assert len(trials)==5 and all(set(t)==set(arms) for t in trials)
            for t in trials:
                assert all(len(v)==6 and v[0]>0 and min(np.diff(v))>0 for v in t.values())
            times.append(np.median([[t[a] for a in arms] for t in trials],axis=0))
            counts.append(verify(q,jobs,graphs,r['outputs'],model,p))
    assert next(rows,None) is None
    c = np.array(counts).reshape(12,5,8,9).sum(2)
    acc = 100*(1-c[:,:,1:6]/c[:,:,:1])
    ns = np.array(times).reshape(12,40,5,6).mean(1)
    ids = np.random.default_rng(894).integers(12,size=(10000,12))
    out = dict(arms=arms,uses=[0,*prefix],counts=c.sum(0).tolist(),
               accuracy=acc.mean(0).tolist(),mean_ns=ns.mean(0).tolist(),
               range_ns=np.percentile(times,[0,50,100],axis=0).tolist())
    def verdict(val,draws,target):
        lo,hi = np.percentile(draws,[1.25,98.75])
        return [val,lo,hi,'PASS' if lo>=target else 'FAIL' if hi<target else 'UNCERTAIN']
    def saving(v):
        return 1-v[...,3,-1]/v[...,:2,-1].min(-1)
    d = (acc[:,:,3]-acc[:,:,0]).mean(1)
    out['quality'] = verdict(d.mean(),d[ids].mean(1),-.05)
    out['saving'] = verdict(saving(ns.mean(0)),saving(ns[ids].mean(1)),.05)
    return out


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
