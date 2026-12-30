"""Measure lossless full-output alternatives, including legacy conversion."""
from r794 import (gc,tracemalloc,Path,sys,json,random,now,acquire,compile_table,
                  timed,fixture,tape,collect,FIELDS)
from experiments.faustus_minimal.collision_stream import compile_records,dictionaries

arms = ('original','nested','flat','convert')


def measure(inputs,arm):
    build = 0
    def construct():
        nonlocal build
        t = now()
        table = acquire()
        fn = compile_table(table) if arm=='original' else compile_records(table,nested=arm!='flat')
        build = now()-t
        if arm=='convert':
            return lambda accepted: dictionaries(fn(accepted))
        return fn
    start = now()
    outputs,phases = timed(inputs,'early',construct)
    result = [rows for _,rows in outputs]
    end = now()
    return result,dict(total=end-start,build=build,calls=1,phases=phases)


def validate(out,arm,expected):
    if arm=='nested':
        assert all(type(a) is tuple and type(b) is tuple and
                   type(a[2]) is tuple and type(b[2]) is tuple
                   for rows in out for _,a,b,_ in rows)
        out = [dictionaries(rows) for rows in out]
    elif arm=='flat':
        out = [[dict(zip(FIELDS,t,strict=True)) for t in rows] for rows in out]
    assert out==expected


def run(root):
    with (root/'runs.jsonl').open('x') as f:
        for seed in range(79501,79517):
            rng = random.Random(seed)
            for kind in rng.sample(['copies','dense'],2):
                inputs = fixture(seed,0,3) if kind=='copies' else tape(seed,0,64,32)
                target = [out for _,out in collect(inputs,'stock')[0]]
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
                        validate(result,arm,target)
                        del result
                print(json.dumps(row),file=f,flush=True)


if __name__=='__main__':
    run(Path(sys.argv[1]))
