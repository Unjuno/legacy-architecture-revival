"""Validate cost supervision via unconditional integer masses on the full tree."""
import gzip
import json
import math
from pathlib import Path
import sys
import numpy as np
from check_r416 import LIVE,tree,bellman,replay,compile_slots


def validate(t,slots,label):
    mass = tree(t)
    values = [0]*2048
    table = compile_slots(slots.tolist())
    expected = np.zeros((18,10))
    for h in reversed(LIVE):
        n,e = h.bit_length()-1,h.bit_count()-1
        i = 0 if not n else 17 if n==9 else 2*n-1+e
        costs = [mass[h]*(10*k+int(t[2]))+sum(values[h<<k:(h+1)<<k]) for k in range(1,11-n)]
        values[h] = min(costs)
        assert table[h]==costs.index(values[h])+1
        for j,c in enumerate(costs):
            expected[i,j] = -math.log1p((c-values[h])/(10*mass[h]))
    np.testing.assert_allclose(expected.ravel(),label,rtol=1e-13,atol=1e-15)


def check(root):
    with np.load(root/'training.npz') as f, np.load('results/r416/training.npz') as old:
        for k in ('spec','slots'):
            assert np.array_equal(f[k],old[k])
        for t,y,v in zip(f['spec'],f['slots'],f['cost'],strict=True):
            validate(t,y,v)
    nets = {}
    for seed in range(41611,41614):
        for arm in 'MBR':
            path = Path(f'results/r416/{seed}.npz') if arm=='M' else root/f'{seed}{arm}.npz'
            with np.load(path) as f:
                nets[seed,arm] = tuple(f.values())
    with gzip.open(root/'tasks.jsonl.gz') as src, open('results/r416/audit.jsonl') as previous:
        for row,ref in zip(map(json.loads,src),map(json.loads,previous),strict=True):
            t = row['spec']
            assert t==ref['spec'] and len(row['runs'])==45
            mass = tree(t)
            opt,teacher = bellman(mass,t[2])
            item = dict(spec=t,opt=opt/10**21)
            for seed in range(41611,41614):
                expected = dict(D=teacher)
                for arm in 'MBR':
                    a,b,c,d = nets[seed,arm]
                    scores = (b.T@np.maximum(0,a.T@(np.array(t)/[35.,35.,30.])+c)+d).reshape(18,10)
                    caps = [10]+[k for k in range(9,1,-1) for _ in range(2)]+[1]
                    expected[arm] = replay(tuple(int(v[:k].argmax()+1) for v,k in zip(scores,caps)))
                expected['H'] = bellman(mass,t[2],expected['R'],True)[1]
                for arm,target in expected.items():
                    runs = [z for z in row['runs'] if z[0]==seed and z[2]==arm]
                    assert [z[1] for z in runs]==[0,1,2]
                    assert all(compile_slots(z[3])==target and z[4]>0 for z in runs)
                    assert replay(tuple(runs[0][3]))==target
                    cost = bellman(mass,t[2],target)[0]
                    assert cost>=opt
                    item.setdefault(arm,[]).append([cost/opt-1,int(target==teacher),int(cost==opt),
                                                   sorted(r[4] for r in runs)[1]])
            assert [x[:3] for x in item['M']]==[x[:3] for x in ref['M']]
            yield item


if __name__=='__main__':
    root = Path(sys.argv[1])
    with (root/'audit.jsonl').open('x') as dst:
        for item in check(root):
            print(json.dumps(item),file=dst)
    print(replay.cache_info())
