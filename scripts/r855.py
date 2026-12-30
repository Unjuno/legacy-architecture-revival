"""Infer whether borrowing evidence across types is warranted."""
from r854 import (Path,sys,json,inputs,random,sample,combinations,sqrt,clock,
                  acquire,posterior,bind,lanes,compile_lanes,grammar,subprocess)

arms = ('mid','shared','select','average','informed')


def adaptive(z,p,hard):
    options = [[k for k in range(1,7) if all(not b or (d>=k)==(b>0)
                for d,b in enumerate(row,1))] for row in z]
    odds = [1.]*6
    for ks in options:
        for l in range(6):
            odds[l] *= 1-p+6*p*(l+1 in ks)/len(ks)
    shared = sum(odds)>6
    if hard:
        return (posterior(z,p) if shared else acquire('mid',z,None)),shared
    result = []
    for ks in options:
        # Divide out this slot's contribution before scoring each cutoff.
        rest = [v/(1-p+6*p*(l+1 in ks)/len(ks)) for l,v in enumerate(odds)]
        base = 6+(1-p)*sum(rest)
        masses = [base+6*p*rest[k-1] for k in ks]
        result.append(next(k for j,k in enumerate(ks)
                           if 2*sum(masses[:j+1])>=sum(masses)*(1-1e-12)))
    return result,shared


def run(root):
    base = compile_lanes(grammar(12))
    rng = random.Random(855)
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),training=[])
    with (root/'runs.jsonl').open('x') as f:
        for seed,p,i,ks,z,_,x,h,q in inputs(85501,10):
            if i==0 and p:
                train = random.Random(str(seed)+'train')
                start = clock()
                data = [sample(train,7,.8) for _ in range(1024)]
                ready = clock()
                same = sum(a==b for y,_ in data for a,b in combinations(y,2))
                est = sqrt(max(0,(6*same/(21*len(data))-1)/5))
                meta['training'].append([seed,est,ready-start,clock()-ready])
            row = dict(seed=seed,p=p,i=i,z=z,ks=ks,x=x,q=q)
            for a in rng.sample(arms,len(arms)):
                start = clock()
                if a in ('select','average'):
                    rules,shared = adaptive(z,est,a=='select')
                    row['selected'] = shared
                elif a=='mid':
                    rules = acquire('mid',z,None)
                else:
                    rules = posterior(z,p if a=='informed' else est)
                elapsed = clock()-start
                mask = lanes(x,bytes(len(x)),q,bind(base,rules,12))
                row[a] = [rules,mask,elapsed]
            print(json.dumps(row),file=f)
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    run(Path(sys.argv[1]))
