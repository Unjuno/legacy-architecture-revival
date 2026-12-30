"""Census of rounded randomized policies, with integer assignment DP."""
from functools import lru_cache
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.faustus_minimal.priority_policy import ORDERS,compile_policy,acquire

root = Path(sys.argv[1])
base = json.loads(Path('results/r481/policy.json').read_text())['queries']
mix = json.loads((root/'mix.json').read_text())
units = 10**7
remaining = [units]*64
counts = [[0,0,48*units] for _ in range(2048)]
for idx,weights,tree in mix:
    assert len(weights)==64
    for j,w in enumerate(weights):
        assert type(w)==int and 0<=w<=remaining[j]
        remaining[j] -= w
    assert all(tree['queries'][b]==x for b,x in base.items() if len(b)<6)
    packed = compile_policy(tree,depth=10)
    for p,d in ORDERS:
        for m in range(2048):
            bits = []
            def ask(x):
                v = tuple(x[k]*s for k,s in zip(p,d))
                y = int(v>(0,0,0))+int(v>=(0,0,0))
                if m>>len(bits)&1:
                    y = 2-y
                bits.append(y//2)
                return y
            o = acquire(packed,ask,depth=10)
            assert len(bits)==11
            prefix = sum(v<<(5-j) for j,v in enumerate(bits[:6]))
            if o:
                counts[m][int(o!=(p,d))] += weights[prefix]
                counts[m][2] -= weights[prefix]
assert all(min(row)>=0 and sum(row)==48*units for row in counts)
def rates(weights):
    c,e,h = [sum(v*w for v,w in zip(column,weights)) for column in zip(*counts)]
    return dict(correct=c/(c+e+h),error=e/(c+e) if c+e else None,
                passes=5*c>=3*(c+e+h) and 99*e<=c)


def adverse(fn):
    @lru_cache(None)
    def solve(used):
        i = used.bit_count()
        if i==11:
            return 0,()
        options = []
        for j in range(11):
            if j!=i and not used>>j&1:
                v,path = solve(used|1<<j)
                if len(path)==10-i:
                    options.append((v+fn(*counts[(1<<i)+(1<<j)]),(j,)+path))
        return max(options,default=(0,()))
    value,path = solve(0)
    weights = [29]+[0]*2047
    for i,j in enumerate(path):
        weights[(1<<i)+(1<<j)] += 1
    return dict(rates(weights),value=value,assignment=path)


iid = rates([19**(11-m.bit_count()) for m in range(2048)])
risk = adverse(lambda c,e,h:99*e-c)
loss = adverse(lambda c,e,h:-c)
status = 'PASS' if all(v['passes'] for v in (iid,risk,loss)) else 'FAIL'
out = dict(status=status,iid=iid,risk=risk,loss=loss,trees=len(mix))
print(out)
with (root/'audit.json').open('x') as f:
    print(json.dumps(dict(out,counts=counts),indent=2),file=f)
