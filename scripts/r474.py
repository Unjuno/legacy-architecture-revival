"""Clean-first finite lookahead on fixed R471 acquisition prefixes."""
from functools import lru_cache
import gzip
import json
from pathlib import Path
import sys
from time import perf_counter_ns as clock
from r473 import ALL, QUESTIONS, index, update

root = Path(sys.argv[1])
root.mkdir()
prefixes = {}
with gzip.open('results/r473/runs.jsonl.gz','rt') as f:
    for line in f:
        i,m,v,u,q = json.loads(line)
        h = v[0][:6]
        key = ''.join(str(y//2) for x,y in h)
        assert prefixes.setdefault(key,h)==h
assert len(prefixes)==64
start = clock()
masks = index()


@lru_cache(None)
def solve(state,left):
    a,b = state
    if not left:
        if (a|b).bit_count()==1:
            return (int(bool(a)),int(bool(b))), (a|b).bit_length()-1
        return (0,0),-1
    best = (-1,-1)
    for x in QUESTIONS:
        children = [solve(update(state,m),left-1) for m in (ALL^masks[x],masks[x])]
        score = tuple(sum(t) for t in zip(*(c[0] for c in children)))
        if score>best:
            best = score
            tree = (x,children[0][1],children[1][1])
    return best,tree


policies = {}
for key,h in prefixes.items():
    state = (ALL,0)
    for x,y in h:
        mask = masks[tuple(x)]
        state = update(state,mask if y==2 else ALL^mask)
    policies[key] = solve(state,3)
ns = clock()-start
with (root/'policy.json').open('x') as f:
    print(json.dumps(dict(ns=ns,states=solve.cache_info().currsize,policies=policies)),file=f)
