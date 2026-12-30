"""Verify feasible intervals, every emitted answer and paired contrasts."""
from itertools import combinations
from r852 import Path,sys,json,np,inputs,arms,backends


def verify(r,task):
    s,i,k,z,x,h,q = task
    assert [r[a] for a in ('seed','i','gold_rules','observations','x','h','q')]==json.loads(json.dumps(task))
    g = [set() for _ in k]
    for (u,v),bit in zip(combinations(range(12),2),x,strict=True):
        if bit:
            g[u].add(v)
            g[v].add(u)
    repeat = sum(1<<j for j,t in enumerate(q) if len(set(t))<3)
    options = [[c for c in range(1,7) if all(not b or (d>=c)==(b==1)
                for d,b in enumerate(row,1))] for row in z]
    assert all(len([v for v in row if v])==3 for row in z)
    assert all(t in o for t,o in zip(k,options))
    assert r['fixed']['rules']==[2]*12 and r['gold']['rules']==k
    assert r['mid']['rules']==[o[(len(o)-1)//2] for o in options]
    assert r['project']['rules']==[min(o,key=lambda c:abs(c-p)) for o,p in zip(options,r['direct']['rules'])]
    masks = {}
    for a in arms:
        rules = r[a]['rules']
        assert len(rules)==12 and all(type(c)==int and 1<=c<=6 for c in rules)
        mask = sum(1<<j for j,t in enumerate(q) if any(
            (len(g[u])>=rules[u] if u==v else v in g[u]) for u,v in combinations(t,2)))
        for b in backends:
            rec = r[a][b]
            assert rec['mask']==mask and len(rec['ns'])==3 and min(rec['ns'])>0
        masks[a] = mask
    base = masks['mid']^masks['gold']
    result = {}
    for a in arms:
        err = masks[a]^masks['gold']
        assert not err & ~repeat
        rules = r[a]['rules']
        result[a] = [repeat.bit_count(),err.bit_count(),sum(p==t for p,t in zip(rules,k)),
                     int(rules==k),sum(p not in o for p,o in zip(rules,options)),
                     (base&~err).bit_count(),(err&~base).bit_count(),r[a]['acquire_ns'],
                     *[r[a][b]['bind_ns'] for b in backends],
                     *[np.median(r[a][b]['ns']) for b in backends]]
    return result


def verdict(lo,hi,target):
    return 'PASS' if lo>=target else 'FAIL' if hi<target else 'UNCERTAIN'


def audit(root):
    with (root/'runs.jsonl').open() as f:
        rows = [verify(r,t) for r,t in zip(map(json.loads,f),inputs(),strict=True)]
    ids = np.random.default_rng(852).integers(5,size=(10000,5))
    out,boot = {},{}
    for a in arms:
        x = np.array([r[a] for r in rows])
        sums = x.sum(0)
        z = x.reshape(5,128,12).sum(1)[ids].sum(1)
        boot[a] = z
        out[a] = dict(repeated=int(sums[0]),errors=int(sums[1]),repeat_acc=1-sums[1]/sums[0],
                      accuracy=1-sums[1]/(640*175),slot_acc=sums[2]/7680,exact=sums[3]/640,
                      inconsistent=int(sums[4]),fixes=int(sums[5]),regressions=int(sums[6]),
                      ns_mean=x[:,7:].mean(0).tolist(),ns_range=np.percentile(x[:,7:],[0,50,100],axis=0).tolist())
    d = boot['direct']
    for name,values,point,target in [
        ('quality',(boot['mid'][:,1]-d[:,1])/d[:,0],out['direct']['repeat_acc']-out['mid']['repeat_acc'],.01),
        ('speed',1-d[:,11]/d[:,10],1-out['direct']['ns_mean'][4]/out['direct']['ns_mean'][3],.1)]:
        lo,hi = np.percentile(values,[2.5,97.5])
        out[name] = [point,lo,hi,verdict(lo,hi,target)]
    return out


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
