"""Offline mixture weights over single and paired latent centers."""
from r856 import Path,sys,json,random,clock,subprocess,np,grammar,task,combinations
from r901 import compile_bank,evaluate,compile_probes,compile_panel,infer_panel

arms = ('mid','half','equal','learned','oracle')
families = ('single','skew_single','pair','skew_pair')
centers = [(i,) for i in range(1,7)]+list(combinations(range(1,7),2))
base = np.array([.5/6]*6+[.5/15]*15)
prob = np.array([[.2/6+.8*(i in c)/len(c) for i in range(1,7)] for c in centers])


def weights(family):
    pair = family.endswith('pair')
    w = np.array([float(len(c)==1+pair) for c in centers])
    if family.startswith('skew'):
        w *= [.8/(5 if pair else 1) if 1 in c else .2/(10 if pair else 5) for c in centers]
    return w/w.sum()


def sample(rng,family,n):
    c = rng.choices(centers,weights(family))[0]
    ks = [rng.choice(c) if rng.random()<.8 else rng.randint(1,6) for _ in range(n)]
    z = [[0]*5 for _ in ks]
    for row,k in zip(z,ks):
        for d in rng.sample(range(1,6),3):
            row[d-1] = 1 if d>=k else -1
    return ks,z


def fit(seed,family):
    rng = random.Random(f'train/{seed}/{family}')
    start = clock()
    ks = np.array([sample(rng,family,7)[0] for _ in range(128)])
    ready = clock()
    likelihood = prob[:,ks-1].prod(axis=2).T
    w = base
    for _ in range(20):
        joint = likelihood*w
        w = ((joint/joint.sum(1,keepdims=True)).sum(0)+base)/129
    return w,[ready-start,clock()-ready]


def panels(seed,family):
    rng = random.Random(f'test/{seed}/{family}')
    universe = sorted(grammar(12))
    for i in range(8):
        q = rng.sample(universe,175)
        yield i,q,[(sample(rng,family,12),task(rng,12,48)[0]) for _ in range(16)]


def dictionary(cache,emission=prob):
    keys = {row:i for i,row in enumerate(cache)}
    valid = np.array([[k in v[0] for k in range(1,7)] for v in cache.values()])
    mass = valid[:,:,None]*emission.T
    factors = mass.sum(1)
    return keys,factors,mass.cumsum(1)[:,:5,:]/factors[:,None,:]


def infer(jobs,compiled,w):
    keys,factors,cdf = compiled
    ids = np.array([[keys[tuple(v)] for v in z] for (_,z),_ in jobs])
    latent = factors[ids].prod(1)*w
    scores = np.einsum('bijk,bk->bij',cdf[ids],latent)
    return (1+(scores<latent.sum(1)[:,None,None]*(.5-5e-13)).sum(2)).tolist()


def run(root):
    start = clock()
    cache = compile_probes(.5)
    simple = compile_panel(cache,.5)
    ready = clock()
    compiled = dictionary(cache)
    meta = dict(setup_ns=[ready-start,clock()-ready],versions=[sys.version,np.__version__],
                revision=subprocess.getoutput('git rev-parse HEAD'),training=[])
    rng = random.Random(902)
    with (root/'runs.jsonl').open('x') as f:
        for seed in range(902001,902025):
            for family in rng.sample(families,4):
                w,t = fit(seed,family)
                meta['training'].append([seed,family,t,w.tolist()])
                priors = dict(equal=base,learned=w,oracle=weights(family))
                for i,q,jobs in panels(seed,family):
                    row = dict(seed=seed,family=family,i=i,trials=[])
                    for _ in range(5):
                        times,out = {},{}
                        for a in rng.sample(arms,5):
                            start = clock()
                            bank = compile_bank(q)
                            if a=='mid':
                                rules = [[cache[tuple(v)][2] for v in z] for (_,z),_ in jobs]
                            elif a=='half':
                                rules = infer_panel(jobs,simple)
                            else:
                                rules = infer(jobs,compiled,priors[a])
                            out[a] = [(r,evaluate(x,q,r,bank)) for r,(_,x) in zip(rules,jobs,strict=True)]
                            times[a] = clock()-start
                        assert row.setdefault('outputs',out)==out
                        row['trials'].append(times)
                    print(json.dumps(row),file=f)
    (root/'meta.json').write_text(json.dumps(meta))


if __name__=='__main__':
    run(Path(sys.argv[1]))
