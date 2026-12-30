"""Generate independent panels before scoring each block."""
import json
import random
from time import perf_counter_ns as clock
from r202 import cell


def reversed_sample(targets,seed,out,include_panel=False):
    rng = random.Random(seed+700000000)
    start = clock()
    accepted = []
    with (out/f'{seed}.proposals').open('x') as f:
        for t,a in targets:
            j = cell(list(t)+[a])
            keep = rng.random() < (9,3,3,1)[j]/9
            print(json.dumps([t,a,keep]),file=f)
            if keep:
                accepted.append((t,a))
                if len(accepted)==64:
                    panel = dict(gold=accepted.copy(),generation_ns=clock()-start)
                    (out/f'{seed}.panel').write_text(json.dumps(panel))
                if len(accepted)==320:
                    return iter(accepted if include_panel else accepted[64:])
    raise RuntimeError("insufficient proposals")


if __name__ == '__main__':
    import sys
    from pathlib import Path
    from r202 import select

    root = Path(sys.argv[1])
    prior = json.loads(Path('results/r202/prior.json').read_text())
    policies = {}
    metadata = {}
    for seed in range(20301,20304):
        panel = json.loads((root/f'{seed}.panel').read_text())['gold']
        assert len(panel)==64
        policies[seed] = dict(F=prior['ratios'],K=[9,3,3,1],R=[1]*4)
        metadata[seed] = {}
        for n in (8,16,64):
            start = clock()
            counts = [0]*4
            for t,a in panel[:n]:
                counts[cell(t+[a])] += 1
            ratios = [(x+1)/(n+4)*(sum(prior['available'])+4)/(base+1)
                      for x,base in zip(counts,prior['available'])]
            policies[seed][f'L{n}'] = ratios
            metadata[seed][n] = dict(counts=counts,ratios=ratios,fit_ns=clock()-start)
    with (root/'calibration.json').open('x') as f:
        json.dump(metadata,f,indent=2)
    with (root/'acquired.jsonl').open() as f, (root/'choices.jsonl').open('x') as out:
        for log in map(json.loads,f):
            choices = {name:select(log,values) for name,values in policies[log['key']//1000].items()}
            print(json.dumps(choices),file=out)
