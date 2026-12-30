"""No archived timing labels enter these decisions."""
from r780 import (methods,routes,features,choose,build,np,Random,now,
                  prepare,setup,solve,compile_panel,signature,static_ns,Path,sys,json)
from r781 import prior


def history():
    seen = prior()
    for study in (777,780,781):
        for line in Path(f'results/r{study}/runs.jsonl').read_text().splitlines():
            r = json.loads(line)
            for ids in ([r['ids']] if study==777 else r['batch']):
                seen.add(signature(ids))
    assert len(seen)==29840
    return seen


def fresh(rng,size,seen):
    elapsed = 0
    while True:
        start = now()
        ids = sorted(rng.sample(range(35),size))
        elapsed += now()-start
        key = signature(ids)
        if key not in seen:
            seen.add(key)
            return ids,elapsed


def workloads():
    seen = history()
    for seed in range(7831,7843):
        rng = Random(seed)
        training = [fresh(rng,8+2*(i%2),seen) for i in range(64)]
        batches = []
        for j,n in enumerate((16,112,320)):
            half = (seed-7831+j)%3
            ids = [fresh(rng,10 if i<n*half//2 else 8,seen)[0] for i in range(n)]
            rng.shuffle(ids)
            batches.append(ids)
        rng.shuffle(batches)
        yield seed,training,batches


def fit(records,setup_ns,route):
    fixed = np.array([setup_ns[m] for m in methods])
    y = np.array([[r['times'][m] for m in methods] for r in records])
    if route=='horizon':
        return fixed,y.mean(0),None,None
    if route=='mix':
        return fixed,None,np.array([y[::2].mean(0),y[1::2].mean(0)]),None
    x = np.array([features(r['ids']) for r in records])
    return fixed,None,None,np.linalg.lstsq(x,y,rcond=None)[0]


def calibrate(training,support,rng):
    suffix,setup_ns = {},{}
    for m in rng.sample(methods,len(methods)):
        start = now()
        suffix[m] = setup(m,support)
        setup_ns[m] = now()-start
    records = []
    for ids,sampling in training:
        times,panels = {},{}
        for m in rng.sample(methods,len(methods)):
            start = now()
            panel = solve(ids,support,True,suffix=suffix[m])
            table = compile_panel(ids,panel)
            times[m] = now()-start
            assert (panel is None)==(table is None)
            panels[m] = panel
        records.append(dict(ids=ids,sampling=sampling,times=times,panels=panels))
    models,fit_ns = {},{}
    for n in (8,64):
        for route in routes:
            key = route+str(n)
            start = now()
            model = fit(records[:n],setup_ns,route)
            fit_ns[key] = now()-start
            models[key] = (route,model)
    return models,dict(setup_ns=setup_ns,records=records,fit_ns=fit_ns)


def run(path):
    with path.open('x') as f:
        for seed,training,batches in workloads():
            rng = Random(seed+100000)
            models,profile = calibrate(training,prepare(),rng)
            tests = []
            for batch in batches:
                choices,panels = {},{}
                times = {m:[] for m in (*methods,*models)}
                shared = []
                for _ in range(5):
                    start = now()
                    support = prepare()
                    shared.append(static_ns+now()-start)
                    for k in rng.sample(list(models),len(models)):
                        route,model = models[k]
                        start = now()
                        method = choose(batch,route,model)
                        times[k].append(now()-start)
                        assert choices.setdefault(k,method)==method
                    for m in rng.sample(methods,len(methods)):
                        answers,dt = build(batch,m,support)
                        times[m].append(dt)
                        assert panels.setdefault(m,answers)==answers
                    del support
                tests.append(dict(batch=batch,choices=choices,panels=panels,times_ns=times,
                                  common_ns=shared))
            print(json.dumps(dict(seed=seed,static_ns=static_ns,profile=profile,tests=tests)),
                  file=f,flush=True)


if __name__=='__main__':
    run(Path(sys.argv[1]))
