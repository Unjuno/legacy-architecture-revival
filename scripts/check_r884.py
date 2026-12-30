"""Replay pairwise disjunction without packed bank execution."""
from itertools import combinations
from r884 import Path,sys,json,np,inputs,arms
from check_r854 import median
from check_r877 import records


def check(t,ks,z,x,q,p):
    feasible = [[k for k in range(1,7) if all(not b or (d>=k)==(b==1)
                 for d,b in enumerate(row,1))] for row in z]
    rules = {a:v[2] for a,v in t.items()}
    assert rules['gold']==ks and rules['fit']==median(feasible,p)
    assert rules['mid']==[o[(len(o)-1)//2] for o in feasible]
    assert rules['project']==[min(o,key=lambda k:abs(k-r))
                              for o,r in zip(feasible,rules['direct'])]
    raw = rules['answers']
    assert len(raw)==12 and all(len(v)==5 and set(v)<={0,1} for v in raw)
    assert rules['extract']==[next((d for d,b in enumerate(v,1) if b),6) for v in raw]
    edges = {pair for pair,b in zip(combinations(range(12),2),x,strict=True) if b}
    degrees = [sum(i in pair for pair in edges) for i in range(12)]
    repeated = sum(1<<j for j,y in enumerate(q) if len(set(y))<3)
    errors = []
    for a in arms:
        r = rules[a]
        if a=='answers':
            hits = [([0]+v+[1]*6)[d] for v,d in zip(r,degrees)]
        else:
            assert len(r)==12 and all(type(k)==int and 1<=k<=6 for k in r)
            hits = [d>=k for d,k in zip(degrees,r)]
        mask = sum(1<<j for j,y in enumerate(q) if any(
            hits[u] if u==v else (u,v) in edges for u,v in combinations(y,2)))
        assert mask==t[a][3]
        diff = mask^t['gold'][3]
        assert diff&~repeated==0
        errors.append(diff.bit_count())
    return repeated.bit_count(),errors,sum(v!=sorted(v) for v in raw)


def audit(root):
    meta = json.loads((root/'meta.json').read_text())
    rows = records(root,'runs')
    blocks = {p:[] for p in (.8,0)}
    timing = []
    for s,(training,_,_) in zip(range(884001,884013),meta['training'],strict=True):
        assert s==training[0]
        for p in blocks:
            blocks[p].append([])
        for p,i,ks,z,x,q in inputs(s):
            r = next(rows)
            assert (r['seed'],r['rate'],r['i'])==(s,p,i)
            trials = r['trials']
            assert len(trials)==3
            for t in trials:
                assert set(t)==set(arms)
                assert all(0<t[a][0]<t[a][1] and t[a][2:]==trials[0][a][2:] for a in arms)
            n,e,bad = check(trials[0],ks,z,x,q,training[1])
            blocks[p][-1].append([n,bad,*e])
            timing.append(np.median([[t[a][:2] for a in arms] for t in trials],axis=0))
    assert next(rows,None) is None
    ids = np.random.default_rng(884).integers(12,size=(10000,12))
    out = dict(arms=arms,acquire_total_ns=np.percentile(timing,[0,50,100],axis=0).tolist())
    for p,b in blocks.items():
        v = np.sum(b,axis=1)
        acc = 100*(1-v[:,2:]/v[:,0,None])
        rec = dict(counts=v.tolist(),accuracy=acc.mean(0).tolist(),
                   invalid=int(v[:,1].sum()))
        for a,c,target in [('answers','direct',.25),('fit','answers',-.25)]:
            delta = acc[:,arms.index(a)]-acc[:,arms.index(c)]
            lo,hi = np.percentile(delta[ids].mean(1),[1.25,98.75])
            rec[a+'-'+c] = [delta.mean(),lo,hi,
                            'PASS' if lo>=target else 'FAIL' if hi<target else 'UNCERTAIN']
        out[p] = rec
    return out


if __name__=='__main__':
    root = Path(sys.argv[1])
    with (root/'summary.json').open('x') as f:
        print(json.dumps(audit(root),indent=2),file=f)
