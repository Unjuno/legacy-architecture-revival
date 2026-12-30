"""End-to-end synthetic graph execution with restricted teacher interfaces."""
import random
from time import perf_counter_ns as now
from r787 import (Path,sys,json,fixture,tape,collect,compile_rules,acquire,known,compile_table,
                  propose_collisions,events,distinct,design,PAIRS,SHAPES,facts)
from r788 import recover
from r594 import timed

arms = ['fixed','adaptive','isolated','single','labeled','supplied']


def measure(inputs,arm,flip):
    calls = 0
    acquisition = 0

    def builder():
        nonlocal calls,acquisition
        start = now()
        if arm=='labeled':
            program = compile_table(acquire())
            calls = 1
        elif arm=='supplied':
            program = compile_table(tuple((a,b,('event',)) for a,b,_ in known()))
        else:
            def read(i):
                nonlocal calls
                if arm=='isolated':
                    bit = bool(propose_collisions(facts(PAIRS[i])))
                else:
                    bit = distinct(propose_collisions(facts(design[i])))>=5
                error = arm!='single' and calls==flip
                calls += 1
                return bit ^ error
            mask = recover(read,int(arm!='single'),arm!='fixed')
            program = compile_rules([i for i in range(15) if mask>>i&1])
        acquisition = now()-start
        return program

    start = now()
    rows,phases = timed(inputs,'early',builder)
    mid = now()
    result = [events(out) for _,out in rows]
    end = now()
    return result,dict(calls=calls,build=acquisition,total=end-start,projection=end-mid,phases=phases)


def run(root):
    with (root/'runs.jsonl').open('x') as f:
        for seed in range(78901,78913):
            rng = random.Random(seed)
            flip = rng.randrange(30)
            for kind in rng.sample(['copies','dense'],2):
                inputs = fixture(seed,0,3) if kind=='copies' else tape(seed,0,64,32)
                target = [events(out) for _,out in collect(inputs,'stock')[0]]
                row = dict(seed=seed,kind=kind,flip=flip,counts=list(map(len,target)),orders=[])
                for _ in range(3):
                    order = rng.sample(arms,len(arms))
                    row['orders'].append(order)
                    for arm in order:
                        predicted,stats = measure(inputs,arm,flip)
                        assert predicted==target
                        row.setdefault(arm,[]).append(stats)
                print(json.dumps(row),file=f,flush=True)


if __name__=='__main__':
    run(Path(sys.argv[1]))
