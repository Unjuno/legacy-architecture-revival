"""Transfer calibrated mixed-origin timing data into invariant dispatch tables."""
from r809 import (Path,sys,json,now,np,median,workloads,measure,run,prior,builders,
                  fixed,sizes,build,interpolate)
from r806 import choose as symmetric

arms = (*fixed,'sum','single','average',*builders)
tasks = [(d,n,b) for d in (14,18) for n in (3,6) for b in (1,n-1)]


def stream(first=81001,vertices=32):
    pools = {}
    for (seed,d,n,h,t),g,o,q in workloads(first,vertices):
        if n!=8:
            continue
        if not h:
            pools[t] = o,q
            continue
        low,queries = pools[t]
        assert q==queries
        for count in (3,6):
            for b in (1,count-1):
                ids = list(range(count))
                if seed%2:
                    ids.reverse()
                starts = {i:o[i] if i<b else low[i] for i in ids}
                yield (seed,d,count,b,t),g,starts,q


def linear(costs,d,n,f):
    left = 0 if f<.5 else .5
    w = (f-left)*2
    return (1-w)*interpolate(costs,d,n,left)+w*interpolate(costs,d,n,left+.5)


def fit(log=None):
    start = now()
    data = Path(__file__).resolve().parents[1]/'results'
    costs = {}
    for study,fractions in [('r804',(0,1)),('r806',(.5,))]:
        rows = list(map(json.loads,(data/study/'runs.jsonl').read_text().splitlines()))
        for d in (14,18):
            for n in (2,8):
                for f in fractions:
                    group = [r for r in rows if r['key'][1:3]==[d,n]
                             and (f==.5 or r['key'][3]==f)]
                    assert len(group)==(64 if f==.5 else 32)
                    costs[d,n,f] = np.mean([[[median(r[str(k)][m]) for m in fixed]
                                              for k in sizes] for r in group],axis=0)
    inputs = [(d,n,b/n) for d,n,b in tasks]
    return build(costs,tasks,inputs,linear,now()-start,log)


def choose(m,g,o,q,table):
    if m=='average':
        return 'cold_r' if sum(len(g[u]) for u in o.values())>16*len(o) else 'selected'
    if m=='single':
        return prior(m,g,o,q,table)
    if m=='sum':
        return symmetric(m,g,o,q,table)
    key = (round(sum(map(len,g.values()))/len(g)),len(o),sum(len(g[u])>16 for u in o.values()))
    return table[key][builders.index(m)][sizes.index(len(q))]


def execute(m,g,o,q,table):
    if m not in fixed:
        m = choose(m,g,o,q,table)
    return run(m,g,o,q,table)


if __name__=='__main__':
    root = Path(sys.argv[1])
    log = []
    measure(root,lambda:fit(log),stream,execute,arms,810)
    with (root/'construction.json').open('x') as f:
        print(json.dumps(log,indent=2),file=f)
