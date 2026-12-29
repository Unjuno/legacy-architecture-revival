"""Propose paired prices from the complete fractional assignment polytope."""
import json
import os
from pathlib import Path
import subprocess
import sys
from time import perf_counter_ns as clock
import numpy as np
import scipy
from scipy.optimize import linprog,linear_sum_assignment
from r491 import optimize,stats,D,edges,SCALE

u,v = np.triu_indices(11,1)
eq = np.zeros((11,121))
eq[:,1] = -2
eq[u,2+np.arange(55)] = 1
eq[v,2+np.arange(55)] = 1


def split(x):
    a = np.zeros((11,11))
    a[u,v] = a[v,u] = x[2:57]/2
    prices = [int(x[0]*SCALE+1e-8)]
    laws = []
    for _ in range(110):
        _,p = linear_sum_assignment(a<=1e-10)
        weight = a[np.arange(11),p].min()
        if weight<=1e-10:
            break
        a[np.arange(11),p] -= weight
        price = int(weight*SCALE+1e-8)
        if price:
            prices.append(price)
            laws.append(p.tolist())
    assert a.max()<1e-6 and sum(prices)<=SCALE
    return prices,laws


def run(root):
    assert SCALE==5000
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    src = Path('results/r493')
    prices = json.loads((src/'winner.json').read_text())['prices']
    laws = json.loads((src/'laws.json').read_text())
    start = clock()
    cuts,limits,log,seen = [],[],[],set()
    best = 10**20
    for _ in range(48):
        aggregate = np.zeros(1024,int)
        for p,a in zip(prices[1:],laws):
            np.add.at(aggregate,edges[np.arange(11),a],p)
        key = prices[0],aggregate.tobytes()
        if key in seen:
            break
        seen.add(key)
        score,policy,outcomes,coeff,margin = optimize(4,prices,laws,True)
        if not log:
            assert score==json.loads((src/'winner.json').read_text())['score']
        c,_,_,worst = stats(outcomes)
        item = dict(scale=SCALE,score=score,prices=prices,upper=score/(48*SCALE*D),worst=worst,correct=c/(48*D))
        log.append(dict(item,laws=laws))
        print(len(log),item['upper'],flush=True)
        if score<best:
            best = score
            winner = dict(item,policy=policy,iteration=len(log))
            selected = laws
        if 5*score<3*48*SCALE*D:
            break
        cuts.append(np.column_stack([coeff[:,1]/D,29*margin[:,0]/40,
                                     margin[:,edges[u,v]]/40,-np.eye(64)]))
        limits.append(-coeff[:,0]/D)
        lp = linprog(np.r_[np.zeros(57),np.ones(64)],
                     A_ub=np.vstack(cuts+[np.r_[1,1,np.zeros(119)]]),
                     b_ub=np.concatenate(limits+[[1.]]),A_eq=eq,b_eq=np.zeros(11),method='highs')
        assert lp.success
        prices,laws = split(lp.x)
    meta = dict(ns=clock()-start,revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
                numpy=np.__version__,scipy=scipy.__version__,cpu=list(os.sched_getaffinity(0)),
                hw=subprocess.getoutput("grep -m1 'model name' /proc/cpuinfo"),
                MHz=subprocess.getoutput("grep -m1 MHz /proc/cpuinfo"))
    for name,data in dict(meta=meta,log=log,laws=selected,winner=winner).items():
        (root/f'{name}.json').open('x').write(json.dumps(data)+'\n')


if __name__=='__main__':
    run(Path(sys.argv[1]))
