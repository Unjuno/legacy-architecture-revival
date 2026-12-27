"""Recompute the adaptive transcript with scalar string execution."""
from pathlib import Path
import itertools
import json
import random
import sys


def accept(t,x):
    h = 0
    for ch in x:
        h = t[2*h+int(ch=='b')]
    return (t[10]>>h)&1


words = [''.join(x) for n in range(9) for x in itertools.product('ab',repeat=n)]
with open('results/r294/tasks.jsonl') as a,open('results/r295/tasks.jsonl') as b, \
        (Path(sys.argv[1])/'tasks.jsonl').open() as c:
    for i,(src,old,row) in enumerate(zip(*[map(json.loads,f) for f in (a,b,c)],strict=True)):
        key = row['key']
        assert key==src['key']==old['key']==(29401+i//128)*1000+i%128
        target = bytes(src['gold'][0]+[src['gold'][1]])
        rng = random.Random(key+900000000)
        test = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
        truth = bytes(accept(target,x) for x in test)
        assert truth.hex()==old['truth']
        for p in 'EL':
            raw = bytes.fromhex(old[p]['ties'])
            pool = [raw[j:j+11] for j in range(0,len(raw),11)]
            votes = [bytes(accept(t,x) for x in words) for t in pool]
            for mode in 'RD':
                loss = [0]*len(pool)
                used = {q for q,_ in src['trace']}
                avail = [q for q in range(511) if q not in used]
                random.Random(key+610000000).shuffle(avail)
                rng = random.Random(key+620000000)
                steps = row[p+mode]['steps']
                assert len(steps)==8
                for n,r in enumerate(steps,1):
                    best = min(loss)
                    top = [v for v,l in zip(votes,loss) if l==best]
                    q = avail[0]
                    if mode=='D' and len(top)>1:
                        q = min(avail,key=lambda k:abs(sum(2*v[k]-1 for v in top)))
                    avail.remove(q)
                    y = accept(target,words[q])^int(rng.random()<.05)
                    loss = [l+(v[q]!=y) for v,l in zip(votes,loss)]
                    idx = loss.index(min(loss))
                    assert (q,y,idx)==(r['q'],r['y'],r['index'])
                    if n in (1,4,8):
                        labels = bytes(accept(pool[idx],x) for x in test)
                        assert r['exact']==(pool[idx]==target)
                        assert labels.hex()==r['labels']
                        assert sum(u==v for u,v in zip(labels,truth))==r['correct']
assert i==383
print('Verified 12288 answers and choices and 4608 evaluation vectors')
