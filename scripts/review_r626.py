"""Replay offline decisions without loading a teacher. Use fresh output paths."""
import json
import random
import sys
from time import perf_counter_ns as clock
from pathlib import Path
from itertools import combinations
from r626 import base, frame, gen, gold, keys, probes, seeds, stories


def select(seed,initial,alternate):
    order = keys.copy()
    random.Random(seed+20000).shuffle(order)
    return sorted(order,key=lambda k:initial[k]==alternate[k])[:2]


def evaluate(path):
    records = [json.loads(line) for line in (path/'probes.jsonl').read_text().splitlines()]
    assert [r['seed'] for r in records]==[0,*seeds]
    initial = records[0]['table']
    for record in records:
        assert sorted(record['table'])==keys
        frame.executor(record['table'],gen.REL)
    for seed,record in zip(seeds,records[1:],strict=True):
        alt = record['table']
        cases = list(stories(seed))
        rows = {}
        for name in ['raw','random','target','lexical','author','agreed_errors']:
            start = clock()
            if name=='lexical':
                other = dict(zip(keys,frame.bind(base,True)(probes(0)),strict=True))
                chosen = select(seed,initial,other)
            elif name=='target':
                chosen = select(seed,initial,alt)
            elif name=='random':
                chosen = select(seed,initial,initial)
            elif name=='agreed_errors':
                chosen = [k for k in keys if initial[k]==alt[k]!=gold[k]]
            else:
                chosen = keys if name=='author' else []
            selected = clock()
            table = initial | {k:gold[k] for k in chosen}
            run = frame.executor(table,gen.REL)
            ready = clock()
            answers = [a for s in cases for a in run(s)[1]]
            rows[name] = dict(review=chosen,answers=answers,selection_ns=selected-start,
                              update_ns=ready-selected,run_ns=clock()-ready)
        uniform = []
        for a,b in combinations(keys,2):
            run = frame.executor(initial | {a:gold[a],b:gold[b]},gen.REL)
            uniform.append(sum(x==y for s in cases for x,y in zip(run(s)[1],[True,False],strict=True)))
        yield dict(seed=seed,rows=rows,uniform=uniform)


if __name__=='__main__':
    with Path(sys.argv[2]).open('x') as out:
        for row in evaluate(Path(sys.argv[1])):
            print(json.dumps(row),file=out)
