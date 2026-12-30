"""Full-fidelity streaming controls for projected collision output."""
from r793 import (Path,sys,json,random,now,gc,tracemalloc,acquire,compile_table,
                  compile_projection,events,fixture,tape,timed,collect)
from experiments.faustus_minimal.collision_stream import compile_stream,project_stream,FIELDS

arms = ('stream','retained','batch','tuple','direct')


def builder(table,arm):
    if arm=='batch':
        fn = compile_table(table)
        return lambda a: events(fn(a))
    if arm=='retained':
        return compile_table(table)
    if arm=='direct':
        return compile_projection(table)
    if arm not in ('stream','tuple'):
        raise ValueError(arm)
    return project_stream(table,tuples=arm=='tuple')


def measure(inputs,arm):
    build = 0
    def construct():
        nonlocal build
        t = now()
        fn = builder(acquire(),arm)
        build = now()-t
        return fn
    start = now()
    outputs,phases = timed(inputs,'early',construct)
    result = [events(r) if arm=='retained' else r for _,r in outputs]
    end = now()
    return result,dict(total=end-start,build=build,calls=1,phases=phases)


def reference(inputs):
    as_dict = compile_stream(acquire())
    as_tuple = compile_stream(acquire(),tuples=True)
    target = []
    for items,expected in collect(inputs,'stock')[0]:
        accepted = dict(items)
        assert list(as_dict(accepted))==expected
        assert [dict(zip(FIELDS,r,strict=True)) for r in as_tuple(accepted)]==expected
        target.append(events(expected))
    return target


def run(root):
    with (root/'runs.jsonl').open('x') as f:
        for seed in range(79401,79417):
            rng = random.Random(seed)
            for kind in rng.sample(['copies','dense'],2):
                inputs = fixture(seed,0,3) if kind=='copies' else tape(seed,0,64,32)
                target = reference(inputs)
                row = dict(seed=seed,kind=kind,orders=[],counts=list(map(len,target)),peak={})
                gc.collect()
                for rep in range(6):
                    order = rng.sample(arms,len(arms))
                    if rep<5:
                        row['orders'].append(order)
                    for arm in order:
                        if rep==5:
                            gc.collect()
                            tracemalloc.start()
                        gc.disable()
                        try:
                            result,t = measure(inputs,arm)
                        finally:
                            gc.enable()
                        if rep==5:
                            row['peak'][arm] = tracemalloc.get_traced_memory()[1]
                            tracemalloc.stop()
                        else:
                            row.setdefault(arm,[]).append(t)
                        assert result==target
                        del result
                print(json.dumps(row),file=f,flush=True)


if __name__=='__main__':
    run(Path(sys.argv[1]))
