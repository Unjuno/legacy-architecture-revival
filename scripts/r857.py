"""Matched second moments, selected third moments."""
from r856 import (random,task,grammar,bind,compile_lanes,lanes,prior,infer,np,
                  sqrt,Path,sys,json,clock,subprocess,acquire)

arms = ('mid','pair','triple','empirical','informed')


def rate(m,match):
    return sqrt(max(0,min(.999999,(match-1/6)/(1/m-1/6))))


def draw(rng,n,m):
    centers = rng.sample(range(1,7),m)
    p = rate(m,.28)
    return [rng.choice(centers) if rng.random()<p else rng.randint(1,6) for _ in range(n)]


def training(seed,m):
    rng = random.Random(f'{seed}/{m}/train')
    return [draw(rng,7,m) for _ in range(1024)]


def inputs(seed,m):
    rng = random.Random(f'{seed}/{m}/test')
    universe = sorted(grammar(12))
    for _ in range(16):
        y = draw(rng,12,m)
        z = []
        for k in y:
            row = [0]*5
            for d in rng.sample(range(1,6),3):
                row[d-1] = 1 if d>=k else -1
            z.append(row)
        x,_,_ = task(rng,12,48)
        yield y,z,x,rng.sample(universe,175)


def fit(data):
    counts = np.array([[y.count(k) for k in range(1,7)] for y in data])
    p2 = float((counts*(counts-1)).sum())/(42*len(data))
    p3 = float((counts*(counts-1)*(counts-2)).sum())/(210*len(data))
    candidates = {m:prior(m,rate(m,p2)) for m in (1,2,3)}
    def choose(order,observed):
        # Analytic distance to the attainable pair range avoids rounding ties.
        if order==2:
            return min(candidates,key=lambda m:max(0,observed-1/m,1/6-observed))
        return min(candidates,key=lambda m:abs(sum(candidates[m][0]**3)-observed))
    a,b = choose(2,p2),choose(3,p3)
    return [p2,p3,a,b],dict(pair=candidates[a],triple=candidates[b],
                              empirical=(counts+.5)/10)


def run(root):
    base = compile_lanes(grammar(12))
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'))
    (root/'meta.json').write_text(json.dumps(meta))
    with (root/'runs.jsonl').open('x') as f:
        for seed in range(85701,85765):
            for m in (1,2,3):
                data = training(seed,m)
                start = clock()
                stats,models = fit(data)
                row = dict(seed=seed,m=m,stats=stats,fit_ns=clock()-start,tasks=[])
                models['informed'] = prior(m,rate(m,.28))
                for y,z,x,q in inputs(seed,m):
                    r = dict(y=y,z=z,x=x,q=q)
                    for a in arms:
                        start = clock()
                        rules = acquire(a,z,None) if a=='mid' else infer(z,models[a])
                        made = clock()
                        out = lanes(x,bytes(len(x)),q,bind(base,rules,12))
                        r[a] = [rules,out,made-start,clock()-made]
                    row['tasks'].append(r)
                print(json.dumps(row),file=f)


if __name__=='__main__':
    run(Path(sys.argv[1]))
