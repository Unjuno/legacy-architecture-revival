"""Independent multinomial sums, posterior replay and occupancy audit."""
from math import factorial,prod
from itertools import product,combinations,permutations
from scipy.stats import binomtest
from r858 import weights,inputs,train,np,json,Path,sys
from check_r856 import posterior,gzip


def census(root):
    raw = json.loads((root/'laws.json').read_text())
    laws = {}
    tv = []
    for n in range(1,8):
        result = {}
        for c,a,b in raw[str(n)]:
            assert sum(c)==n and c==sorted(c) and tuple(c) not in result
            factor = factorial(n)//prod(map(factorial,c))
            counts = [factor*sum(prod(v**i for v,i in zip(w,k))
                                 for k in set(permutations(c))) for w in weights]
            assert counts==[a,b]
            result[tuple(c)] = counts
        assert all(sum(v[j] for v in result.values())==40**n for j in (0,1))
        tv.append(sum(abs(a-b) for a,b in result.values())/(2*40**n))
        laws[n] = result
    assert tv[:3]==[0]*3 and tv[3]>0
    return tv,laws[7]


def verify(row,s,f,law,probs):
    assert (row['seed'],row['f'])==(s,f)
    hist = train(s,f)
    assert sorted(hist.items())==[(tuple(k),v) for k,v in row['hist']]
    likelihood = [prod(law[c][j]**v for c,v in hist.items()) for j in (0,1)]
    assert int(likelihood[1]>likelihood[0])==row['likelihood']
    observed = sum(v*sum(i*(i-1)*(i-2)*(i-3) for i in c) for c,v in hist.items())
    delta = [abs(observed*40**4-1024*840*sum(i**4 for i in w)) for w in weights]
    assert int(delta[1]<delta[0])==row['fourth']
    totals = np.zeros(7,dtype=int)
    for r,t in zip(row['tasks'],inputs(s,f),strict=True):
        ks,z,x,q = t
        assert [r[k] for k in ('ks','z','x','q')]==[ks,z,x,list(map(list,q))]
        opts = [[k for k in range(6) if all(not v or (d>=k)==(v==1)
                 for d,v in enumerate(obs))] for obs in z]
        edges = {e for e,b in zip(combinations(range(12),2),x) if b}
        deg = [sum(i in e for e in edges) for i in range(12)]
        terms = [(any(e in edges for e in combinations(t,2)),t[1] if len(set(t))<3 else None)
                 for t in q]
        def mask(y):
            return sum(1<<j for j,(hit,u) in enumerate(terms) if hit or (u is not None and deg[u]>=y[u]))
        ref = mask(ks)
        errors = []
        for j,a in enumerate(('A','B','mid')):
            y,out,_,_ = r[a]
            expected = ([1+o[(len(o)-1)//2] for o in opts] if j==2
                        else posterior(opts,probs[j])[0])
            assert y==expected and out==mask(y)
            errors.append((ref^out).bit_count())
        totals += [sum(u is not None for _,u in terms),errors[0],errors[row['fourth']],
                   errors[row['likelihood']],errors[1-f],errors[f],errors[2]]
    return [int(row['likelihood']==f),int(row['fourth']==f),*totals]


def decision(lo,hi,target):
    return 'PASS' if lo>=target else 'FAIL' if hi<target else 'UNCERTAIN'


def audit(root):
    tv,law = census(root)
    probs = [np.array(sorted(set(permutations(w))))/40 for w in weights]
    groups = [[],[]]
    path = root/'runs.jsonl'
    with (path.open() if path.exists() else gzip.open(root/'runs.jsonl.gz','rt')) as file:
        for r,(s,f) in zip(map(json.loads,file),product(range(85801,85865),range(2)),strict=True):
            groups[f].append(verify(r,s,f,law,probs))
    ids = np.random.default_rng(858).integers(64,size=(10000,64))
    result = dict(total_variation=tv)
    for name,rows in zip('AB',groups):
        x = np.array(rows)
        sums = x.sum(0)
        lo,hi = binomtest(int(sums[0]),64).proportion_ci(method='wilson')
        rec = dict(counts=sums.tolist(),selection=[sums[0]/64,lo,hi,decision(lo,hi,.9)])
        boot = x[ids].sum(1)
        lo,hi = np.percentile((boot[:,7]-boot[:,6])/boot[:,2],[2.5,97.5])
        rec['wrong_delta'] = [(sums[7]-sums[6])/sums[2],lo,hi,decision(lo,hi,-.0025)]
        rec['accuracy'] = dict(zip(('constant','fourth','likelihood','wrong','informed','mid'),
                                   1-sums[3:]/sums[2]))
        result[name] = rec
    return result


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
