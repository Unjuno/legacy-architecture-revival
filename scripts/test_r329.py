"""Independent legality, partial majority, final selection and product audit."""
from functools import cache
from itertools import product
import json
import math
from pathlib import Path
import random
import sys
from test_r310 import equivalent,run

words = [w for n in range(9) for w in product((0,1),repeat=n)]


@cache
def moves(j,n):
    if j==10 or j//2>=n:
        return ()
    return tuple(v for v in range(min(5,n+1))
                 if (j==9 and max(n,v+1)==5) or moves(j+1,max(n,v+1)))


def fit(t,examples,marginal=False):
    counts = [[0,0] for _ in range(5)]
    for w,y in examples:
        h = 0
        for bit in w:
            k = 2*h+bit
            if k>=len(t):
                break
            h = t[k]
        else:
            counts[h][y] += 1
    if marginal:
        unresolved = len(examples)-sum(map(sum,counts))
        prob = .5**unresolved
        for a,b in counts:
            prob *= (.95**a*.05**b+.95**b*.05**a)/2
        return -math.log(prob),None
    return sum(map(min,counts)),sum(1<<j for j,(a,b) in enumerate(counts) if b>a)


extended = '--evidence' in sys.argv
offset = 128 if extended else 0
root = Path(sys.argv[1])
source = Path('results/r327_retry')
with (source/'tasks.jsonl').open() as f,(root/'tasks.jsonl').open() as g:
    subset = (r for i,r in enumerate(map(json.loads,f)) if offset<=i%448<offset+128)
    for i,(r,row) in enumerate(zip(subset,map(json.loads,g),strict=True)):
        assert row['key']==r['key']
        rng = random.Random(r['key']+900000000)
        test = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
        t,b = r['gold']
        gold = t+[b]
        truth = [run(gold,w) for w in test]
        examples = [(words[q],y) for q,y in r['trace']]
        scores = {}
        for a in ('CHBG' if extended else 'RLCH'):
            cache_scores = {} if a in 'BG' else scores
            rec = row[a]
            parents = [b'']
            assert len(rec['history'])==len(rec['counts'])==10
            for j,raw in enumerate(rec['history']):
                pool = {p+bytes([v]) for p in parents for v in moves(j,len({0,*p}))}
                assert len(pool)==rec['counts'][j]
                data = bytes.fromhex(raw)
                parents = [data[k:k+j+1] for k in range(0,len(data),j+1)]
                assert len(parents)==len(set(parents))==min(32,len(pool))
                assert set(parents)<=pool
                if a in 'CHBG' or j==9:
                    marginal = a in 'BG' and j<9
                    if j==9:
                        cache_scores = scores
                    for p in pool:
                        if p not in cache_scores:
                            cache_scores[p] = fit(p,examples,marginal)
                    expected = sorted(cache_scores[p][0] for p in pool)[:32]
                    assert all(abs(cache_scores[p][0]-v)<1.01e-9
                               for p,v in zip(parents,expected,strict=True))
            model = parents[0]+bytes([scores[parents[0]][1]])
            assert model.hex()==rec['model'] and equivalent(model,gold)==rec['exact']
            labels = bytes(run(model,w) for w in test)
            assert labels.hex()==rec['labels']
            assert sum(x==y for x,y in zip(labels,truth))==rec['correct']
assert i==383
print('Verified 15360 frontiers, 1536 products and 196608 predictions')
