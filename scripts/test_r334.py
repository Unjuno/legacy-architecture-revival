"""Independent bank scores, query choices and product audit."""
import itertools
import json
from pathlib import Path
import random
import sys
import numpy as np
from test_r310 import equivalent,run

words = [''.join(x) for n in range(9) for x in itertools.product('ab',repeat=n)]


def check(r,a,key,gold,test,truth):
    pool = np.frombuffer(bytes.fromhex(r['bank']),np.uint8).reshape(-1,12)
    n = len(pool)
    assert n==r['size'] and 1<=n<=1024
    assert r['covered']==bool((pool[:,1:]==gold).all(1).any())
    h = np.zeros((511,n),np.uint8)
    idx = np.arange(n)
    for depth in range(8):
        lo = (1<<depth)-1
        hi = 2*lo+1
        for bit in range(2):
            h[hi+bit:2*hi+1:2] = pool[idx,1+2*h[lo:hi]+bit]
    votes = (pool[:,11]>>h)&1
    trace = r["trace"][:40 if a=="B" else 36]
    qs,ys = np.array(trace).T
    loss = (votes[qs]!=ys[:,None]).sum(0)
    assert np.array_equal(loss,pool[:,0]) and loss.max()<=loss.min()+1
    available = list(range(511))
    random.Random(key+610000000).shuffle(available)
    rng = random.Random(key)
    assert len(r['trace'])==48
    for j,(q,y) in enumerate(r['trace']):
        assert y==run(gold,words[q])^int(rng.random()<.05)
        if j >= (36 if a=='A' else 40):
            margin = np.zeros(511,int)
            for gap,weight in [(0,19),(1,1)]:
                cols = np.flatnonzero(loss==loss.min()+gap)
                margin += weight*(2*votes[:,cols].sum(1,dtype=int)-len(cols))
            assert q==available[abs(margin[available]).argmin()]
        available.remove(q)
        if j>=len(trace):
            loss += votes[q]!=y
    model = bytes(pool[loss.argmin(),1:])
    assert model.hex()==r['model'] and equivalent(model,gold)==r['exact']
    labels = bytes(run(model,w) for w in test)
    assert labels.hex()==r['labels'] and sum(x==y for x,y in zip(labels,truth))==r['correct']


seen = set()
with open('results/r332/tasks.jsonl') as f:
    seen.update(tuple(r['gold'][0]) for r in map(json.loads,f))
with (Path(sys.argv[1])/'tasks.jsonl').open() as f:
    for i,row in enumerate(map(json.loads,f)):
        key = row['key']
        assert key==(33401+i//512)*10000+i%512
        t,b = row['gold']
        assert tuple(t) not in seen
        seen.add(tuple(t))
        gold = t+[b]
        rng = random.Random(key+900000000)
        test = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
        truth = [run(gold,w) for w in test]
        check(dict(row['N'],bank=row['bank']),'A',key,gold,test,truth)
        bank = bytes.fromhex(row['bank'])
        pool = [bank[j+1:j+12] for j in range(0,len(bank),12)]
        prefix = row['RF']['trace'][:47]
        assert prefix[:36]==row['N']['trace'][:36]
        unused = sorted(set(range(511))-{q for q,y in prefix[:36]})
        random_tail = random.Random(key+326000000).sample(unused,12)
        assert [q for q,y in row['RF']['trace'][36:]]==random_tail
        noise = random.Random(key)
        for q,y in prefix:
            assert y==run(gold,words[q])^int(noise.random()<.05)
        flip = int(noise.random()<.05)
        losses = [sum(run(u,words[q])!=y for q,y in prefix) for u in pool]
        best = min(losses)
        leaders = [u for u,l in zip(pool,losses) if l==best]
        order = sorted(set(range(511))-{q for q,y in prefix})
        random.Random(key+333000000).shuffle(order)
        def margin(q):
            return abs(sum(2*run(u,words[q])-1 for u in leaders))
        target = min(order,key=margin)
        split = margin(target)<len(leaders)
        if not split:
            target = random_tail[-1]
        for policy,q in [('R',random_tail[-1]),('T',target)]:
            y = run(gold,words[q])^flip
            final = [l+(run(u,words[q])!=y) for u,l in zip(pool,losses)]
            full = pool[final.index(min(final))]
            frozen = min(leaders,key=lambda u:run(u,words[q])!=y)
            if full!=frozen:
                assert all(run(u,words[q])!=y for u in leaders)
                assert losses[pool.index(full)]==best+1 and run(full,words[q])==y
                assert not split or policy=='R'
            for rule,model in [('F',frozen),('A',full)]:
                rec = row[policy+rule]
                assert rec['trace']==prefix+[[q,y]]
                assert rec['model']==model.hex() and equivalent(model,gold)==rec['exact']
                labels = bytes(run(model,w) for w in test)
                assert rec['labels']==labels.hex()
                assert rec['correct']==sum(x==y for x,y in zip(labels,truth))
assert i==1535
print('Verified 1536 indexed banks, 7680 query traces and products, 983040 predictions')
