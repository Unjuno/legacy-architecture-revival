"""Choose an exact constructor once per fresh batch from an offline profile."""
from statistics import median
from itertools import product
import numpy as np
from r777 import (Path, sys, json, now, prepare, setup, solve, compile_panel,
                  prior, signature, sample, Random, static_ns)
from r753 import keys

methods = ('rare','one','indexed','compact')
routes = ('horizon','mix','learned')


def features(ids):
    triples = [keys[i] for i in ids]
    counts = [len(set(t)) for t in triples]
    return [1,len(ids)==10,counts.count(1),counts.count(2),len(set().union(*triples))]


def train():
    start = now()
    meta = json.loads(Path('results/r777/setup.json').read_text())
    rows = list(map(json.loads,Path('results/r777/runs.jsonl').read_text().splitlines()))
    fixed = np.array([median(meta['times'][m]) for m in methods])
    y = np.array([[median(map(sum,r['rows'][m]['ns'])) for m in methods] for r in rows])
    parsed = now()
    pooled = y.mean(0)
    first = now()
    sizes = np.array([len(r['ids']) for r in rows])
    means = np.array([y[sizes==s].mean(0) for s in (8,10)])
    second = now()
    x = np.array([features(r['ids']) for r in rows])
    weights = np.linalg.lstsq(x,y,rcond=None)[0]
    end = now()
    profile_ns = sum(sum(sum(pair) for pair in r['rows'][m]['ns']) for r in rows for m in methods)
    stats = dict(parse_ns=parsed-start,fit_ns=[first-parsed,second-first,end-second],
                 inherited_calls_ns=profile_ns,weights=weights.tolist(),means=means.tolist(),
                 fixed=fixed.tolist(),pooled=pooled.tolist())
    return (fixed,pooled,means,weights),stats


def choose(batch,route,model):
    fixed,pooled,means,weights = model
    if route=='horizon':
        scores = pooled*len(batch)
    elif route=='mix':
        n = sum(len(ids)==10 for ids in batch)
        scores = means[1]*n+means[0]*(len(batch)-n)
    else:
        x = np.array([features(ids) for ids in batch])
        scores = np.maximum(x@weights,0).sum(0)
    return methods[int(np.argmin(scores+fixed))]


def build(batch,method,support):
    start = now()
    suffix = setup(method,support)
    built = now()
    panels = []
    for ids in batch:
        panel = solve(ids,support,True,suffix=suffix)
        table = compile_panel(ids,panel)
        assert (panel is None)==(table is None)
        panels.append(panel)
    return panels,[built-start,now()-built]


def workloads():
    seen = prior()
    for line in Path('results/r777/runs.jsonl').read_text().splitlines():
        seen.add(signature(json.loads(line)['ids']))
    assert len(seen)==17436
    cells = list(product((16,112,320),(0,1,2),range(7801,7807)))
    Random(780).shuffle(cells)
    for n,mix,seed in cells:
        rng = Random(seed*10000+10*n+mix)
        count = n*mix//2
        batch = sample(rng,8,n-count,seen)+sample(rng,10,count,seen)
        rng.shuffle(batch)
        yield seed,mix,batch,rng


def run(root, source=workloads, selectors=routes, compile_rule=None):
    model,stats = train()
    if compile_rule:
        rule = compile_rule(model,stats)
    with (root/'fit.json').open('x') as f:
        print(json.dumps(stats),file=f)
    with (root/'runs.jsonl').open('x') as f:
        for seed,mix,batch,rng in source():
            choices,panels = {},{}
            times = {m:[] for m in methods+selectors}
            shared = []
            for _ in range(5):
                start = now()
                support = prepare()
                shared.append(now()-start+static_ns)
                for r in rng.sample(selectors,len(selectors)):
                    start = now()
                    m = rule(len(batch)) if r=='compiled' else choose(batch,r,model)
                    times[r].append(now()-start)
                    assert choices.setdefault(r,m)==m
                for m in rng.sample(methods,len(methods)):
                    out,dt = build(batch,m,support)
                    times[m].append(dt)
                    assert panels.setdefault(m,out)==out
                del support
            row = dict(seed=seed,mix=mix,batch=batch,choices=choices,panels=panels,
                       times_ns=times,common_ns=shared,static_ns=static_ns)
            print(json.dumps(row),file=f,flush=True)


if __name__=='__main__':
    run(Path(sys.argv[1]))
