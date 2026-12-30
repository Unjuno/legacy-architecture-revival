"""One-slot FAUSTUS knowledge-base induction from weak observations."""
from itertools import combinations_with_replacement
from pathlib import Path
import random
import sys
from time import perf_counter_ns as now
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from r665 import save

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.faustus_minimal.collision_program import PATTERNS,compile_table

SHAPES = sorted(PATTERNS)
PAIRS = list(combinations_with_replacement(range(5),2))


def compile_rule(i):
    a,b = PAIRS[i]
    return compile_table(((SHAPES[a],SHAPES[b],('event',)),))


def facts(bag):
    return {0:[(i,SHAPES[s],()) for i,s in enumerate(bag)]}


def observations(rng,target):
    execute = compile_rule(target)
    rows = []
    while len(rows)<8:
        bag = sorted(rng.choices(range(5),k=rng.randint(3,6)))
        if any(bag==b for b,_ in rows):
            continue
        rows.append([bag,int(bool(execute(facts(bag)))^(rng.random()<.1))])
    return rows


def features(rows):
    counts = [[bag.count(i) for i in range(5)] for bag,y in rows]
    result = []
    for a,b in PAIRS:
        cells = [0]*4
        for n,(_,y) in zip(counts,rows):
            fires = n[a]>0 and n[b]>int(a==b)
            cells[3-2*int(fires)-y] += 1
        result.append(cells)
    return result


def train(seed):
    rng = random.Random(seed)
    start = now()
    tasks = [(i,observations(rng,i)) for i,(a,b) in enumerate(PAIRS) if a!=b for _ in range(100)]
    mid = now()
    x = [f for i,rows in tasks for f in features(rows)]
    y = [i==j for i,rows in tasks for j in range(15)]
    model = make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000)).fit(x,y)
    return model,[mid-start,now()-mid]


def rank(name,rows,priority,model):
    if name=='random':
        return priority
    x = features(rows)
    scores = ([a+d for a,b,c,d in x] if name=='match' else model.decision_function(x))
    return sorted(priority,key=lambda i:-scores[i])


def study(seed):
    model,cost = train(seed)
    rng = random.Random(seed+100)
    tasks = []
    probes = list(map(facts,PAIRS))
    for target,(a,b) in enumerate(PAIRS):
        if a!=b:
            continue
        for _ in range(100):
            start = now()
            rows = observations(rng,target)
            synthesis = now()-start
            priority = rng.sample(range(15),15)
            arms = {}
            for name in rng.sample(['learned','match','random'],3):
                start = now()
                order = rank(name,rows,priority,model)
                mid = now()
                pick = order[0] if order[0]==target else order[1]
                fn = compile_rule(pick)
                stop = now()
                for i,program in [(pick,fn),(order[0],compile_rule(order[0]))]:
                    assert [j for j,p in enumerate(probes) if program(p)]==[i]
                arms[name] = [order[:4],pick,mid-start,stop-mid]
            tasks.append([target,rows,arms,synthesis])
    return dict(seed=seed,offline=cost,coef=(model[-1].coef_[0]/model[0].scale_).tolist(),tasks=tasks)


if __name__=='__main__':
    for seed in range(69401,69406):
        save(Path(sys.argv[1])/f'{seed}.json',study(seed))
