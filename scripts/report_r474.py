"""Independently score the exported tree by direct signed tuple comparisons."""
from collections import Counter,defaultdict
from functools import lru_cache
import gzip
import itertools as it
import json
from pathlib import Path
import sys

root = Path(sys.argv[1])
policies = json.loads((root/'policy.json').read_text())['policies']
orders = list(it.product(it.permutations(range(3)),it.product((-1,1),repeat=3)))
patterns = list(it.product((-1,0,1),repeat=3))
votes = {x:[int(tuple(x[k]*s for k,s in zip(p,d))>(0,0,0)) for p,d in orders]
         for x in patterns}


@lru_cache(None)
def optimum(candidates,left):
    if not left:
        return (1000 if candidates[0][1]==0 else 1) if len(candidates)==1 else 0
    return max(sum(optimum(tuple((i,e+int(pred[i]!=y)) for i,e in candidates
                                 if e+int(pred[i]!=y)<=1),left-1) for y in (0,1))
               for x,pred in votes.items() if x in patterns[:13])


counts = defaultdict(Counter)
prefixes = {}
adjacent = {(1<<j)|(1<<((j+1)%10)) for j in range(10)}
with gzip.open('results/r473/runs.jsonl.gz','rt') as f, gzip.open(root/'outcomes.jsonl.gz','xt') as out:
    for line in f:
        i,m,v,u,q = json.loads(line)
        h = [(tuple(x),y//2) for x,y in u[0][:6]]
        key = ''.join(str(y) for x,y in h)
        score,node = policies[key]
        if key not in prefixes:
            candidates = [(k,sum(votes[x][k]!=y for x,y in h)) for k in range(48)]
            prefixes[key] = optimum(tuple(c for c in candidates if c[1]<=1),3)
            assert prefixes[key]==score[0]*1000+score[1]
        for j in range(6,9):
            x = tuple(node[0])
            assert x in patterns[:13]
            y = votes[x][i]^((m>>j)&1)
            h.append((x,y))
            node = node[1+y]
        assert type(node)==int and -1<=node<48
        if m.bit_count()<=1:
            compatible = [k for k in range(48) if sum(votes[x][k]!=y for x,y in h)<=1]
            assert node==(i if len(compatible)==1 else -1)
        mark = 'H' if node==-1 else 'C' if node==i else 'W'
        print(json.dumps([i,m,key,h[6:],node]),file=out)
        for law,w in dict(clean=int(m==0),single=int(m.bit_count()==1),
                          iid=19**(10-m.bit_count()),burst=30*int(m==0)+int(m in adjacent)).items():
            counts[law][mark] += w
            counts[law]['N'] += w
assert len(prefixes)==64
a,b = divmod(sum(prefixes.values()),1000)
assert counts['clean']['C']==a and counts['single']['C']==a+b
ref = json.loads(Path('results/r473/summary.json').read_text())['weights']['single']['UC']
status = 'PASS' if a==48 and not counts['single']['W'] and a+b>=ref+24 else 'FAIL'
print(status,a,b,counts)
with (root/'summary.json').open('x') as f:
    print(json.dumps(dict(status=status,counts=counts,clean=a,strict_single=b),indent=2),file=f)
