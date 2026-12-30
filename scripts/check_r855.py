"""Independent twelve-component integration and direct graph verification."""
import gzip
from math import prod
from r855 import Path,sys,json,inputs,arms,combinations
from check_r854 import np,median


def check(row,t,est):
    s,p,i,ks,z,_,x,h,q = t
    assert [row[a] for a in ('seed','p','i','ks','z','x','q')]==json.loads(json.dumps([s,p,i,ks,z,x,q]))
    opts = [[k for k in range(1,7) if all(not b or (d>=k)==(b>0)
             for d,b in enumerate(r,1))] for r in z]
    table = [[1.]*6 for _ in range(6)]+[[1-est+6*est*(k==l) for k in range(6)] for l in range(6)]
    evidence = [[sum(v[k-1] for k in o) for o in opts] for v in table]
    score = list(map(prod,evidence))
    shared = sum(score[6:])>sum(score[:6])
    assert row['selected']==shared
    assert row['select'][0]==row['shared' if shared else 'mid'][0]
    assert row['mid'][0]==median(opts,0)
    assert row['shared'][0]==median(opts,est)
    assert row['informed'][0]==median(opts,p)
    for j,o in enumerate(opts):
        weights = [sum(prod(e[:j]+e[j+1:])*v[k-1] for e,v in zip(evidence,table)) for k in o]
        assert row['average'][0][j]==next(k for a,k in enumerate(o)
                                          if 2*sum(weights[:a+1])>=sum(weights)*(1-1e-12))
    edges = {pair for pair,b in zip(combinations(range(12),2),x) if b}
    d = [sum(i in e for e in edges) for i in range(12)]
    def hits(rules):
        return sum(1<<j for j,t in enumerate(q) if any(
            (d[u]>=rules[u] if u==v else (u,v) in edges) for u,v in combinations(t,2)))
    ref = hits(ks)
    for a in arms:
        assert hits(row[a][0])==row[a][1]
    return [sum(len(set(t))<3 for t in q),int(shared)]+[
        (ref^row[a][1]).bit_count() for a in arms]+[row[a][2] for a in arms]


def audit(root):
    est = {s:e for s,e,*_ in json.loads((root/'meta.json').read_text())['training']}
    data = {.8:[],0:[]}
    path = root/'runs.jsonl'
    with (path.open() if path.exists() else gzip.open(root/'runs.jsonl.gz','rt')) as f:
        for row,t in zip(map(json.loads,f),inputs(85501,10),strict=True):
            data[t[1]].append(check(row,t,est[t[0]]))
    ids = np.random.default_rng(855).integers(10,size=(10000,10))
    result = {}
    for p,rows in data.items():
        x = np.array(rows)
        b = x.reshape(10,128,-1).sum(1)[ids].sum(1)
        sums = x.sum(0)
        lo,hi = np.percentile((b[:,6]-b[:,5])/b[:,0],[1.25,98.75])
        result[p] = dict(counts=sums[:7].tolist(),accuracy=(1-sums[2:7]/sums[0]).tolist(),
                         ns=np.percentile(x[:,7:],[0,50,100],axis=0).tolist(),
                         delta=[(sums[6]-sums[5])/sums[0],lo,hi],
                         status='PASS' if lo>=-.0025 else 'FAIL' if hi<-.0025 else 'UNCERTAIN')
    return result


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
