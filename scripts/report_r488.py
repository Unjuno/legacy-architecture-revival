"""Export suffix trees, replay and check feasible pair channels."""
import gzip
import itertools as it
import json
from functools import lru_cache
from pathlib import Path
import sys
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.faustus_minimal.priority_policy import ORDERS,compile_policy,acquire

root = Path(sys.argv[1])
base = json.loads(Path('results/r481/policy.json').read_text())['queries']
perm = json.loads(Path('results/r486/summary.json').read_text())['permutation']
patterns = list(it.product((-1,0,1),repeat=3))[:13]
mix = [int(i.bit_count()==2) for i in range(2048)]
mix[0] = 290
for i,j in enumerate(perm):
    mix[(1<<i)+(1<<j)] += 5
plans = iter((root/'plans.txt').read_text().splitlines())
totals = iter((root/'totals.txt').read_text().splitlines())


def tree(k):
    n = 10-k
    questions = {q:x for q,x in base.items() if len(q)<n}
    actions = []
    values = []
    def emit(key,stream):
        x = next(stream)
        if len(key)==10:
            actions.append(x)
        else:
            assert 0<=x<13
            questions[key] = patterns[x]
            emit(key+'0',stream)
            emit(key+'1',stream)
    for b in range(1<<n):
        size,key,v,*nodes = map(int,next(plans).split())
        assert (k,b)==(size,key)
        values.append(v)
        stream = iter(nodes)
        emit(format(b,f'0{n}b'),stream)
        assert not list(stream)
    assert list(map(int,next(totals).split()))==[k,2**n*26**k,sum(values)]
    if k==1:
        assert values==json.loads(Path('results/r487/audit.json').read_text())['scores']
    return dict(queries=questions,actions=actions),values


def replay(k):
    data,values = tree(k)
    policy = compile_policy(data,depth=10)
    (root/f'p{k}.bin').open('xb').write(policy)
    scores = [0]*len(values)
    counts = [[0]*3 for _ in range(2048)]
    for i,(p,d) in enumerate(ORDERS):
        for m in range(2048):
            bits = []
            def ask(x):
                vec = tuple(x[z]*s for z,s in zip(p,d))
                v = int(vec>(0,0,0))+int(vec>=(0,0,0))
                y = 2-v if (m>>len(bits))&1 else v
                bits.append(str(y//2))
                return y
            o = acquire(policy,ask,depth=10)
            assert len(bits)==11
            counts[m][2 if not o else int(o!=(p,d))] += 1
            if o:
                right = o==(p,d)
                scores[int(''.join(bits[:10-k]),2)] += (right*19**(11-m.bit_count())+
                    (1 if right else -99)*mix[m]*(20**11//2000))
    assert scores==[20*t for t in values]
    upper = F(sum(values),48*20**10)
    def rates(weights):
        den = sum(weights)*48
        c,e,h = [sum(a*b for a,b in zip(column,weights)) for column in zip(*counts)]
        return dict(correct=c/den,error=e/(c+e) if c+e else None,
                    passes=5*c>=3*den and 99*e<=c)
    iid = rates([19**(11-m.bit_count()) for m in range(2048)])
    def extreme(fn):
        @lru_cache(None)
        def solve(used):
            i = used.bit_count()
            if i==11:
                return 0,()
            options = []
            for j in range(11):
                if j!=i and not used>>j&1:
                    val,path = solve(used|1<<j)
                    if len(path)==10-i:
                        options.append((val+fn(*counts[(1<<i)+(1<<j)]),(j,)+path))
            return max(options,default=(0,()))
        path = solve(0)[1]
        assert sorted(path)==list(range(11))
        w = [29]+[0]*2047
        for i,j in enumerate(path):
            w[(1<<i)+(1<<j)] += 1
        return dict(rates(w),assignment=path)
    risk = extreme(lambda c,e,h:99*e-c)
    loss = extreme(lambda c,e,h:-c)
    ok = all(z['passes'] for z in (iid,risk,loss))
    status = 'PASS' if upper<F(3,5) else 'FAIL' if ok else 'UNCERTAIN'
    report = dict(status=status,upper=float(upper),iid=iid,mix=rates(mix),risk=risk,loss=loss)
    print(k,report)
    with gzip.open(root/f'counts{k}.json.gz','xt') as f:
        print(json.dumps(counts),file=f)
    return report


out = {k:replay(k) for k in range(1,5)}
assert not list(plans) and not list(totals)
assert all(out[k]['upper']<=out[k+1]['upper'] for k in range(1,4))
with (root/'summary.json').open('x') as f:
    print(json.dumps(out,indent=2),file=f)
