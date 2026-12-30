"""Independent R852 lane masks, exact likelihood products and probe traces."""
from math import prod
from r864 import Path,sys,json,train,inputs,laws,weights,setup,arms
from check_r856 import posterior,combinations,np,gzip
from r852 import bind,lanes


def verify(row,t,chosen,priors,base):
    ks,z,x,hits = t
    opts = [[k for k in range(6) if all(not v or (d>=k)==(v==1)
             for d,v in enumerate(obs))] for obs in z]
    def mask(y):
        return lanes(x,bytes(len(x)),hits,bind(base,y,12))
    gold = mask(ks)
    low = mask([min(o)+1 for o in opts])
    high = mask([max(o)+1 for o in opts])
    choices = [mask(posterior(opts,p)[0]) for p in priors]
    diff = choices[0]^choices[1]
    expected = dict(local=mask([o[(len(o)-1)//2]+1 for o in opts]),
                    likelihood=choices[chosen],exact=gold,
                    disagree=(choices[0]&choices[1])|(gold&diff))
    edges = {e for e,v in zip(combinations(range(12),2),x) if v}
    deg = [sum(i in e for e in edges) for i in range(12)]
    assert len(row['trials'])==3
    out = []
    for a in arms:
        needed = {'exact':low^high,'disagree':diff}.get(a,0)
        slots = {q[1] for j,q in enumerate(hits) if needed>>j&1}
        required = sorted([u,deg[u],int(deg[u]>=ks[u])] for u in slots)
        for trial in row['trials']:
            ns,pred,calls = trial[a]
            assert ns>0 and pred==expected[a] and sorted(calls)==required
        errors = pred^gold
        baseline = expected['likelihood']^gold
        out.extend([errors.bit_count(),len(slots),np.median([t[a][0] for t in row['trials']]),
                    (baseline&~errors).bit_count(),(errors&~baseline).bit_count()])
    return [sum(len(set(q))<3 for q in hits),*out]


def audit(root):
    priors,base = setup()
    law = [laws(w)[7] for w in weights]
    meta = json.loads((root/'meta.json').read_text())
    assert len(meta['panels'])==128
    path = root/'runs.jsonl'
    rows = []
    with (path.open() if path.exists() else gzip.open(str(path)+'.gz','rt')) as file:
        for j,(s,f,chosen,_,_) in enumerate(meta['panels']):
            assert (s,f)==(864001+j//2,j%2)
            hist = train(s,f)
            scores = [prod(p[c]**v for c,v in hist.items()) for p in law]
            assert chosen==int(scores[1]>scores[0])
            for i,t in enumerate(inputs(s,f)):
                row = json.loads(next(file))
                assert [s,f,i]==[row[k] for k in ('seed','f','i')]
                rows.append(verify(row,t,chosen,priors,base))
        assert next(file,None) is None
    x = np.array(rows)
    b = x.reshape(64,32,-1).sum(1)[np.random.default_rng(864).integers(64,size=(10000,64))].sum(1)
    total = x.sum(0)
    result = dict(repeated=int(total[0]),correct_panels=sum(f==c for _,f,c,*_ in meta['panels']))
    for i,a in enumerate(arms):
        err,calls,time,fix,breaks = total[1+i*5:6+i*5]
        result[a] = dict(acc=1-err/total[0],calls=calls,mean_ns=time/len(x),fix=fix,breaks=breaks,
                         ns=np.percentile(x[:,3+5*i],[0,50,100]).tolist())
    def ci(v):
        return np.percentile(v,[2.5,97.5]).tolist()
    speed = ci(b[:,8]/b[:,18])
    quality = ci((b[:,6]-b[:,11])/b[:,0])
    reads = ci(b[:,12]/len(x))
    result['exact_test'] = [speed,'PASS' if speed[0]>=2 else 'FAIL' if speed[1]<2 else 'UNCERTAIN']
    result['disagree_test'] = [quality,reads,'PASS' if quality[0]>=-.001 and reads[1]<=.1
                              else 'FAIL' if quality[1]<-.001 or reads[0]>.1 else 'UNCERTAIN']
    result['extra_delay_ns'] = (total[8]-total[18])/total[17]
    return result


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
