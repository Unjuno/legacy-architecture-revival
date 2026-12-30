"""Independent full reply-tree Bellman verification and exhaustive executor replay."""
from functools import lru_cache
import gzip
from itertools import product
import json
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'experiments/faustus_minimal/dfa_reconstruction'))
from r415 import execute
from r416 import compile_slots

TRUTH = (0,1,1,0,1,0,0,1,1,1)
LIVE = [i for i in range(1,1024) if i.bit_count()<=2 and i.bit_length()-i.bit_count()<9]


def tree(spec):
    s,l,_ = map(int,spec)
    mass = [0]*2048
    mass[1] = 100**10
    for i in range(1,1024):
        p = s if i<256 else l
        mass[2*i+1] = mass[i]//100*p
        mass[2*i] = mass[i]-mass[2*i+1]
    return mass


def bellman(mass,price,fixed=None,root=False):
    costs = [0]*2048
    table = bytearray(1024)
    for h in reversed(LIVE):
        choices = range(1,12-h.bit_length()) if fixed is None or (root and h==1) else [fixed[h]]
        costs[h],table[h] = min((mass[h]*(10*k+price)+sum(costs[h<<k:(h+1)<<k]),k) for k in choices)
    return costs[1],bytes(table)


@lru_cache(None)
def replay(slots):
    table = compile_slots(list(slots))
    for h in LIVE:
        n,e = h.bit_length()-1,h.bit_count()-1
        i = 0 if not n else 17 if n==9 else 2*n-1+e
        assert table[h]==slots[i] and 1<=table[h]<=10-n
    for flags in product((0,1),repeat=10):
        answers = tuple(x^y for x,y in zip(TRUTH,flags))
        decision,n,r = execute(lambda j,k:answers[j:j+k],'D',table)
        assert decision==(sum(flags)>=2) and 1<=r<=n<=10
    return table


def check(root):
    with np.load(root/'training.npz') as f:
        specs,labels = f['spec'],f['slots']
    seen = set()
    for t,y in zip(specs,labels,strict=True):
        assert t[0]<t[1]
        seen.add(tuple(t))
        assert compile_slots(y.tolist())==bellman(tree(t),int(t[2]))[1]
    assert len(seen)==2048
    nets = {}
    for seed in range(41611,41614):
        with np.load(root/f'{seed}.npz') as f:
            nets[seed] = tuple(f.values())
    with gzip.open(root/'tasks.jsonl.gz') as src:
        for j,row in enumerate(map(json.loads,src)):
            t = row['spec']
            assert row['seed']==41601+j//128 and tuple(t) not in seen and t[0]>t[1]
            seen.add(tuple(t))
            mass = tree(t)
            opt,teacher = bellman(mass,t[2])
            z = np.array(t)/[35.,35.,30.]
            u,v,w = (specs/[35.,35.,30.]-z).T
            nearest = labels[(u*u+v*v+w*w).argmin()]
            assert len(row['runs'])==45
            item = dict(spec=t,opt=opt/10**21)
            for seed,(a,b,c,d) in nets.items():
                scores = (b.T@np.maximum(0,a.T@z+c)+d).reshape(18,10)
                caps = [10]+[k for k in range(9,1,-1) for _ in range(2)]+[1]
                predicted = tuple(int(v[:k].argmax()+1) for v,k in zip(scores,caps))
                m = replay(predicted)
                assisted = bellman(mass,t[2],m,True)[1]
                expected = dict(D=teacher,K=compile_slots(nearest.tolist()),F=compile_slots(caps),M=m,H=assisted)
                for arm,target in expected.items():
                    trials = [r for r in row['runs'] if r[0]==seed and r[2]==arm]
                    assert [r[1] for r in trials]==[0,1,2]
                    table = replay(tuple(trials[0][3]))
                    assert table==target and all(r[3]==trials[0][3] and r[4]>0 for r in trials),(j,arm,t)
                    cost = bellman(mass,t[2],table)[0]
                    assert cost>=opt
                    item.setdefault(arm,[]).append([cost/opt-1,int(table==teacher),int(cost==opt),
                                                   sorted(r[4] for r in trials)[1]])
            yield item


if __name__=='__main__':
    root = Path(sys.argv[1])
    with (root/'audit.jsonl').open('x') as dst:
        for r in check(root):
            print(json.dumps(r),file=dst)
    print(replay.cache_info())
