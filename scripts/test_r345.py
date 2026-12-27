"""Replay search paths and independently score final machines and target."""
import gzip
import json
from pathlib import Path
import random
import sys
from test_r310 import audit, equivalent, run

root = Path(sys.argv[1])
n = 0
with gzip.open('results/r343/tasks.jsonl.gz','rt') as f,(root/'tasks.jsonl').open() as g:
    for i,s in enumerate(map(json.loads,f)):
        t,b = s['gold']
        gold = t+[b]
        bank = bytes.fromhex(s['pool'])
        present = any(bank[j+1:j+12]==bytes(gold) for j in range(0,len(bank),12))
        if i%1024>=256 and present:
            continue
        r = json.loads(next(g))
        n += 1
        assert r['key']==s['key'] and r['present']==present and r['primary']==(i%1024<256)
        trace = s['D']['trace']
        examples = [(list(map(int,bin(q+1)[3:])),y) for q,y in trace]
        def score(t):
            total = 0
            for bits,y in examples:
                h = 0
                for bit in bits:
                    h = t[2*h+bit]
                total += ((t[10]>>h)&1)!=y
            return total
        assert r['B']['model']==s['D']['model']
        assert r['X']['errors']==r['X']['minimum']<=min(score(gold),r['B']['errors'])
        expected = 'X' if r['X']['errors']<r['B']['errors'] else 'B'
        assert r['R']['model']==r[expected]['model']
        assert r['G']['starts'][0]==r['A']['model'][:20]
        assert r['G']['starts'][1:]==r['U']['starts'][1:]
        rng = random.Random(r['key']+945000000)
        test = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
        truth = [run(gold,w) for w in test]
        cache = {}
        for a in 'BRXAGUK':
            rec = r[a]
            model = bytes.fromhex(rec['model'])
            assert len(model)==11 and max(model[:10])<5 and model[10]<32
            assert rec['errors']==score(model)
            if a in 'GUK':
                audit(rec,list(map(bytes.fromhex,rec['starts'])),'W',examples,cache,gold,test,truth)
            else:
                assert equivalent(model,gold)==rec['exact']
                labels = bytes(run(model,w) for w in test)
                assert labels.hex()==rec['labels']
                assert rec['correct']==sum(x==y for x,y in zip(labels,truth))
    assert not g.read()
print('Verified',n,'tasks,',n*3,'searches,',n*7,'products and',n*7*128,'labels')
