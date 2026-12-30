"""Assignment stress with a checkable integer dual and frame parity."""
from functools import lru_cache
import gzip
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.faustus_minimal.priority_policy import ORDERS,compile_policy,acquire_balanced


class Fixed:
    def __init__(self,frame):
        self.frame = frame

    def choice(self,options):
        return self.frame


def check(table,packed):
    seen = [set() for _ in ORDERS]
    for frame in ORDERS:
        axes,signs = frame
        rng = Fixed(frame)
        for i,(p,d) in enumerate(ORDERS):
            physical = tuple(axes[j] for j in p),tuple(signs[j]*s for j,s in zip(p,d))
            seen[i].add(physical)
        for i,a in enumerate(table['actions']):
            bits = format(i,'010b')
            for tie in (0,1,2):
                calls = []
                def ask(x):
                    j = len(calls)
                    calls.append(x)
                    if j==10:
                        assert x==(0,0,0)
                        return tie
                    assert [x[k]*s for k,s in zip(axes,signs)]==table['queries'][bits[:j]]
                    return 2*int(bits[j])
                outcome = acquire_balanced(packed,ask,rng,depth=10)
                assert len(calls)==11
                if tie!=1 or a<0:
                    assert outcome is None
                else:
                    p,d = outcome
                    inverse = tuple(axes.index(j) for j in p)
                    assert (inverse,tuple(s*signs[j] for j,s in zip(inverse,d)))==ORDERS[a]
        assert acquire_balanced(packed,lambda _:True,rng,depth=10) is None
    assert all(len(s)==48 for s in seen)


root = Path(sys.argv[1])
root.mkdir()
src = Path('results/r485')
table = json.loads((src/'l1m1.json').read_text())
packed = compile_policy(table,depth=10)
check(table,packed)
raw = gzip.open(src/'l1m1.gz','rb').read()
assert all(raw[i*2048]==i+1 for i in range(48))
cost = [[None]*11 for _ in range(11)]
for i in range(11):
    for j in range(i):
        mask = (1<<i)|(1<<j)
        row = raw[mask::2048]
        cost[i][j] = cost[j][i] = sum(-1 if a==k+1 else 99 if a else 0 for k,a in enumerate(row))


@lru_cache(None)
def best(used):
    i = used.bit_count()
    if i==11:
        return 0,()
    options = []
    for j in range(11):
        if j==i or used>>j&1:
            continue
        value,path = best(used|1<<j)
        if len(path)==10-i:
            options.append((value+cost[i][j],(j,)+path))
    return max(options,default=(0,()))


score,p = best(0)
assert sorted(p)==list(range(11))
# Tighten column potentials on assigned edges and enforce all row bounds.
u = [0]*11
for _ in range(11):
    for i in range(11):
        for k,j in enumerate(p):
            if i!=j:
                u[i] = max(u[i],u[k]+cost[i][j]-cost[k][j])
v = [0]*11
for k,j in enumerate(p):
    v[j] = cost[k][j]-u[k]
assert all(u[i]+v[j]>=cost[i][j] for i in range(11) for j in range(11) if i!=j)
assert sum(u)+sum(v)==score
counts = [29*48,0,0]
for i,j in enumerate(p):
    for k,a in enumerate(raw[(1<<i)+(1<<j)::2048]):
        counts[2 if not a else int(a!=k+1)] += 1
c,e,h = counts
assert sum(counts)==40*48 and score-29*48==99*e-c
out = dict(status='PASS' if 99*e<=c and 5*c>=3*sum(counts) else 'FAIL',
           counts=counts,correct=c/sum(counts),error=e/(c+e),score=score,permutation=p,u=u,v=v,cost=cost)
print(out['status'],counts,out['correct'],out['error'],p)
with (root/'summary.json').open('x') as f:
    print(json.dumps(out,indent=2),file=f)
(root/'policy.bin').write_bytes(packed)
