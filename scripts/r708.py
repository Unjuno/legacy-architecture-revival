"""Exact shift bins for symmetric observation noise."""
from fractions import Fraction
from math import log
from pathlib import Path
import random
from time import perf_counter_ns as now
import json
import sys
from r707 import task,GRID,SELF,PAIRS,compile_rule,noisy,likelihood,save
from r697 import bit_scores,compile_scores
from r694 import features
import numpy as np

TABLE = compile_scores([1,0,0,1])
BOUND = [Fraction(4)**k/(2+Fraction(4)**k) for k in range(-8,9)]


def encode(p):
    for i,t in enumerate(BOUND):
        if p==t:
            return 2*i-16
        if p<t:
            return 2*i-17
    return 17


def verify():
    for p in BOUND+[(a+b)/2 for a,b in zip([0]+BOUND,BOUND+[1])]:
        code = encode(p)
        for i in range(9):
            for j in range(9):
                diff = 2*p*4**i-(1-p)*4**j
                d = 2*(i-j)+code
                assert (diff>0,diff==0)==(d>0,d==0)


def execute(name,obs,priority,target,shift):
    if name=='original':
        s = np.array(features(obs))@likelihood(.2,.2)
        rank = sorted(priority,key=lambda i:-round(s[i]+shift*(i in SELF),10))
    else:
        s = bit_scores(obs,TABLE)
        # For a fixed observed-positive count, all 0..8 match totals are possible.
        if name=='float':
            rank = sorted(priority,key=lambda i:-(s[i]+shift*(i in SELF)))
        else:
            rank = sorted(priority,key=lambda i:-(2*s[i]+shift*(i in SELF)))
    pick = rank[0] if rank[0]==target else rank[1]
    compile_rule(pick)
    return rank


def run(seed):
    rng = random.Random(seed+1000)
    old = json.loads(Path(f'results/r707/{seed}.json').read_text())
    result = []
    for j,e in enumerate(old['episodes']):
        p = e['priors'][1]
        start = now()
        code = encode(p)
        ns = now()-start
        delta = log(2*p/(1-p))
        arms = [('original',delta),('float',delta/log(4)),('byte',code)]
        batch = [task(rng,GRID[j//30]) for _ in range(52)]
        times = []
        for t,(key,rows,order) in enumerate(batch[32:]):
            obs = noisy(rows,(.2,.2))
            records = {name:[] for name,_ in arms}
            ref = None
            for r in range(3):
                for k in range(3):
                    name,shift = arms[(k+r+t)%3]
                    start = now()
                    rank = execute(name,obs,order,key,shift)
                    records[name].append(now()-start)
                    assert rank[:2]==e['test'][t][1][1]
                    if ref is None:
                        ref = rank
                    assert rank==ref
            times.append(records)
        result.append([code,ns,times])
    return result


if __name__=='__main__':
    verify()
    for seed in range(70701,70706):
        save(Path(sys.argv[1])/f'{seed}.json',run(seed))
