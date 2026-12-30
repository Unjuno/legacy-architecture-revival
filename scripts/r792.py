"""Cross two teacher implementations with two unlabeled executors."""
import gc
from r789 import (Path, sys, json, random, now, known, propose_collisions, events,
                  distinct, design, facts, recover, SHAPES, PAIRS, compile_table,
                  timed, fixture, tape, collect)
from experiments.faustus_minimal.collision_sensor import make_sensor, compile_projection

arms = ['original','sensor','projection','both']


def parity():
    project = compile_projection(known())
    rng = random.Random(792)
    for _ in range(1000):
        accepted = {c:[(rng.randrange(5),rng.choice(SHAPES),(i,))
                       for i in range(rng.randrange(24))] for c in range(3)}
        assert project(accepted)==events(propose_collisions(accepted))


def measure(inputs,arm,flip):
    direct = arm in ('sensor','both')
    projected = arm in ('projection','both')
    calls = 0
    build = 0

    def builder():
        nonlocal build
        start = now()
        sensor = (make_sensor(known()) if direct else
                  lambda accepted: distinct(propose_collisions(accepted))>=5)

        def read(i):
            nonlocal calls
            bit = sensor(facts(design[i]))
            calls += 1
            return bit ^ (calls-1==flip)
        mask = recover(read)
        table = tuple((SHAPES[a],SHAPES[b],('event',)) for i,(a,b) in enumerate(PAIRS)
                      if mask>>i&1)
        executor = (compile_projection if projected else compile_table)(table)
        build = now()-start
        return executor

    start = now()
    rows,phases = timed(inputs,'early',builder)
    mid = now()
    result = [out if projected else events(out) for _,out in rows]
    end = now()
    assert calls==31
    return result,dict(calls=calls,build=build,total=end-start,projection=end-mid,phases=phases)


def run(root):
    parity()
    with (root/'runs.jsonl').open('x') as f:
        for seed in range(79201,79217):
            rng = random.Random(seed)
            flip = rng.randrange(30)
            for kind in rng.sample(['dense','copies'],2):
                inputs = fixture(seed,0,3) if kind=='copies' else tape(seed,0,64,32)
                target = [events(out) for _,out in collect(inputs,'stock')[0]]
                row = dict(seed=seed,kind=kind,flip=flip,counts=list(map(len,target)),orders=[])
                gc.collect()
                for _ in range(5):
                    order = rng.sample(arms,len(arms))
                    row['orders'].append(order)
                    for arm in order:
                        gc.disable()
                        try:
                            outputs,t = measure(inputs,arm,flip)
                        finally:
                            gc.enable()
                        assert outputs==target
                        row.setdefault(arm,[]).append(t)
                        del outputs
                print(json.dumps(row),file=f,flush=True)


if __name__=='__main__':
    run(Path(sys.argv[1]))
