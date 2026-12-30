"""Off-grid collision recovery, timed from observed panels to firing."""
from time import perf_counter_ns as now
from r709 import LOG, GRID, SELF, OTHER, task, noisy, features, NODES, WEIGHTS, compile_rule, save
from r707 import facts
import numpy as np
import random
from pathlib import Path
import sys

OFF = ((.12,.12),(.32,.32),(.12,.32),(.32,.12),(.25,.08))


def panels(seed, rates_grid=OFF):
    rng = random.Random(seed)
    for p in GRID:
        for rates in rates_grid:
            for _ in range(6):
                batch = [task(rng,p) for _ in range(52)]
                bags = []
                for _,rows,_ in batch[32:]:
                    while True:
                        bag = tuple(sorted(rng.choices(range(5),k=rng.randint(3,6))))
                        if all(bag != row[0] for row in rows):
                            bags.append(bag)
                            break
                yield batch, rates, bags


def dense(rows):
    return np.array([features(x) for x in rows])


def execute(obs, orders, bags, mode, encode=dense):
    log = LOG[:,:1] if mode == 0 else LOG
    cal = np.exp(encode(obs[:32]) @ log)
    a,b = cal[:,SELF].mean(1),cal[:,OTHER].mean(1)
    mass = WEIGHTS*np.prod(b[...,None]+(a-b)[...,None]*NODES,axis=0)
    w = mass.sum(1)
    p = mass @ NODES / w
    w /= w.sum()
    k = int(w.argmax())
    if mode == 1:
        log,p = log[:,k:k+1],p[k:k+1]
    mid = now()
    q = np.exp(encode(obs[32:]) @ log)
    q[:,SELF] *= p/5
    q[:,OTHER] *= (1-p)/10
    scores = np.round(np.log(q @ w if mode==2 else q[:,:,0]),10)
    keys = [max(order,key=row.__getitem__) for order,row in zip(orders,scores)]
    programs = [compile_rule(key) for key in keys]
    built = now()
    fired = [bool(f(facts(bag))) for f,bag in zip(programs,bags)]
    return [k,keys,fired],mid,built


def run(seed):
    for i,(batch,rates,bags) in enumerate(panels(seed)):
        obs = [noisy(rows,rates) for _,rows,_ in batch]
        orders = [order for _,_,order in batch[32:]]
        results = [None]*3
        times = [[],[],[]]
        for r in range(3):
            for j in range(3):
                mode = (i+r+j)%3
                start = now()
                out,mid,built = execute(obs,orders,bags,mode)
                end = now()
                assert results[mode] in (None,out)
                results[mode] = out
                times[mode].append([mid-start,built-mid,end-built])
        yield results,times


if __name__ == '__main__':
    for seed in range(71001,71006):
        save(Path(sys.argv[1])/f'{seed}.json',list(run(seed)))
