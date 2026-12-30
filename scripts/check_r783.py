"""Cluster calibration profiles, not the tasks within deployments."""
from check_r780 import feasibility, keys, hits, median
from r783 import Path, sys, json, np, methods, workloads, routes, fit, choose


def check_panel(ids,panels):
    ok = feasibility(ids)
    for m in methods:
        panel = panels[m]
        assert (panel is not None)==ok
        if ok:
            assert len(set(panel))==len(panel)==4 and all(0<=i<126 for i in panel)
            assert len({tuple(keys[k] in hits[i] for i in panel) for k in ids})==len(ids)
    return int(ok)


def check(rows):
    calibration = test = 0
    for row,(seed,training,batches) in zip(rows,workloads(),strict=True):
        assert seed==row['seed']
        profile = row['profile']
        for r,(ids,_) in zip(profile['records'],training,strict=True):
            assert ids==r['ids']
            calibration += check_panel(ids,r['panels'])
        for t,batch in zip(row['tests'],batches,strict=True):
            assert batch==t['batch']
            for j,ids in enumerate(batch):
                test += check_panel(ids,{m:t['panels'][m][j] for m in methods})
            for n in (8,64):
                for route in routes:
                    model = fit(profile['records'][:n],profile['setup_ns'],route)
                    assert choose(batch,route,model)==t['choices'][route+str(n)]
    return dict(calibration=calibration,test=test)


def score(row):
    profile = row['profile']
    warm = {m:[] for m in (*methods,*profile['fit_ns'],'oracle')}
    cost = {m:0 for m in warm}
    for n in (8,64):
        prep = sum(profile['setup_ns'].values())+sum(
            r['sampling']+sum(r['times'].values()) for r in profile['records'][:n])
        for r in routes:
            cost[r+str(n)] = prep+profile['fit_ns'][r+str(n)]
    for t in row['tests']:
        common = median(t['common_ns'])
        for m in methods:
            warm[m].append(common+median(map(sum,t['times_ns'][m])))
        warm['oracle'].append(min(warm[m][-1] for m in methods))
        for k,m in t['choices'].items():
            warm[k].append(warm[m][-1]+median(t['times_ns'][k]))
    return warm,cost


def analyze(rows):
    assert len(rows)==12
    data = [score(row) for row in rows]
    rng = np.random.default_rng(783)
    ix = (rng.integers(4,size=(10000,3,4))*3+np.arange(3)[None,:,None]).reshape(10000,12)
    base = np.array([np.mean(w['compact']) for w,c in data])/1e6
    stats = {}
    for m in data[0][0]:
        warm = np.array([np.mean(w[m]) for w,c in data])/1e6
        prep = np.array([c[m] for w,c in data])/1e6
        cold = warm+prep
        lo,hi = np.quantile(cold[ix].sum(1)/base[ix].sum(1),[.025,.975])
        diff = base.mean()-warm.mean()
        stats[m] = dict(offline_ms=prep.mean(),warm_ms=warm.mean(),
                        cold_range=[cold.min(),cold.max()],cold_median=np.median(cold),
                        ratio=cold.mean()/base.mean(),ci=[lo,hi],
                        projected_ms={n:warm.mean()+prep.mean()/n for n in (1,3,10,100,1000)},
                        amortize_vs_compact=int(np.ceil(prep.mean()/diff)) if diff>0 and prep.mean()>0 else None)
    lo,hi = stats['horizon8']['ci']
    return dict(stats=stats,status='PASS' if hi<=.95 else 'FAIL' if lo>.95 else 'UNCERTAIN')


if __name__=='__main__':
    root = Path(sys.argv[1])
    rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    result = analyze(rows)
    result['feasible'] = check(rows)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
    print(result['status'],result['feasible'])
