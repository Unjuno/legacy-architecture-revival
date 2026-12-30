"""Exact ambiguity witnesses for count-only population inference."""
from fractions import Fraction as F
from itertools import product, combinations
from math import comb
from pathlib import Path
import sys
from r665 import save

KEYS = [[(i,i) for i in range(5)],list(combinations(range(5),2))]
MISS = F(1,5)


def binomial(n,p):
    return [comb(n,k)*p**k*(1-p)**(n-k) for k in range(n+1)]


def count_law(k,alarm):
    out = [F(0)]*9
    for i,a in enumerate(binomial(k,1-MISS)):
        for j,b in enumerate(binomial(8-k,alarm)):
            out[i+j] += a*b
    return out


def audit():
    rates = [F(0),F(0)]
    for n in range(3,7):
        for bag in product(range(5),repeat=n):
            active = set(combinations(sorted(bag),2))
            for i,keys in enumerate(KEYS):
                rates[i] += F(len(active.intersection(keys)),4*5**n*len(keys))
    # By marker symmetry these are also the rates for each individual key.
    alarms = [(F(2,5)-(1-MISS)*r)/(1-r) for r in rates]
    assert all(0<a<F(1,2) for a in alarms)
    probs = [(1-MISS)*r+a*(1-r) for r,a in zip(rates,alarms)]
    assert binomial(8,probs[0])==binomial(8,probs[1])
    # Conditional on bag 000, one of five self keys and no distinct key fires.
    contrast = (1-MISS)/5+alarms[0]*F(4,5)-alarms[1]
    assert contrast!=0

    # Feasible design found by binary linear feasibility on 441 legal bags.
    bags = [(0,1,2,3),(0,0,0,0,0,2),(0,0,3,3,4,4),(0,1,1,1,1,4),
            (1,1,2,3,4,4),(2,2,2,2,2,2),(2,2,2,2,2,4),(3,3,3,3,3,3)]
    assert len(set(bags))==8 and all(3<=len(b)<=6 and tuple(sorted(b))==b
                                     and set(b)<=set(range(5)) for b in bags)
    counts = [[sum(k in set(combinations(b,2)) for b in bags) for k in keys] for keys in KEYS]
    assert counts==[[2]*5,[2]*10]
    laws = [count_law(k,MISS) for group in counts for k in group]
    assert all(law==laws[0] and sum(law)==1 for law in laws)
    first = set(combinations(bags[0],2))
    expected = [MISS+(1-2*MISS)*F(len(first.intersection(keys)),len(keys)) for keys in KEYS]
    assert expected[0]!=expected[1]
    return dict(replacement=dict(rates=list(map(str,rates)),alarms=list(map(str,alarms)),
                                 contrast=str(contrast),status='PASS'),
                fixed=dict(bags=bags,counts=counts,law=list(map(str,laws[0])),
                           first=list(map(str,expected)),status='PASS'))


if __name__=='__main__':
    result = audit()
    result['fixed']['bags'] = list(map(list,result['fixed']['bags']))
    print(result)
    save(Path(sys.argv[1])/'report.json',result)
