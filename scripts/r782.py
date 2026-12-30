"""Elide routing features only when a worst-case score gap permits."""
from r780 import (Path, sys, json, np, median, now, methods, choose, keys, Random)

EPS = 0.01  # nanoseconds, near ties use original float64 path


def load():
    fit = json.loads(Path('results/r780/fit.json').read_text())
    return tuple(np.array(fit[k],dtype=float) for k in ('fixed','pooled','means','weights'))


def bounds(n,w):
    # Superset: at least three labels are needed for eight distinct triples.
    x = np.array([[1,int(n==10),p,d,l] for p in range(6)
                  for d in range(n-p+1) for l in range(3,6)])
    scores = x@w
    assert scores.min()>0  # clipping inactive for this fit
    return (scores[:,:,None]-scores[:,None,:]).max(axis=0)


def compile_selector(model):
    fixed,_,_,w = model
    gap = fixed[:,None]-fixed[None,:]
    np.fill_diagonal(gap,-np.inf)
    a,b = bounds(8,w),bounds(10,w)

    def winner(worst):
        found = np.flatnonzero(worst.max(axis=1)<-EPS)
        return methods[found[0]] if len(found) else None

    constant = [winner(gap+n*np.maximum(a,b)) for n in range(321)]
    pure = [int(len(set(t))==1) for t in keys]
    double = [int(len(set(t))==2) for t in keys]
    labels = [sum(1<<i for i in set(t)) for t in keys]

    def select(batch):
        n = len(batch)
        if not 1<=n<=320:
            return choose(batch,'learned',model),'fallback'
        if constant[n]:
            return constant[n],'length'
        ten = sum(len(ids)==10 for ids in batch)
        route = winner(gap+(n-ten)*a+ten*b)
        if route:
            return route,'mix'
        p = d = l = 0
        for ids in batch:
            mask = 0
            for k in ids:
                p += pure[k]
                d += double[k]
                mask |= labels[k]
            l += mask.bit_count()
        costs = fixed+np.array([n,ten,p,d,l])@w
        order = np.argsort(costs)
        if costs[order[1]]-costs[order[0]]<=EPS:
            return choose(batch,'learned',model),'fallback'
        return methods[order[0]],'aggregate'
    return select


def run(root):
    model = load()
    rng = Random(782)
    timings = []
    for _ in range(11):
        start = now()
        select = compile_selector(model)
        timings.append(now()-start)
    records = []
    for study in (780,781):
        for j,line in enumerate(Path(f'results/r{study}/runs.jsonl').read_text().splitlines()):
            row = json.loads(line)
            batch = row['batch']
            expected = row['choices']['learned']
            elapsed = [[],[]]
            for rep in range(21):
                for k in rng.sample(range(2),2):
                    start = now()
                    if k:
                        result,kind = select(batch)
                    else:
                        result = choose(batch,'learned',model)
                    elapsed[k].append(now()-start)
                    assert result==expected
            records.append(dict(study=study,j=j,n=len(batch),mix=row['mix'],kind=kind,
                                mode=expected,ns=elapsed))
    check_rng = Random(782)
    counts = {}
    for _ in range(1000):
        batch = [sorted(check_rng.sample(range(35),check_rng.choice((8,10))))
                 for _ in range(check_rng.randint(1,320))]
        route,kind = select(batch)
        assert route==choose(batch,'learned',model)
        counts[kind] = counts.get(kind,0)+1
    with (root/'samples.json').open('x') as f:
        print(json.dumps(dict(compile_ns=timings,records=records,random=counts)),file=f)
    groups = {}
    for r in records:
        groups.setdefault((r['study'],r['n'],r['mix']),[]).append([median(x) for x in r['ns']])
    rng = np.random.default_rng(782)
    boot = np.zeros((10000,2))
    for group in groups.values():
        boot += np.array(group)[rng.integers(len(group),size=(10000,len(group)))].sum(1)
    lo,hi = np.quantile(boot[:,1]/boot[:,0],[.025,.975])
    costs = np.array([v for group in groups.values() for v in group])
    saved = (costs[:,0]-costs[:,1]).mean()
    stats = dict(total_ms=(costs.sum(0)/1e6).tolist(),median_ns=np.median(costs,axis=0).tolist(),
                 stages={k:sum(r['kind']==k for r in records) for k in ('length','mix','aggregate','fallback')},
                 ratio=costs[:,1].sum()/costs[:,0].sum(),ci=[lo,hi],random=counts,
                 compile_ns=median(timings),break_even=int(np.ceil(median(timings)/saved)) if saved>0 else None,
                 status='PASS' if hi<=.5 else 'FAIL' if lo>.5 else 'UNCERTAIN')
    with (root/'summary.json').open('x') as f:
        print(json.dumps(stats,indent=2),file=f)
    print(stats)


if __name__=='__main__':
    run(Path(sys.argv[1]))
