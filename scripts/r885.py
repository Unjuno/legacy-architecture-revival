"""Route collision acquisition from probe evidence alone."""
from r854 import (Path,sys,json,random,clock,subprocess,grammar,task,np,sklearn,
                  sample,posterior,acquire,combinations,sqrt)
from experiments.faustus_minimal.output_masks import compile_bank,evaluate

arms = ('mid','fit','likelihood','votes','known','gold')
rates = (0,.2,.4,.6,.8)


def fit(seed):
    rng = random.Random(f'train/{seed}')
    start = clock()
    data = [sample(rng,7,.8)[0] for _ in range(1024)]
    ready = clock()
    same = sum(a==b for ks in data for a,b in combinations(ks,2))
    p = sqrt((6*same/(21*len(data))-1)/5)
    return [seed,p,ready-start,clock()-ready]


def inputs(seed):
    rng = random.Random(seed)
    universe = sorted(grammar(12))
    for rate in rates:
        for i in range(32):
            ks,z = sample(rng,12,rate)
            x = task(rng,12,48)[0]
            yield rate,i,ks,z,x,rng.sample(universe,175)


def select(z,p):
    weights = [1.]*6
    for row in z:
        lo = 1+max((d for d,b in enumerate(row,1) if b<0),default=0)
        hi = min((d for d,b in enumerate(row,1) if b>0),default=6)
        extra = 6*p/(hi-lo+1)
        for k in range(1,7):
            weights[k-1] *= 1-p+extra*(lo<=k<=hi)
    return sum(weights)>6


def route(a,z,p):
    if a=='likelihood':
        use = select(z,p)
    else:
        mid = acquire('mid',z,None)
        use = max(mid.count(k) for k in set(mid))>=6
        if not use:
            return mid,False
    return (posterior(z,p) if use else acquire('mid',z,None)),use


def run(root):
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),
                versions=[sys.version,np.__version__,sklearn.__version__],training=[])
    rng = random.Random(885)
    with (root/'runs.jsonl').open('x') as f:
        for s in range(885001,885033):
            info = fit(s)
            meta['training'].append(info)
            for rate,i,ks,z,x,q in inputs(s):
                row = dict(seed=s,rate=rate,i=i,trials=[])
                for _ in range(3):
                    t = {}
                    for a in rng.sample(arms,len(arms)):
                        start = clock()
                        use = None
                        if a in ('likelihood','votes'):
                            rules,use = route(a,z,info[1])
                        elif a=='gold':
                            rules = ks
                        elif a=='mid':
                            rules = acquire('mid',z,None)
                        else:
                            rules = posterior(z,info[1] if a=='fit' else rate)
                        ready = clock()
                        mask = evaluate(x,q,rules,compile_bank(q))
                        t[a] = [ready-start,clock()-start,rules,mask,use]
                    row['trials'].append(t)
                print(json.dumps(row),file=f)
    (root/'meta.json').write_text(json.dumps(meta))


if __name__=='__main__':
    run(Path(sys.argv[1]))
