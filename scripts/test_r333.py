"""Independent scalar replay of both frozen selection rules."""
from itertools import product
import json
from pathlib import Path
import random
import sys
from test_r310 import run,fit,equivalent

bits = [w for n in range(9) for w in product((0,1),repeat=n)]
words = [''.join('ab'[i] for i in w) for w in bits]
root = Path(sys.argv[1])
with open('results/r332/tasks.jsonl') as f,(root/'tasks.jsonl').open() as g:
    for i,(r,row) in enumerate(zip(map(json.loads,f),map(json.loads,g),strict=True)):
        key = row['key']
        assert key==r['key']
        t,b = r['gold']
        gold = t+[b]
        trace = r['trace'][:47]
        default,label = r['trace'][47]
        flip = label^run(gold,words[default])
        rng = random.Random(key+900000000)
        test = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
        truth = [run(gold,w) for w in test]
        examples = [(bits[q],y) for q,y in trace]
        for source in 'WI':
            if source=='W':
                data = bytes.fromhex(row['bank'])
                bank = [data[j:j+11] for j in range(0,len(data),11)]
                assert len(bank)==len(set(bank))==512
                scores = [fit(t,examples) for t in bank]
                assert all(mask==t[-1] for (_,mask),t in zip(scores,bank))
                loss = [s[0] for s in scores]
                assert loss==sorted(loss)
            else:
                data = bytes.fromhex(r['I']['bank'])
                bank = [data[j+1:j+12] for j in range(0,len(data),12)]
                loss = [sum(run(t,words[q])!=y for q,y in trace) for t in bank]
            best = min(loss)
            tied = [t for t,v in zip(bank,loss) if v==best]
            order = sorted(set(range(511))-{q for q,y in trace})
            random.Random(key+333000000).shuffle(order)
            def margin(q):
                return abs(sum(2*run(t,words[q])-1 for t in tied))
            candidate = min(order,key=margin)
            if margin(candidate)==len(tied):
                candidate = default
            for a,q in [('R',default),('T',candidate)]:
                rec = row[source+a]
                y = run(gold,words[q])^flip
                assert rec['reply']==[q,y] and rec['ties']==len(tied)
                model = min(tied,key=lambda t:run(t,words[q])!=y)
                assert rec['model']==model.hex() and rec['exact']==equivalent(model,gold)
                labels = bytes(run(model,w) for w in test)
                assert rec['labels']==labels.hex()
                assert rec['correct']==sum(x==y for x,y in zip(labels,truth))
assert i==383
print('Verified 768 banks, 1536 replies and products, 196608 predictions')
