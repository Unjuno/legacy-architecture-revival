"""Hold marker assignments fixed while swapping insertion order."""
from r805 import (Path,sys,workloads,measure,fixed,run,json,replay,np,
                  choose as prior)


arms = (*fixed,'hand','sum','single')


def stream():
    pools = {}
    for (seed,d,n,h,t),g,o,q in workloads(80601):
        if not h:
            pools[t,n] = list(o.values())[:n//2],q
            continue
        low,queries = pools[t,n]
        assert queries==q
        pairs = list(enumerate(low+list(o.values())[:n//2]))
        for high_first in (0,1):
            order = pairs[n//2:]+pairs[:n//2] if high_first else pairs
            yield (seed,d,n,high_first,t),g,dict(order),q


def choose(m,g,o,q,table):
    if m=='sum':
        return 'cold_r' if sum(len(g[x]) for x in o.values())>64 else 'selected'
    return prior(m,g,o,q,table)


def execute(m,g,o,q,table):
    if m not in fixed:
        m = choose(m,g,o,q,table)
    return run(m,g,o,q,table)


def check(root):
    rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    for low,high in zip(rows[::2],rows[1::2],strict=True):
        assert low['expected']==high['expected'] and low['origins']==high['origins']
        assert next(iter(low['origins']))=='0'
        assert next(iter(high['origins']))==str(high['key'][2]//2)
    records = replay(root,dict,stream,execute,choose,arms)
    assert len(records)==1024
    ix = np.random.default_rng(806).integers(16,size=(10000,16))
    report = {}
    for i,m in enumerate(arms):
        a = np.array([[r[1][i] for r in records if r[0][3]==h] for h in (0,1)])
        times = a.reshape(2,16,32).mean(2)
        draws = times[:,ix].mean(2)
        means = times.mean(1)
        lo,hi = np.quantile(draws.max(0)/draws.min(0),[.025,.975])
        report[m] = dict(mean_us=means.tolist(),median_us=np.median(a,1).tolist(),
            range_us=[[min(x),max(x)] for x in a],ratio=max(means)/min(means),ci=[lo,hi])
    lo,hi = report['single']['ci']
    report['status'] = 'PASS' if hi<=1.05 else 'FAIL' if lo>1.05 else 'UNCERTAIN'
    with (root/'summary.json').open('x') as f:
        print(json.dumps(report,indent=2),file=f)


if __name__=='__main__':
    root = Path(sys.argv[1])
    if '--check' in sys.argv:
        check(root)
    else:
        measure(root,dict,stream,execute,arms,806)
