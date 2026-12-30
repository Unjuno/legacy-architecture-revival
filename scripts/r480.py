"""Lift positive terminal scores to an optimal adaptive policy."""
from bisect import bisect_left
import gzip
import itertools as it
import json
from pathlib import Path
import subprocess
import sys
from time import perf_counter_ns as now

patterns = [x for x in it.product((-1,0,1),repeat=3) if any(x)]
prices = (1,2,3,4,6,8,12,16)


def insert(state,x):
    j = bisect_left(state,x)
    return state[:j]+bytes([x])+state[j:]


def solve(leaves,depth,price):
    scores = {s:(price+1)*c-99*price*e for s,(_,c,e) in leaves.items()
              if (price+1)*c>99*price*e}
    choices = {}
    sizes = [len(scores)]
    for _ in range(depth):
        parents = {}
        for s,value in scores.items():
            for j,x in enumerate(s):
                if j and x==s[j-1]:
                    continue
                p = s[:j]+s[j+1:]
                opposite = 25-x
                other = scores.get(insert(p,opposite),0)
                if other and x>opposite:
                    continue
                candidate = value+other
                if candidate>parents.get(p,0):
                    parents[p] = candidate
                    choices[p] = min(x,opposite)
        scores = parents
        sizes.append(len(scores))
    questions,actions = {},[]
    def emit(prefix,state):
        if len(prefix)==depth:
            a,c,e = leaves.get(state,(-1,0,0))
            actions.append(a if (price+1)*c>99*price*e else -1)
            return
        q = choices.get(state,0)
        questions[prefix] = patterns[q]
        emit(prefix+'0',insert(state,25-q))
        emit(prefix+'1',insert(state,q))
    emit('',b'')
    return dict(value=scores.get(b'',0),sizes=sizes,queries=questions,actions=actions)


if __name__=='__main__':
    root = Path(sys.argv[1])
    with gzip.open(root/'leaves.gz','rt') as f:
        leaves = {bytes(s): (a,c,e) for *s,a,c,e in (map(int,line.split()) for line in f)}
    meta = dict(python=sys.version,revision=subprocess.getoutput('git rev-parse HEAD'),
                gcc=subprocess.getoutput('g++ -dumpfullversion'),
                cpu=subprocess.getoutput("grep -m1 'model name' /proc/cpuinfo"),
                MHz=subprocess.getoutput("grep -m1 MHz /proc/cpuinfo"))
    for price in prices:
        start = now()
        policy = solve(leaves,9,price)
        policy['ns'] = now()-start
        with (root/f'p{price}.json').open('x') as f:
            print(json.dumps(policy),file=f)
        print(price,policy['sizes'],policy['value']/(48*20**9),flush=True)
    with (root/'meta.json').open('x') as f:
        print(json.dumps(meta,indent=2),file=f)
