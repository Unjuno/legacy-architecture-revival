"""Matched acquisition via the labeled interface; isolate output semantics."""
import gc
import pickle
import tracemalloc
from r792 import (Path,sys,json,random,now,compile_table,compile_projection,events,
                  known,timed,fixture,tape,collect,facts,make_sensor)
from r787 import acquire, bags

arms = ['dictionaries','direct','full']


def counterexample():
    original = known()
    renamed = tuple((a,b,tuple('changed '+v for v in labels)) for a,b,labels in original)
    x,y = make_sensor(original),make_sensor(renamed)
    assert all(x(facts(b))==y(facts(b)) for b in bags[5])
    demo = facts(list(range(5))*2)
    first,second = compile_table(original)(demo),compile_table(renamed)(demo)
    assert events(first)==events(second) and first!=second
    return dict(original=original,renamed=renamed,equal_bits=126,different_rows=len(first))


def run_one(inputs,arm):
    def builder():
        nonlocal build
        t = now()
        fn = (compile_projection if arm=='direct' else compile_table)(acquire())
        build = now()-t
        return fn
    build = 0
    t = now()
    out,_ = timed(inputs,'early',builder)
    result = [events(r) if arm=='dictionaries' else r for _,r in out]
    return result,dict(total=now()-t,build=build,calls=1)


def run(root):
    with (root/'counterexample.json').open('x') as f:
        print(json.dumps(counterexample()),file=f)
    with (root/'runs.jsonl').open('x') as f:
        for seed in range(79301,79317):
            rng = random.Random(seed)
            for kind in rng.sample(['copies','dense'],2):
                inputs = fixture(seed,0,3) if kind=='copies' else tape(seed,0,64,32)
                full = [r for _,r in collect(inputs,'stock')[0]]
                target = [events(r) for r in full]
                row = dict(seed=seed,kind=kind,orders=[],counts=list(map(len,target)),memory={})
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
                            out,stats = run_one(inputs,arm)
                        finally:
                            gc.enable()
                        if rep==5:
                            peak = tracemalloc.get_traced_memory()[1]
                            tracemalloc.stop()
                            row['memory'][arm] = [peak,len(pickle.dumps(out,protocol=5))]
                        else:
                            row.setdefault(arm,[]).append(stats)
                        assert out==(full if arm=='full' else target)
                        del out
                print(json.dumps(row),file=f,flush=True)


if __name__=='__main__':
    run(Path(sys.argv[1]))
