"""Recompute local marginal masses by summing over six latent values."""
import gzip
from math import prod
from r854 import inputs,arms,combinations,json,np,sys,Path


def median(options,p):
    joint = [[1-p+6*p*(k==l) for k in range(1,7)] for l in range(1,7)]
    evidence = [[sum(row[k-1] for k in ks) for ks in options] for row in joint]
    out = []
    for i,ks in enumerate(options):
        rest = [prod(row[:i]+row[i+1:]) for row in evidence]
        weights = [sum(r*row[k-1] for r,row in zip(rest,joint)) for k in ks]
        out.append(next(k for j,k in enumerate(ks)
                        if 2*sum(weights[:j+1])>=sum(weights)*(1-1e-12)))
    return out


def verify(r,t,est):
    s,p,i,ks,z,other,x,h,q = t
    assert [r[a] for a in ('seed','p','i','ks','z','other','x','h','q')]==json.loads(json.dumps(t))
    intervals = [[k for k in range(1,7) if all(not b or (d>=k)==(b==1)
                  for d,b in enumerate(row,1))] for row in z]
    assert all(k in o for k,o in zip(ks,intervals)) and r['gold']['rules']==ks
    assert r['mid']['rules']==[o[(len(o)-1)//2] for o in intervals]
    assert r['fit']['rules']==median(intervals,est)
    assert r['known']['rules']==median(intervals,p)
    assert r['project']['rules']==[min(o,key=lambda k:abs(k-v))
                                   for o,v in zip(intervals,r['direct']['rules'])]
    g = [set() for _ in ks]
    for (u,v),bit in zip(combinations(range(12),2),x,strict=True):
        if bit:
            g[u].add(v)
            g[v].add(u)
    repeated = sum(1<<j for j,t in enumerate(q) if len(set(t))<3)
    def miss(a):
        rules = r[a]['rules']
        assert len(rules)==12 and all(type(k)==int and 1<=k<=6 for k in rules)
        mask = sum(1<<j for j,t in enumerate(q) if any(
            (len(g[u])>=rules[u] if u==v else v in g[u]) for u,v in combinations(t,2)))
        assert mask==r[a]['mask'] and len(r[a]['ns'])==3 and min(r[a]['ns'])>0
        err = mask^r['gold']['mask']
        assert not err&~repeated
        return err
    base = miss('mid')
    out = {}
    for a in arms:
        pred = r[a]['rules']
        e = miss(a)
        out[a] = [repeated.bit_count(),e.bit_count(),sum(k==l for k,l in zip(ks,pred)),
                  sum(k not in o for k,o in zip(pred,intervals)),(base&~e).bit_count(),
                  (e&~base).bit_count(),*r[a]['build'],np.median(r[a]['ns'])]
    return out


def audit(root):
    meta = json.loads((root/'meta.json').read_text())
    est = {s:e for s,e,*_ in meta['training']}
    data = {.8:[],0:[]}
    path = root/'runs.jsonl'
    with (path.open() if path.exists() else gzip.open(root/'runs.jsonl.gz','rt')) as f:
        for r,t in zip(map(json.loads,f),inputs(),strict=True):
            data[t[1]].append(verify(r,t,est[t[0]]))
    ids = np.random.default_rng(854).integers(5,size=(10000,5))
    result = {}
    for p,rows in data.items():
        out,boot = {},{}
        for a in arms:
            x = np.array([r[a] for r in rows])
            total = x.sum(0)
            b = x.reshape(5,128,9).sum(1)[ids].sum(1)
            boot[a] = 1-b[:,1]/b[:,0]
            out[a] = dict(counts=total[:6].astype(int).tolist(),accuracy=1-total[1]/total[0],
                          slot=total[2]/7680,mean_ns=x[:,6:].mean(0).tolist(),
                          ns=np.percentile(x[:,6:],[0,50,100],axis=0).tolist())
        for a in ('mid','fit','shuffle'):
            lo,hi = np.percentile(boot['direct']-boot[a],[1.25,98.75])
            status = 'PASS' if lo>=.01 else 'FAIL' if hi<.01 else 'UNCERTAIN'
            out['vs_'+a] = [out['direct']['accuracy']-out[a]['accuracy'],lo,hi,
                            status if p and a!='shuffle' else 'descriptive']
        result[p] = out
    return result


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
