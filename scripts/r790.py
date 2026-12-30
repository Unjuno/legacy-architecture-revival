"""Paired graph horizon timings with cyclic collection outside measured calls."""
import gc
import random
from r789 import Path, sys, json, fixture, tape, events, collect, measure


def run(root):
    with (root/'runs.jsonl').open('x') as f:
        for seed in range(79001,79017):
            rng = random.Random(seed)
            flip = rng.randrange(30)
            for kind in rng.sample(['copies','dense'],2):
                edges,batches,changes = fixture(seed,0,3) if kind=='copies' else tape(seed,0,64,32)
                for n in rng.sample([1,16],2):
                    inputs = edges,batches[:n],changes[:n]
                    expected = [events(out) for _,out in collect(inputs,'stock')[0]]
                    row = dict(seed=seed,kind=kind,n=n,flip=flip,orders=[],counts=list(map(len,expected)))
                    gc.collect()
                    for _ in range(5):
                        order = rng.sample(['adaptive','fixed'],2)
                        row['orders'].append(order)
                        for arm in order:
                            gc.disable()
                            try:
                                result,t = measure(inputs,arm,flip)
                            finally:
                                gc.enable()
                            assert result==expected
                            row.setdefault(arm,[]).append(t)
                            del result
                    print(json.dumps(row),file=f,flush=True)


if __name__=='__main__':
    run(Path(sys.argv[1]))
