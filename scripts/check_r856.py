"""Independent cumulative evidence products, posterior risk and graph replay."""
import gzip
from r856 import Path,sys,json,inputs,arms,np,random,sample,combinations


def components(m,p):
    return [[(1-p)/6+(p/m if k in centers else 0) for k in range(1,7)]
            for centers in combinations(range(1,7),m)]


def posterior(opts,components):
    prob = np.asarray(components)
    ev = np.array([prob[:,o].sum(1) for o in opts])
    left = np.vstack([np.ones(len(prob)),ev[:-1].cumprod(0)])
    right = np.vstack([ev[:0:-1].cumprod(0)[::-1],np.ones(len(prob))])
    prob = np.einsum('ij,jk->ik',left*right,prob)
    for i,o in enumerate(opts):
        prob[i,:min(o)] = 0
        prob[i,max(o)+1:] = 0
    prob /= prob.sum(1)[:,None]
    return [next(k+1 for k,v in enumerate(row) if v>=.5-1e-12)
            for row in prob.cumsum(1)],prob


def verify(r,t,priors):
    seed,m,i,ks,z,x,q = t
    assert [r[k] for k in ('seed','m','i','ks','z','x','q')]==json.loads(json.dumps(t))
    opts = [[k for k in range(6) if all(not b or (d>=k)==(b==1)
             for d,b in enumerate(row))] for row in z]
    assert all(k-1 in o for k,o in zip(ks,opts))
    assert r['mid'][0]==[1+o[(len(o)-1)//2] for o in opts]
    assert r['project'][0]==[min(max(v,min(o)+1),max(o)+1) for v,o in zip(r['direct'][0],opts)]
    for a in ('double','average','empirical','informed'):
        expected,prob = posterior(opts,priors[m if a=='informed' else a])
        assert expected==r[a][0],(seed,m,i,a,expected,r[a][0])
    edges = {pair for pair,b in zip(combinations(range(12),2),x) if b}
    degree = [sum(u in e for e in edges) for u in range(12)]
    terms = [(any(e in edges for e in combinations(t,2)),t[1] if len(set(t))<3 else None) for t in q]
    def compute(y):
        return sum(1<<j for j,(hit,u) in enumerate(terms)
                   if hit or (u is not None and degree[u]>=y[u]))
    gold = compute(ks)
    base = gold^r['average'][1]
    repeated = sum(u is not None for _,u in terms)
    risks = [[0.,0.] for _ in ks]
    for hit,u in terms:
        if not hit and u is not None:
            p = prob[u,:degree[u]].sum()
            risks[u][0] += p
            risks[u][1] += 1-p
    out = {}
    for a in arms:
        y,mask,times = r[a]
        assert len(y)==12 and all(type(v)==int and 1<=v<=6 for v in y)
        assert compute(y)==mask and min(times)>0
        err = gold^mask
        risk = sum(risks[u][int(degree[u]>=v)] for u,v in enumerate(y))
        out[a] = [repeated,err.bit_count(),sum(v==k for v,k in zip(y,ks)),
                  sum(v-1 not in o for v,o in zip(y,opts)),(base&~err).bit_count(),
                  (err&~base).bit_count(),risk,*times]
    return out


def audit(root):
    meta = json.loads((root/'meta.json').read_text())
    rates = {s:r for s,r,*_ in meta['training']}
    data = {2:[],3:[]}
    path = root/'runs.jsonl'
    with (path.open() if path.exists() else gzip.open(root/'runs.jsonl.gz','rt')) as f:
        for row,t in zip(map(json.loads,f),inputs(),strict=True):
            s,m,i = t[:3]
            if m==2 and i==0:
                rng = random.Random(str(s)+'train')
                counts = np.array([[ks.count(k) for k in range(1,7)]
                                  for ks,_ in (sample(rng,7,2) for _ in range(1024))])
                agree = (counts*(counts-1)).sum()/(1024*42)
                a,b = rates[s]
                assert np.allclose([1/6+5*a*a/6,1/6+b*b/3],agree)
                priors = {'average':components(1,a)+components(1,0),'double':components(2,b),
                          'empirical':(counts+.5)/10,2:components(2,.8),3:components(3,.8)}
            data[m].append(verify(row,t,priors))
    ids = np.random.default_rng(856).integers(5,size=(10000,5))
    result = {}
    for m,rows in data.items():
        out,boot = {},{}
        for a in arms:
            x = np.array([r[a] for r in rows])
            total = x.sum(0)
            draws = x.reshape(5,-1,10).sum(1)[ids].sum(1)
            boot[a] = 1-draws[:,1]/draws[:,0]
            out[a] = dict(counts=total[:6].astype(int).tolist(),accuracy=1-total[1]/total[0],
                          expected=1-total[6]/total[0],slot=total[2]/(12*len(x)),
                          ns=np.percentile(x[:,7:],[0,50,100],axis=0).tolist())
        for a in ('average','double'):
            lo,hi = np.percentile(boot['direct']-boot[a],[1.25,98.75])
            status = 'PASS' if lo>=.005 else 'FAIL' if hi<.005 else 'UNCERTAIN'
            out['vs_'+a] = [out['direct']['accuracy']-out[a]['accuracy'],lo,hi,
                            status if m==2 else 'descriptive']
        result[m] = out
    return result


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
