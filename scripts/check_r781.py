"""Paired estimates within the four predeclared disagreement bands."""
from check_r780 import check, cost, median, np, Path, json, sys
from r781 import boundary, routes, compile_rule
from r780 import train


def analyze(rows,fit):
    rows = sorted(rows,key=lambda r:(len(r['batch']),r['seed']))
    assert len(rows)==40
    lookup = compile_rule(train()[0],{})
    for r in rows:
        c = r['choices']
        assert lookup(len(r['batch']))==c['compiled']==c['horizon']!=c['mix']
    scores = [cost(r,routes+('compiled',)) for r in rows]
    times = {m:np.array([s[m] for s in scores])/1e6 for m in scores[0]}
    overhead = {m:sum(median(r['times_ns'][m]) for r in rows)/1e6 for m in routes+('compiled',)}
    rng = np.random.default_rng(781)
    ix = rng.integers(10,size=(10000,4,10))+np.arange(4)[None,:,None]*10
    stats = {}
    base = times['horizon']
    for m,t in times.items():
        lo,hi = np.quantile(t[ix].sum((1,2))/base[ix].sum((1,2)),[.025,.975])
        stats[m] = dict(total_ms=t.sum(),range_ms=[t.min(),t.max()],median_ms=np.median(t),
                        ratio=t.sum()/base.sum(),ci=[lo,hi],cell_ms=t.reshape(4,10).mean(1).tolist())
    lo,hi = stats['mix']['ci']
    saved = (base-times['compiled']).mean()
    return dict(stats=stats,overhead_ms=overhead,
                learned_matches_mix=sum(r['choices']['learned']==r['choices']['mix'] for r in rows),
                compile_batches=int(np.ceil(fit['compile_ns']/1e6/saved)) if saved>0 else None,
                status='PASS' if hi<=.99 else 'FAIL' if lo>.99 else 'UNCERTAIN')


if __name__=='__main__':
    root = Path(sys.argv[1])
    data = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    report = analyze(data,json.loads((root/'fit.json').read_text()))
    report['cases'] = check(data,boundary)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(report,indent=2),file=f)
    print(report['status'],report['cases'])
