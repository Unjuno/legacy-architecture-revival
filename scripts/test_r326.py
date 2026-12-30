"""Check product languages, fixed reranking, noise and fitted masks."""
from itertools import product
import json
from pathlib import Path
import random
import sys
from test_r310 import run,equivalent,fit

words = [''.join(w) for n in range(9) for w in product('ab',repeat=n)]
root = Path(sys.argv[1])
with open('results/r324/tasks.jsonl') as f,(root/'tasks.jsonl').open() as g:
    source = (r for i,r in enumerate(map(json.loads,f)) if i%512<64)
    for i,(old,r) in enumerate(zip(source,map(json.loads,g),strict=True)):
        key = r['key']
        assert key==old['key'] and r['gold']==old['gold']
        t,b = r['gold']
        gold = t+[b]
        rng = random.Random(key+900000000)
        test = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
        truth = [run(gold,w) for w in test]
        assert r['A']['trace']==old['A']['trace']
        assert r['A']['C']['model']==old['A']['model']
        assert r['F']['trace'][:36]==r['A']['trace'][:36]
        bank = bytes.fromhex(old['A']['bank'])
        def score(t):
            return sum(run(t,words[q])!=y for q,y in r['F']['trace'])
        assert min((bank[j+1:j+12] for j in range(0,len(bank),12)),key=score).hex()==r['F']['C']['model']
        for supplier in 'FA':
            group = r[supplier]
            rng = random.Random(key)
            assert len(set(q for q,y in group['trace']))==len(group['trace'])==48
            examples = []
            for q,y in group['trace']:
                assert y==run(gold,words[q])^int(rng.random()<.05)
                examples.append(([int(c=='b') for c in words[q]],y))
            assert group['G']['starts'][0]==group['D']['model'][:20]
            assert group['G']['starts'][1:]==group['U']['starts'][1:]
            for arm in 'CDGU':
                rec = group[arm]
                model = bytes.fromhex(rec['model'])
                assert len(model)==11 and max(model[:10])<5 and model[10]<32
                if arm in 'GU':
                    assert fit(model,examples)==(rec['loss'],model[10])
                    assert len(rec['path'])==8
                assert equivalent(model,gold)==rec['exact']
                labels = bytes(run(model,w) for w in test)
                assert labels.hex()==rec['labels']
                assert sum(x==y for x,y in zip(labels,truth))==rec['correct']
assert i==191
print('Verified 384 logs, 1536 DFA products and 196608 predictions')
