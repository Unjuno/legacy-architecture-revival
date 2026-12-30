"""Fit from sparse support or marginalize a continuous copy probability."""
from r902 import (Path,sys,json,random,clock,subprocess,np,grammar,task,centers,
                  base,compile_probes,dictionary,infer,compile_bank,evaluate)

rates = (.1,.35,.65,.9)
arms = ('half','fit','uniform','oracle')
grid = np.arange(20)/20


def sample(rng,p,n):
    c = rng.choices(centers,base)[0]
    ks = [rng.choice(c) if rng.random()<p else rng.randint(1,6) for _ in range(n)]
    z = [[0]*5 for _ in ks]
    for row,k in zip(z,ks):
        for d in rng.sample(range(1,6),3):
            row[d-1] = 1 if d>=k else -1
    return ks,z


def panels(seed,p):
    rng = random.Random(f'test/{seed}/{p}')
    universe = sorted(grammar(12))
    for i in range(8):
        q = rng.sample(universe,175)
        yield i,q,[(sample(rng,p,12),task(rng,12,48)[0]) for _ in range(16)]


def emission(p):
    return np.array([[(1-p)/6+p*(k in c)/len(c) for k in range(1,7)] for c in centers])


def integrated(cache,n=7):
    nodes,w = np.polynomial.legendre.leggauss(n)
    return dictionary(cache,np.vstack([emission((x+1)/2) for x in nodes])),np.kron(w/2,base)


def estimate(z,keys,factors):
    ids = np.array([[keys[tuple(row)] for row in rows] for rows in z])
    scores = np.array([np.log(f[ids].prod(1)@base).sum() for f in factors])
    return float(grid[scores.argmax()]),scores.tolist()


def prepare(cache):
    factors = [dictionary(cache,emission(p))[1] for p in grid]
    return {r:i for i,r in enumerate(cache)},factors


def run(root):
    start = clock()
    cache = compile_probes(0.)
    grammar_ns = clock()-start
    tables,setup = {},{}
    for a,fn in [('half',lambda:(dictionary(cache,emission(.5)),base)),
                 ('uniform',lambda:integrated(cache)),('grid',lambda:prepare(cache))]:
        start = clock()
        tables[a] = fn()
        setup[a] = clock()-start
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),grammar_ns=grammar_ns,
                setup_ns=setup,versions=[sys.version,np.__version__],training=[])
    rng = random.Random(904)
    with (root/'runs.jsonl').open('x') as f:
        for seed in range(904001,904025):
            for p in rng.sample(rates,4):
                source = random.Random(f'train/{seed}/{p}')
                start = clock()
                z = [sample(source,p,7)[1] for _ in range(128)]
                ready = clock()
                fitted,scores = estimate(z,*tables['grid'])
                done = clock()
                tables['fit'] = dictionary(cache,emission(fitted)),base
                meta['training'].append([seed,p,fitted,scores,[ready-start,done-ready,clock()-done]])
                tables['oracle'] = dictionary(cache,emission(p)),base
                for i,q,jobs in panels(seed,p):
                    row = dict(seed=seed,p=p,i=i,trials=[])
                    for _ in range(5):
                        times,out = {},{}
                        for a in rng.sample(arms,4):
                            start = clock()
                            bank = compile_bank(q)
                            rules = infer(jobs,*tables[a])
                            out[a] = [(r,evaluate(x,q,r,bank)) for r,(_,x) in zip(rules,jobs,strict=True)]
                            times[a] = clock()-start
                        assert row.setdefault('outputs',out)==out
                        row['trials'].append(times)
                    print(json.dumps(row),file=f)
    (root/'meta.json').write_text(json.dumps(meta))


if __name__=='__main__':
    run(Path(sys.argv[1]))
