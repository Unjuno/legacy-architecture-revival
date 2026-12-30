"""Cumulative build, query, replace and retire timings in nanoseconds."""
from r837 import witness
from r835 import (case,stage,Snapshot,table,compile_sources,clock,random,
                  gc,Path,sys,json)

arms = ('lazy','full','cow')


def stream(seed,i):
    g,o,q,first = witness(seed,i)
    edits = case(seed,i)[3]
    toggles = (first[0],(384,0,g[384][0]))
    return g,o,q,[[toggles[j%2]]+edits[j*31:(j+1)*31] for j in range(16)]


def replace(g,edits):
    h = g.copy()
    for u,j,edge in edits:
        if h[u] is g[u]:
            h[u] = g[u].copy()
        h[u][j] = edge
    return h


def session(g,o,q,batches,arm):
    answers,times = [],[]
    lazy = arm=='lazy'
    start = clock()
    plan = compile_sources(g,table,lazy=True) if lazy else Snapshot(g,table)
    answers.append((plan if lazy else plan.run)(o,q))
    times.append(clock()-start)
    for edits in batches:
        if arm=='cow':
            h,delta = stage(g,edits)
            plan = plan.patch(delta)
            del delta
        else:
            h = replace(g,edits)
            plan = compile_sources(h,table,lazy=True) if lazy else Snapshot(h,table)
        g = h
        del h
        answers.append((plan if lazy else plan.run)(o,q))
        times.append(clock()-start)
    del plan,g
    times.append(clock()-start)
    return answers,times


def run(seed,i):
    inputs = stream(seed,i)
    rng = random.Random(seed*100+i)
    passes = []
    answers = {}
    for _ in range(5):
        samples = {}
        for arm in rng.sample(arms,len(arms)):
            a,samples[arm] = session(*inputs,arm)
            assert answers.setdefault(arm,a)==a
        passes.append(samples)
    return dict(seed=seed,i=i,ns=passes,answers=answers)


if __name__=='__main__':
    gc.disable()
    with (Path(sys.argv[1])/'runs.jsonl').open('x') as f:
        for seed in range(83801,83817):
            for i in range(3):
                print(json.dumps(run(seed,i)),file=f,flush=True)
