"""Exact replay and rational upper bounds independent of the compiler."""
from fractions import Fraction as F
import gzip
import itertools as it
import json
from pathlib import Path
import sys

root = Path(sys.argv[1])
orders = list(it.product(it.permutations(range(3)),it.product((-1,1),repeat=3)))
adj = {(1<<j)|(1<<((j+1)%10)) for j in range(10)}
den = [20**10,40,10**10]


def certify(policy,counts):
    # A convex combination of correct rates bounds their minimum.
    a,b,*penalties = [F(str(max(0,x))) for x in policy['dual']]
    benefit = [a/(a+b),b/(a+b)]
    assert len(penalties) in (2,96)
    bound = sum(penalties)/100
    if len(penalties)==2:
        prices = [[v]*48 for v in penalties]
    else:
        prices = [[48*v for v in penalties[k:k+48]] for k in (0,48)]
    for row in counts:
        total = [sum(v*n for v,n in zip(price,z)) for price,z in zip(prices,row)]
        score = [sum((benefit[k]*row[k][j]-(total[k]-prices[k][j]*row[k][j]))/
                     (48*den[k]) for k in range(2)) for j in range(48)]
        bound += max([F(0)]+score)
    return bound


def audit(name):
    p = json.loads((root/f'{name}.json').read_text())
    assert len(p['actions'])==512 and all(type(a)==int and -1<=a<48 for a in p['actions'])
    assert len(p['queries'])==511
    counts = [[[0]*48 for _ in range(2)] for _ in range(512)]
    results = [[[0]*3 for _ in den] for _ in orders]
    with gzip.open('results/r473/runs.jsonl.gz','rt') as f, gzip.open('results/r474/outcomes.jsonl.gz','rt') as g:
        for i,(perm,sign) in enumerate(orders):
            for m in range(1024):
                a,b,v,_,_ = json.loads(next(f))
                u,w,key,last,_ = json.loads(next(g))
                assert (a,b)==(u,w)==(i,m)
                history = v[0][:9] if name=='V' else v[0][:6]+[[x,2*y] for x,y in last]
                bits = ''
                for j,(s,y) in enumerate(history):
                    assert p['queries'][bits]==s and len(s)==3 and any(s) and set(s)<={-1,0,1}
                    vector = tuple(s[k]*d for k,d in zip(perm,sign))
                    value = int(vector>(0,0,0)) ^ ((m>>j)&1)
                    assert y==2*value
                    bits += str(value)
                assert v[0][9]==[[0,0,0],1]
                row = int(bits,2)
                action = p['actions'][row]
                weights = [19**(10-m.bit_count()),30*int(m==0)+int(m in adj),9**(10-m.bit_count())]
                for k,n in enumerate(weights):
                    results[i][k][2 if action==-1 else int(action!=i)] += n
                    if k<2:
                        counts[row][k][i] += n
    out = {}
    for k,law in enumerate(['iid5','burst','iid10']):
        assert all(sum(r[k])==den[k] for r in results)
        c,e,h = [sum(r[k][j] for r in results) for j in range(3)]
        n = 48*den[k]
        out[law] = dict(correct=c/n,wrong=e/n,held=h/n,wrong_given_adopt=e/(c+e),
                        worst_wrong=max(r[k][1] for r in results)/den[k],
                        over_cap=sum(100*r[k][1]>den[k] for r in results),
                        passes=100*e<=n and 5*c>=3*n and (len(p['dual'])==4 or all(100*r[k][1]<=den[k] for r in results)))
    bound = certify(p,counts)
    out['upper'] = str(bound)
    out['upper_float'] = float(bound)
    out['status'] = 'PASS' if out['iid5']['passes'] and out['burst']['passes'] else 'FAIL'
    print(name,out)
    out['per_target_counts'] = results
    return out


summary = {k:audit(k) for k in ('V','lookahead')}
with (root/'summary.json').open('x') as f:
    print(json.dumps(summary,indent=2),file=f)
