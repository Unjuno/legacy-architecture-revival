"""Scalar prefix search and complete packed replay with integer weights."""
from functools import lru_cache
import gzip
import itertools as it
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.faustus_minimal.priority_policy import ORDERS,compile_policy,acquire

root = Path(sys.argv[1])
fixed = int(sys.argv[2]) if len(sys.argv)>2 else 8
winner = json.loads((root/'winner.json').read_text())
laws = json.loads((root/'laws.json').read_text())
prices = winner['prices']
scale = winner.get("scale",100)
assert scale in (100,5000)
assert all(type(p)==int and p>=0 for p in prices) and len(prices)<=len(laws)+1
base = json.loads(Path('results/r481/policy.json').read_text())['queries']
table = winner['policy']
assert all(table['queries'][b]==x for b,x in base.items() if len(b)<fixed)
packed = compile_policy(table,depth=10)
D = 20**10
prior = [19**(10-m.bit_count()) for m in range(1024)]
penalty = [prices[0]*w for w in prior]
for price,law in zip(prices[1:],laws):
    assert sorted(law)==list(range(11)) and all(i!=j for i,j in enumerate(law))
    penalty[0] += 29*price*(D//40)
    for i,j in enumerate(law):
        penalty[((1<<i)+(1<<j))%1024] += price*(D//40)
gains = [scale*a+100*b for a,b in zip(prior,penalty)]
votes = {x:[int(next(x[k]*s for k,s in zip(p,d) if x[k])>0) for p,d in ORDERS]
         for x in list(it.product((-1,0,1),repeat=3))[:13]}


def score(state,depth):
    if depth==10:
        return max(0,max(gains[m] for m in state)-99*sum(penalty[m] for m in state))
    return max(sum(score([m+((v^y)<<depth) for m,v in zip(state,row)],depth+1)
                   for y in (0,1)) for row in votes.values())


states = []
for i in range(1<<fixed):
    b = format(i,f'0{fixed}b')
    state = [0]*48
    for j,y in enumerate(b):
        state = [m+((v^int(y))<<j) for m,v in zip(state,votes[tuple(base[b[:j]])])]
    states.append(state)
if len(sys.argv)>3:
    import subprocess
    digits = [[v^y for v in row] for row in votes.values() for y in (0,1)]
    lines = [[fixed],gains,penalty,*digits,*states]
    data = ''.join(' '.join(map(str,line))+'\n' for line in lines)
    expected = list(map(int,subprocess.check_output([sys.argv[3]],input=data,text=True).split()))
    assert len(expected)==len(states)
else:
    expected = [score(state,fixed) for state in states]
assert sum(expected)==winner['score']
observed = [0]*(1<<fixed)
counts = [[0,0,0] for _ in range(2048)]
with gzip.open(root/'out.gz','xb') as f:
    for i,(p,d) in enumerate(ORDERS):
        for m in range(2048):
            bits = []
            def ask(x):
                v = tuple(x[k]*s for k,s in zip(p,d))
                y = int(v>(0,0,0))+int(v>=(0,0,0))
                if m>>len(bits)&1:
                    y = 2-y
                bits.append(str(y//2))
                return y
            o = acquire(packed,ask,depth=10)
            assert len(bits)==11
            f.write(bytes([1+ORDERS.index(o) if o else 0]))
            counts[m][2 if not o else int(o!=(p,d))] += 1
            if o and m<1024:
                observed[int(''.join(bits[:fixed]),2)] += gains[m]*int(o==(p,d))-99*penalty[m]
assert expected==observed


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
assert risk['value']==sum(99*counts[(1<<i)+(1<<j)][1]-counts[(1<<i)+(1<<j)][0]
                          for i,j in enumerate(winner['worst']))
status = 'PASS' if 5*sum(expected)<3*48*scale*D else 'FAIL' if all(
    v['passes'] for v in (iid,risk,loss)) else 'UNCERTAIN'
out = dict(status=status,upper=sum(expected)/(48*scale*D),iid=iid,risk=risk,loss=loss)
print(out)
with (root/'audit.json').open('x') as f:
    print(json.dumps(dict(out,prefix=expected),indent=2),file=f)
