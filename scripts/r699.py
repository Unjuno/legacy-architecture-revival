"""Route fixed rule scorers or rebuild from a small balanced calibration panel."""
import json
from pathlib import Path
import random
import sys
from time import perf_counter_ns as now
from r696 import CHANNELS, PAIRS, compile_rule, facts, likelihood, noisy
from r697 import compile_scores, bit_scores
from r665 import save

REGIMES = ('miss','alarm')


def fits(seed):
    raw = json.loads(Path(f'results/r696/{seed-300}.json').read_text())
    return [likelihood(*raw['fits'][k]['estimates']) for k in REGIMES]


def route(weights,n,a,b,current):
    cells = (n-a,a,b,n-b)
    scores = [sum(x*y for x,y in zip(cells,w)) for w in weights]
    return 1-current if scores[1-current]>scores[current] else current


def tasks(seed):
    rng = random.Random(seed)
    for i,(a,b) in enumerate(PAIRS):
        if a!=b:
            continue
        execute = compile_rule(i)
        for _ in range(4):
            bags = {}
            while len(bags)<8:
                bag = tuple(sorted(rng.choices(range(5),k=rng.randint(3,6))))
                if bag not in bags:
                    bags[bag] = (bag,bool(execute(facts(bag))),rng.random())
            yield i,list(bags.values()),rng.sample(range(15),15)


def episode(e,weights,tables):
    rng = random.Random(e)
    controls = [rng.random() for _ in range(128)]
    examples = list(tasks(e+10000000))
    arms = []
    for k in REGIMES:
        rates = CHANNELS[k]
        errors = [int(u<rates[i%2]) for i,u in enumerate(controls)]
        options = tables.copy()
        panels = []
        for size in (8,32,128):
            start = now()
            n = size//2
            a,b = sum(errors[:size:2]),sum(errors[1:size:2])
            counted = now()
            decisions = [route(weights,n,a,b,current) for current in (0,1)]
            mid = now()
            options.append(compile_scores(likelihood((a+1)/(n+2),(b+1)/(n+2))))
            panels.append([a,b,decisions,counted-start,mid-counted,now()-mid])
        obs = [(i,noisy(rows,rates),order) for i,rows,order in examples]
        outcomes = []
        for table in options:
            start = now()
            selected = []
            for i,rows,order in obs:
                scores = bit_scores(rows,table)
                top = sorted(order,key=lambda j:-scores[j])[:2]
                pick = top[0] if top[0]==i else top[1]
                compile_rule(pick)
                selected.append(pick)
            outcomes.append([selected,now()-start])
        arms.append(dict(panels=panels,outcomes=outcomes))
    return [e,arms]


def study(seed):
    weights = fits(seed)
    start = now()
    tables = [compile_scores(w) for w in weights]+[compile_scores([1,0,0,1])]
    setup = now()-start
    return dict(seed=seed,setup=setup,episodes=[episode(seed*100+j,weights,tables) for j in range(100)])


if __name__=='__main__':
    for s in range(69901,69906):
        save(Path(sys.argv[1])/f'{s}.json',study(s))
