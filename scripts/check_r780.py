"""Independent feasibility checks and paired workload bootstrap."""
from itertools import combinations
from collections import Counter
from check_r755 import hits,keys
from r780 import (workloads, median, np, Path, sys, json, methods, routes,
                  choose, train)


def feasibility(ids):
    # Enumerate unique probe signatures. A four-probe solution is two
    # two-column unions together covering the complete key-pair set.
    signatures = {tuple(keys[i] in h for i in ids) for h in hits}
    pairs = list(combinations(range(len(ids)),2))
    cols = {sum((s[i]!=s[j])<<k for k,(i,j) in enumerate(pairs)) for s in signatures}
    unions = list({a|b for a in cols for b in cols})
    all_bits = (1<<len(unions))-1
    coverage = [sum(((u>>j)&1)<<k for k,u in enumerate(unions)) for j in range(len(pairs))]
    for u in unions:
        other = all_bits
        for j,mask in enumerate(coverage):
            if not u>>j&1:
                other &= mask
                if not other:
                    break
        if other:
            return True
    return False


def check(rows,source=workloads):
    model,_ = train()
    valid = Counter()
    for r,(seed,mix,batch,_) in zip(rows,source(),strict=True):
        assert (r['seed'],r['mix'],r['batch'])==(seed,mix,batch)
        for route in routes:
            assert choose(batch,route,model)==r['choices'][route]
        for j,ids in enumerate(batch):
            ok = feasibility(ids)
            valid[len(ids),ok] += 1
            for m in methods:
                p = r['panels'][m][j]
                assert (p is not None)==ok
                if ok:
                    assert len(p)==len(set(p))==4 and all(0<=i<126 for i in p)
                    assert len({tuple(keys[k] in hits[i] for i in p) for k in ids})==len(ids)
    return {str(k):v for k,v in valid.items()}


def cost(r,selectors=routes):
    common = median(r['common_ns'])
    t = r['times_ns']
    scores = {m:common+median(map(sum,t[m])) for m in methods}
    scores['oracle'] = min(scores.values())
    for route in selectors:
        scores[route] = scores[r['choices'][route]]+median(t[route])
    return scores


def analyze(rows):
    rows = sorted(rows,key=lambda r:(len(r['batch']),r['mix'],r['seed']))
    assert len(rows)==54
    scores = [cost(r) for r in rows]
    times = {m:np.array([s[m] for s in scores])/1e6 for m in scores[0]}
    routing = {m:dict(Counter(r['choices'][m] for r in rows)) for m in routes}
    overhead = {m:sum(median(r['times_ns'][m]) for r in rows)/1e6 for m in routes}
    rng = np.random.default_rng(780)
    ix = rng.integers(6,size=(10000,9,6))+np.arange(9)[None,:,None]*6
    stats = {}
    base = times['horizon']
    for m,t in times.items():
        lo,hi = np.quantile(t[ix].sum((1,2))/base[ix].sum((1,2)),[.025,.975])
        stats[m] = dict(total_ms=t.sum(),range_ms=[t.min(),t.max()],median_ms=np.median(t),
                        ratio=t.sum()/base.sum(),ci=[lo,hi],cell_ms=t.reshape(9,6).mean(1).tolist())
    lo,hi = stats['learned']['ci']
    return dict(stats=stats,routing=routing,overhead_ms=overhead,
                status='PASS' if hi<=.95 else 'FAIL' if lo>.95 else 'UNCERTAIN')


if __name__=='__main__':
    root = Path(sys.argv[1])
    data = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    report = analyze(data)
    report['cases'] = check(data)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(report,indent=2),file=f)
    print(report['status'],report['cases'])
