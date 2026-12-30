"""Latent groups without membership labels. R852 lane executor."""
from r854 import (Path,sys,json,random,clock,subprocess,grammar,compile_lanes,
                  task,np,sklearn,MLPRegressor,acquire,bind,lanes,predict,
                  combinations,features,sqrt)
from r855 import adaptive

arms = ('mid','average','direct','project','double','empirical','informed')


def sample(rng,n,m):
    centers = rng.sample(range(1,7),m)
    ks = [rng.choice(centers) if rng.random()<.8 else rng.randint(1,6) for _ in range(n)]
    z = []
    for k in ks:
        row = [0]*5
        for d in rng.sample(range(1,6),3):
            row[d-1] = 1 if d>=k else -1
        z.append(row)
    return ks,z


def inputs():
    universe = sorted(grammar(12))
    for seed in range(85601,85606):
        rng = random.Random(seed)
        for m,count in ((2,256),(3,128)):
            for i in range(count):
                ks,z = sample(rng,12,m)
                x,_,_ = task(rng,12,48)
                yield seed,m,i,ks,z,x,rng.sample(universe,175)


def prior(m,p):
    return np.array([[(1-p)/6+p*(i in centers)/m for i in range(6)]
                     for centers in combinations(range(6),m)])


def infer(z,prob):
    valid = np.array([[all(not b or (d>=k)==(b>0) for d,b in enumerate(row,1))
                      for k in range(1,7)] for row in z],dtype=float)
    likelihood = valid@prob.T
    weights = likelihood.prod(axis=0)
    scores = ((weights/likelihood)@prob)*valid
    return (1+(scores.cumsum(axis=1)<scores.sum(axis=1,keepdims=True)*(.5-1e-12)).sum(axis=1)).tolist()


def fit(seed):
    start = clock()
    rng = random.Random(str(seed)+'train')
    data = [sample(rng,7,2) for _ in range(1024)]
    made = clock()
    match = sum(a==b for ks,_ in data for a,b in combinations(ks,2))/(21*len(data))
    rates = [sqrt(min(.999999,max(0,(match-1/6)/(1/m-1/6)))) for m in (1,2)]
    double = prior(2,rates[1])
    fitted = clock()
    empirical = np.array([[(ks.count(k)+.5)/10 for k in range(1,7)] for ks,_ in data])
    counted = clock()
    X,Y = [],[]
    for ks,z in data:
        X.extend(features(z,z))
        Y.extend(ks)
    model = MLPRegressor(hidden_layer_sizes=(16,),activation='tanh',random_state=seed,
                         learning_rate_init=.01,max_iter=150).fit(X,Y)
    return model,rates[0],double,empirical,[seed,rates,made-start,fitted-made,
                                          counted-fitted,clock()-counted,model.n_iter_]


def run(root):
    start = clock()
    base = compile_lanes(grammar(12))
    meta = dict(grammar_ns=clock()-start,revision=subprocess.getoutput('git rev-parse HEAD'),
                versions=[sys.version,np.__version__,sklearn.__version__],training=[])
    known = {m:prior(m,.8) for m in (2,3)}
    rng = random.Random(856)
    with (root/'runs.jsonl').open('x') as f:
        for seed,m,i,ks,z,x,q in inputs():
            if m==2 and i==0:
                model,p,double,empirical,stats = fit(seed)
                meta['training'].append(stats)
            row = dict(seed=seed,m=m,i=i,ks=ks,z=z,x=x,q=q)
            blob = bytes(len(x))
            for a in rng.sample(arms,len(arms)):
                start = clock()
                if a=='average':
                    rules = adaptive(z,p,False)[0]
                elif a in ('mid','direct','project'):
                    rules = predict(a,z,model,p)
                else:
                    rules = infer(z,double if a=='double' else empirical if a=='empirical' else known[m])
                made = clock()
                program = bind(base,rules,12)
                built = clock()
                mask = lanes(x,blob,q,program)
                row[a] = [rules,mask,[made-start,built-made,clock()-built]]
            print(json.dumps(row),file=f)
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    run(Path(sys.argv[1]))
