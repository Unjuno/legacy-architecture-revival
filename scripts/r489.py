"""Integer two-step optimization with LP-proposed prices."""
import json
import os
from pathlib import Path
import subprocess
import sys
from time import perf_counter_ns as clock
import numpy as np
import scipy
from scipy.optimize import linprog, linear_sum_assignment
from r485 import patterns, votes

D = 20**10
I = np.array([19**(10-m.bit_count()) for m in range(1024)])
base = json.loads(Path('results/r481/policy.json').read_text())['queries']
edges = np.array([[((1<<i)|(1<<j))&1023 for j in range(11)] for i in range(11)])


def histories():
    first = []
    for i in range(256):
        b = format(i,'08b')
        first.append(sum((votes(base[b[:j]])!=int(b[j])).astype(int)<<j for j in range(8)))
    last = np.array(list(map(votes,patterns)))[:,None,:]!=np.arange(2)[None,:,None]
    return (np.array(first)[:,None,None,None,None,:]+256*last[None,:,:,None,None,:]
            +512*last[None,None,None,:,:,:]).astype(np.int16)


def optimize(masks,prices,laws):
    pair = np.zeros(1024,dtype=np.int64)
    for p,law in zip(prices[1:],laws):
        pair[0] += 29*p
        np.add.at(pair,edges[np.arange(11),law],p)
    penalty = prices[0]*I+pair*(D//40)
    gain = 100*(I+penalty)
    # axes: prefix, first probe, reply, second probe, reply, target
    g = gain[masks]
    action = g.argmax(axis=-1)
    value = g.max(axis=-1)-99*penalty[masks].sum(axis=-1)
    action[value<=0] = -1
    second = np.maximum(value,0).sum(axis=-1)
    first = second.max(axis=-1).sum(axis=-1)
    chosen = first.argmax(axis=-1)
    score = int(first.max(axis=-1).sum())
    queries = {k:v for k,v in base.items() if len(k)<8}
    actions = []
    outcomes = np.zeros((2,1024),dtype=np.int64)
    for i,q in enumerate(chosen):
        b = format(i,'08b')
        queries[b] = patterns[q]
        for y in range(2):
            r = second[i,q,y].argmax()
            queries[b+str(y)] = patterns[r]
            for z,a in enumerate(action[i,q,y,r]):
                actions.append(int(a))
                if a>=0:
                    ms = masks[i,q,y,r,z]
                    np.add.at(outcomes[1],ms,1)
                    outcomes[1,ms[a]] -= 1
                    outcomes[0,ms[a]] += 1
    return score,dict(queries=queries,actions=actions),outcomes


def stats(outcomes):
    c,e = outcomes
    margin = c-99*e
    payoff = margin[edges].copy()
    np.fill_diagonal(payoff,10**6)
    _,p = linear_sum_assignment(payoff)
    return int(c@I),int(margin@I),margin,p.tolist()


def plane(row,laws):
    c,d,v,_ = row
    return [c,d]+[int(29*v[0]+v[edges[np.arange(11),law]].sum())*(D//40) for law in laws]


def run(root):
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    root.mkdir()
    laws = [json.loads(Path('results/r486/summary.json').read_text())['permutation']]
    laws.extend(v['risk']['assignment'] for v in json.loads(Path('results/r488/summary.json').read_text()).values())
    start = clock()
    masks = histories()
    prices = [20]+[10]*len(laws)
    rows,log,seen = [],[],set()
    best = 10**20
    for _ in range(48):
        key = tuple((j,p) for j,p in enumerate(prices) if p)
        if key in seen:
            break
        seen.add(key)
        assert sum(prices)<=100 and min(prices)>=0
        score,policy,outcomes = optimize(masks,prices,laws)
        row = stats(outcomes)
        rows.append(row)
        coeff = plane(row,laws)
        assert score==sum(x*y for x,y in zip([100]+prices,coeff))
        item = dict(score=score,prices=prices,upper=score/(4800*D),worst=row[-1],
                    correct=coeff[0]/(48*D),margins=coeff[1:])
        log.append(item)
        print(len(log),item['upper'],flush=True)
        if score<best:
            best = score
            winner = dict(item,policy=policy,iteration=len(log))
        if 5*score<3*4800*D:
            break
        if row[-1] not in laws:
            laws.append(row[-1])
        a = np.array([plane(r,laws) for r in rows],float)/(48*D)
        sol = linprog([0]*(len(laws)+1)+[1],
                      A_ub=np.vstack([np.column_stack([a[:,1:],-np.ones(len(rows))]),
                                      [1]*(len(laws)+1)+[0]]),
                      b_ub=np.r_[-a[:,0],1.],method='highs')
        assert sol.success
        prices = np.floor(sol.x[:-1]*100+1e-8).astype(int).tolist()
    meta = dict(ns=clock()-start,revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
                numpy=np.__version__,scipy=scipy.__version__,cpu=list(os.sched_getaffinity(0)),
                hw=subprocess.getoutput("grep -m1 'model name' /proc/cpuinfo"),
                MHz=subprocess.getoutput("grep -m1 MHz /proc/cpuinfo"))
    for name,data in dict(meta=meta,log=log,laws=laws,winner=winner).items():
        (root/f'{name}.json').write_text(json.dumps(data)+'\n')


if __name__=='__main__':
    run(Path(sys.argv[1]))
