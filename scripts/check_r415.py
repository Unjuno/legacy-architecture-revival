"""Verify decisions and solve the posterior batch problem with exact fractions."""
from collections import defaultdict
from fractions import Fraction as F
from functools import cache
import gzip
from itertools import product
import json
from math import prod
from pathlib import Path
import sys
import numpy as np
from check_r414 import TRUTH,RATES
from r415 import execute


@cache
def optimum(n,s,l):
    if s+l>=2 or n-s-l>=9:
        return F(0),0
    a,b = min(n,8),max(0,n-8)
    likelihood = [x**s*(100-x)**(a-s)*y**l*(100-y)**(b-l) for x,y in RATES]
    distribution = {(s,l):F(1)}
    choices = []
    for pos in range(n,10):
        nxt = defaultdict(F)
        for (u,v),prob in distribution.items():
            i,j = min(pos,8),max(0,pos-8)
            weights = [x**u*(100-x)**(i-u)*y**v*(100-y)**(j-v) for x,y in RATES]
            if pos==n:
                assert weights==likelihood
            flip = F(sum(w*r[int(pos>=8)] for w,r in zip(weights,RATES)),100*sum(weights))
            nxt[u,v] += prob*(1-flip)
            nxt[u+int(pos<8),v+int(pos>=8)] += prob*flip
        distribution = nxt
        k = pos+1-n
        choices.append((1+k+sum(p*optimum(pos+1,u,v)[0] for (u,v),p in nxt.items()),k))
    return min(choices)


def check(root):
    table = (root/'schedule.bin').read_bytes()
    assert len(table)==1024
    for h in range(1,1024):
        bits = bin(h)[3:]
        assert table[h]==optimum(len(bits),bits[:8].count('1'),bits[8:].count('1'))[1]
    for bad in (bytes(1024),bytes([11])*1024):
        try:
            execute(lambda n,k:[0]*k,'D',bad)
        except ValueError:
            continue
        raise AssertionError('illegal schedule accepted')
    trials = {}
    with gzip.open(root/'runs.jsonl.gz') as src:
        for i,rep,a,d,n,r,ns in map(json.loads,src):
            assert (i,rep,a) not in trials and ns>0
            trials[i,rep,a] = d,n,r,ns
    assert len(trials)==15360
    arms = 'FSPBD'
    sums = {a:[[0,0] for _ in RATES] for a in arms}
    for i,replies in enumerate(product((0,1),repeat=10)):
        flags = [x!=y for x,y in zip(replies,TRUTH)]
        weights = [prod(p if bit else 100-p for bit,p in zip(flags,[s]*8+[l]*2)) for s,l in RATES]
        for a in arms:
            n,r = 0,0
            while sum(flags[:n])<2 and flags[:n].count(False)<9:
                k = optimum(n,sum(flags[:min(8,n)]),sum(flags[8:n]))[1] if a=='D' else dict(F=10,S=1,P=2,B=5)[a]
                n += k
                r += 1
            for rep in range(3):
                assert trials[i,rep,a][:3]==(sum(flags)>=2,n,r)
            for j,w in enumerate(weights):
                sums[a][j][0]+=n*w
                sums[a][j][1]+=r*w
    previous = json.loads(Path('results/r414/summary.json').read_text())['channels']
    out = {}
    for a in arms:
        ns = [z[3] for key,z in trials.items() if key[2]==a]
        records = []
        for (n,r),prior in zip(sums[a],previous):
            probes,rounds = n/100**10,r/100**10
            total = prior['requests']-6*(10-probes)
            records.append(dict(rates=prior['rates'],probes=probes,rounds=rounds,total=total,
                                saving=1-total/prior['requests'],exact=prior['exact']))
        out[a] = dict(channels=records,mixture=sum(t['probes']+t['rounds'] for t in records)/4,
                      ns=np.quantile(ns,[0,.5,1]).tolist())
    assert abs(out['D']['mixture']-float(optimum(0,0,0)[0]))<1e-12
    out['status'] = 'PASS' if out['S']['channels'][-1]['saving']>=.25 else 'FAIL'
    sampled = []
    for row in map(json.loads,Path('results/r414/checks.jsonl').open()):
        i = int(''.join(map(str,row['replies'])),2)
        assert all(trials[i,0,a][0]==row['stop'] for a in arms)
        sampled.append(dict(seed=row['seed'],block=row['block'],rates=row['rates'],
                            counts={a:trials[i,0,a][1:3] for a in arms}))
    assert len(sampled)==72
    with (root/'sampled.jsonl').open('x') as dst:
        for row in sampled:
            print(json.dumps(row),file=dst)
    with (root/'summary.json').open('x') as dst:
        print(json.dumps(out,indent=2),file=dst)


if __name__=='__main__':
    check(Path(sys.argv[1]))
