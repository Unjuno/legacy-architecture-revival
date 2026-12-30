"""Independent budget, vote, product and forecast replay."""
import json
from pathlib import Path
import random
import sys
import numpy as np
from test_r310 import equivalent,run

root = Path(sys.argv[1])
with open('results/r318/batches.jsonl') as f,(root/'batches.jsonl').open() as g:
    for i,(old,new) in enumerate(zip(map(json.loads,f),map(json.loads,g),strict=True)):
        sizes = [r['w']-r['n'] for r in old['tasks']]
        budget = 64*sum(x>=64 for x in sizes)
        by_depth = sorted((j,k) for k,n in enumerate(sizes) for j in range(n))
        shared = [0]*32
        for j,k in by_depth[:budget]:
            shared[k] += 1
        base = old['tasks'][0]['key']
        population = sorted((k,j) for j,k in by_depth)
        chosen = set(random.Random(base+319000000).sample(population,budget))
        for a,route in new['routes'].items():
            assert sum(map(len,route['rows']))==budget
        for j,(r,row) in enumerate(zip(old['tasks'],new['tasks'],strict=True)):
            key = row['key']
            assert key==base+j==r['key']
            t,b = r['gold']
            gold = t+[b]
            bank = np.frombuffer(bytes.fromhex(r['bank']),np.uint8).reshape(-1,12)
            n,w = r['n'],r['w']
            idx = np.arange(w)
            h = np.zeros((511,w),np.uint8)
            for q in range(1,511):
                h[q] = bank[idx,1+2*h[(q-1)//2]+(q-1)%2]
            votes = (bank[:,11]>>h)&1
            rng = random.Random(key+900000000)
            test = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
            truth = [run(gold,x) for x in test]
            order = list(range(w-n))
            random.Random(key+319000000).shuffle(order)
            assert row['arms']['FP']['model']==r['arms']['W']['model']
            for a,arm in row['arms'].items():
                if a=='R':
                    extra = [k for k in range(w-n) if (j,k) in chosen]
                else:
                    count = shared[j] if a[0]=='S' else 64*int(w-n>=64)
                    extra = sorted(order[:count]) if a[1]=='U' else list(range(count))
                assert extra==new['routes'][a]['rows'][j]
                ids = list(range(n))+[n+k for k in extra]
                assert bool((bank[ids,1:]==gold).all(1).any())==arm['covered']
                available = sorted(set(range(511))-{q for q,y in r['trace']})
                random.Random(key+610000000).shuffle(available)
                noise = random.Random(key+620000000)
                loss = bank[ids,0].astype(int)
                assert len(arm['steps'])==8
                for q,y,k in arm['steps']:
                    margin = np.zeros(511,int)
                    for gap,weight in [(0,19),(1,1)]:
                        cols = np.array(ids)[loss==loss.min()+gap]
                        margin += weight*(2*votes[:,cols].sum(1,dtype=int)-len(cols))
                    assert q==available.pop(abs(margin[available]).argmin())
                    word = bin(q+1)[3:].translate(str.maketrans('01','ab'))
                    assert y==run(gold,word)^int(noise.random()<.05)
                    loss += votes[q,ids]!=y
                    assert k==loss.argmin()
                model = bytes(bank[ids[k],1:])
                assert model.hex()==arm['model'] and equivalent(model,gold)==arm['exact']
                assert sum(run(model,x)==y for x,y in zip(test,truth))==arm['correct']
assert i==35
print('Verified 180 allocations, 46080 choices, 5760 products and 737280 labels')
