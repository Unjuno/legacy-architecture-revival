"""Check legal moves by suffix feasibility and audit the blank executor."""
from functools import cache
import json
from pathlib import Path
import random
import sys
from test_r310 import equivalent,run


@cache
def legal(j,n):
    if j==10 or j//2>=n:
        return ()
    moves = []
    for v in range(min(n+1,5)):
        after = n+int(v==n)
        if (j==9 and after==5) or legal(j+1,after):
            moves.append(v)
    return tuple(moves)


def verify(scores,choices,prefix):
    assert len(scores)==len(choices)==10
    n = 1
    for j,p in enumerate(scores):
        assert len(p)==5 and all(0<=v<=1 for v in p)
        assert choices[j]==max(legal(j,n),key=p.__getitem__)
        assert prefix[j] in legal(j,n)
        n += int(prefix[j]==n)
    assert n==5


root = Path(sys.argv[1])
source = Path('results/r327_retry')
old = json.loads((source/'meta.json').read_text())
new = json.loads((root/'meta.json').read_text())
for before,after in zip(old['fits'],new['fits'],strict=True):
    for j,h in enumerate(after):
        assert before['heads']['P'+str(j)]['loss']==h['loss']
with (source/'tasks.jsonl').open() as f,(root/'tasks.jsonl').open() as g:
    for i,(r,row) in enumerate(zip(map(json.loads,f),map(json.loads,g),strict=True)):
        assert r['key']==row['key']
        t,b = r['gold']
        gold = t+[b]
        generated = bytes.fromhex(r['P']['model'])
        assert row['GG']==list(generated[:10]) and row['TT']==r['O']
        for a in 'GT':
            verify(row[a],row[a+'G'],generated)
            verify(row[a],row[a+'T'],t)
        model = bytes.fromhex(row['blank'])
        assert len(model)==11 and model[10]==generated[10]
        verify(row['scores'],model[:10],model)
        assert equivalent(model,gold)==row['exact']
        rng = random.Random(row['key']+900000000)
        words = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
        assert bytes(run(model,w) for w in words).hex()==row['labels']
        assert sum(run(gold,w)==run(generated,w) for w in words)==r['P']['correct']
assert i==1343
print('Verified 30 fit curves, 67200 choices, 1344 blank products and 172032 blank predictions')
