"""Rearrange signed paths preserving all accepted multisets."""
from functools import lru_cache
import itertools as it
import json
from pathlib import Path
import sys
from time import perf_counter_ns as clock
from r480 import patterns

root = Path(sys.argv[1])
root.mkdir()
source = json.loads(Path('results/r480/p1.json').read_text())
start = clock()
orders = list(it.product(it.permutations(range(3)),it.product((-1,1),repeat=3)))
paths = []
for i,a in enumerate(source['actions']):
    if a<0:
        continue
    bits = format(i,'09b')
    xs = [patterns.index(tuple(source['queries'][bits[:j]])) for j in range(9)]
    assert all(x<13 for x in xs)
    signed = tuple(sorted(x if b=='1' else 25-x for x,b in zip(xs,bits)))
    assert not any(25-x in signed for x in signed)
    paths.append((a,signed))
assert sorted(a for a,s in paths)==list(range(48))
compatible = {}
for j in range(9):
    for q,x in enumerate(patterns):
        mask = 0
        for k,(p,d) in enumerate(orders):
            reply = tuple(x[i]*s for i,s in zip(p,d))>(0,0,0)
            for t in range(10):
                if reply != (j in (t,(t+1)%10)):
                    mask |= 1<<(10*k+t)
        compatible[j,q] = mask


@lru_cache(None)
def optimize(rows,active):
    if not rows:
        return 0,-1
    j = 9-len(rows[0][1])
    if j==9:
        assert len(rows)==1
        a = rows[0][0]
        return (active & ~(1023<<(10*a))).bit_count(),a
    common = set(range(13))
    for a,s in rows:
        common.intersection_update(min(x,25-x) for x in s)
    best = (481,None)
    for q in sorted(common):
        children = []
        for x in (25-q,q):
            group = []
            for a,s in rows:
                if x in s:
                    i = s.index(x)
                    group.append((a,s[:i]+s[i+1:]))
            children.append(optimize(tuple(group),active & compatible[j,x]))
        score = sum(t[0] for t in children)
        if score<best[0] and all(t[1] is not None for t in children):
            best = score,(q,children[0][1],children[1][1])
            if score==0:
                break
    return best


def emit(key,node):
    if len(key)==9:
        actions.append(node)
        return
    q,left,right = (0,-1,-1) if node==-1 else node
    queries[key] = patterns[q]
    emit(key+'0',left)
    emit(key+'1',right)


score,tree = optimize(tuple(paths),(1<<480)-1)
queries,actions = {},[]
emit('',tree)
with (root/'policy.json').open('x') as f:
    print(json.dumps(dict(queries=queries,actions=actions,adjacent_errors=score,
                          ns=clock()-start,states=optimize.cache_info().currsize)),file=f)
print(score,optimize.cache_info())
