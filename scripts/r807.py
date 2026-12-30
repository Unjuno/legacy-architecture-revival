"""Replace origin locations at fixed count, retaining marker identities."""
from r806 import Path,sys,workloads,measure,fixed,run,json,replay,np,choose as previous

arms = (*fixed,'count','sum')


def panel(first,counts):
    pools = {}
    for (seed,d,n,h,t),g,o,q in workloads(first):
        if n!=8:
            continue
        if not h:
            pools[t] = o,q
            continue
        low,queries = pools[t]
        assert queries==q
        for b in counts:
            positions = {i:o[i] if i<b else low[i] for i in range(n)}
            assert len(set(positions.values()))==8
            assert sum(len(g[x])>16 for x in positions.values())==b
            yield (seed,d,n,b,t),g,positions,q


def stream():
    return panel(80701,range(0,9,2))


def choose(m,g,o,q,table):
    if m=='count':
        return 'cold_r' if len(o)==8 else 'selected'
    return previous(m,g,o,q,table)


def execute(m,g,o,q,table):
    if m not in fixed:
        m = choose(m,g,o,q,table)
    return run(m,g,o,q,table)


def analyze(records,methods,seed,counts,controls,gate):
    a = np.array([r[1] for r in records])
    keys = np.array([r[0] for r in records])
    assert a.shape==(256*len(counts),len(methods))
    assert np.array_equal(keys[:,0],np.repeat(np.arange(seed*100+1,seed*100+17),16*len(counts)))
    means = a.reshape(16,-1,len(methods)).mean(1)
    ix = np.random.default_rng(seed).integers(16,size=(10000,16))
    draws = means[ix].mean(1)
    indices = [methods.index(m) for m in controls]
    ratios = draws[:,-1]/draws[:,indices].min(1)
    lo,hi = np.quantile(ratios,[.025,.975])
    status = 'PASS' if hi<=gate else 'FAIL' if lo>gate else 'UNCERTAIN'
    strata = {}
    for d in (14,18):
        for b in counts:
            mask = (keys[:,1]==d)&(keys[:,3]==b)
            assert mask.sum()==128
            strata[f'{d}_{b}'] = dict(zip(methods,a[mask].mean(0)))
    choices = np.asarray([r[2] for r in records])
    return dict(status=status,ratio=a[:,-1].mean()/a[:,indices].mean(0).min(),ci=[lo,hi],
                mean_us=dict(zip(methods,a.mean(0))),median_us=dict(zip(methods,np.median(a,0))),
                range_us=dict(zip(methods,[[min(x),max(x)] for x in a.T])),
                strata=strata,case_min_us=a[:,:3].min(1).mean(),
                changed_vs_last={m:int(sum(choices[:,i]!=choices[:,-1]))
                                 for i,m in enumerate(methods[3:-1])})


if __name__=='__main__':
    root = Path(sys.argv[1])
    if '--check' in sys.argv:
        records = replay(root,dict,stream,execute,choose,arms)
        result = analyze(records,arms,807,range(0,9,2),['count'],.95)
        with (root/'summary.json').open('x') as f:
            print(json.dumps(result,indent=2),file=f)
    else:
        measure(root,dict,stream,execute,arms,807)
