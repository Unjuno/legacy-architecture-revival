"""Estimate frequency ratios from historical structures. No test gold is read."""
import json
import random
import sys
from pathlib import Path
from time import perf_counter_ns as clock


def cell(table):
    odd = sum(i//2 == state for i,state in enumerate(table[:10])) % 2
    return 2*odd + table[10].bit_count()%2


def train():
    rng = random.Random(20200)
    available = [0]*4
    retained = [0]*4
    start = clock()
    for cycle in (196,197,198,200,201):
        with open(f'results/r{cycle}/tasks.jsonl') as f:
            for task in map(json.loads,f):
                transitions,mask = task['gold']
                j = cell(transitions+[mask])
                available[j] += 1
                retained[j] += rng.random() < 3**j.bit_count()/9
    assert sum(available)==3456
    ratios = [(x+1)/(n+2) for x,n in zip(retained,available)]
    return dict(available=available,retained=retained,ratios=ratios,fit_ns=clock()-start)


def select(log,ratios):
    start = clock()
    bank = bytes.fromhex(log['bank'])
    n = log['errors'].count(log['errors'][0])
    cells = [cell(bank[2+19*i:13+19*i]) for i in range(n)]
    scores = [ratios[j] for j in cells]
    best = max(scores)
    indices = [i for i,v in enumerate(scores) if v==best]
    return dict(key=log['key'],cells=cells,indices=indices,selection_ns=clock()-start)


if __name__=='__main__':
    root = Path(sys.argv[1])
    model = train()
    with (root/'prior.json').open('x') as out:
        json.dump(model,out,indent=2)
    with (root/'acquired.jsonl').open() as f, (root/'choices.jsonl').open('x') as out:
        for log in map(json.loads,f):
            print(json.dumps(select(log,model['ratios'])),file=out)
