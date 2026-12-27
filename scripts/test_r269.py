"""Replay sampling, admission, observation losses and both selectors."""
from pathlib import Path
import random
import sys
from test_r266 import records, run, check, count

sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
from r263 import excluded, five_targets


def verify(r,x):
    key = r['key']
    raw = bytes.fromhex(r['short']['final'])
    pool = [raw[i+1:i+12] for i in range(0,192,12)]
    rng = random.Random(key)
    target = bytes((*r['gold'][0],r['gold'][1]))
    costs = [0]*16
    for q,y in r['short']['trace']:
        word = bin(q+1)[3:]
        assert run(target,word)^int(rng.random()<.05)==y
        costs = [c+int(run(t,word)!=y) for t,c in zip(pool,costs)]
    assert costs==sorted(costs)==list(raw[::12])
    weights = [19**(max(costs)-v) for v in costs if v<=min(costs)+12]
    assert sum(weights)>=2*weights[0] and len(weights)==r['short']['n']
    check(r,x,('active',))
    a,d = x['active'],x['direct']
    assert a['trace']==d['trace'] and a['loss']==d['loss']
    loss = d['loss']
    ids = sorted(range(16),key=loss.__getitem__)
    t = pool[ids[0]]
    assert t.hex()==d['table'] and not d['bank']
    assert d['hits']==count(t,target,70) and d['exact']==(t==target)
    ids = [i for i in ids if loss[i]<=min(loss)+12]
    w = [19**(loss[ids[-1]]-loss[i]) for i in ids]
    raw = random.Random(key+500000000).choices([0,1],k=4480)
    predictions = {k:bytearray() for k in 'jdc'}
    truth = bytearray()
    for j in range(0,len(raw),70):
        word = raw[j:j+70]
        truth.append(run(target,word))
        predictions['d'].append(run(t,word))
        predictions['c'].append(run(bytes.fromhex(a['table']),word))
        margin = sum(v*(2*run(pool[i],word)-1) for i,v in zip(ids,w))
        predictions['j'].append(margin>0 if margin else predictions['d'][-1])
    assert x['held']==dict(truth=truth.hex(),labels={k:v.hex() for k,v in predictions.items()})


root = Path(sys.argv[1])
seen = excluded()
for name in ('r240','r242','r249/tasks','r260','r261','r262','r263'):
    seen.update(tuple(r['gold'][0]) for r in records('results/'+name+'/runs.jsonl'))
for name in ('r265','r267'):
    seen.update(tuple(r['gold'][0]) for r in records('results/'+name+'/screen.jsonl'))
attempts = records(root/'screen.jsonl')
selected = records(root/'selected.jsonl')
runs = records(root/'runs.jsonl')
for seed in range(26901,26904):
    stream = five_targets(seed,seen)
    kept = 0
    for i in range(8000):
        t,mask = next(stream)
        a = next(attempts)
        assert a['key']==seed*10000+i and a['gold']==[list(t),mask]
        if a['n']:
            r = next(selected)
            assert a['key']==r['key'] and a['gold']==r['gold'] and a['n']==r['short']['n']
            verify(r,next(runs))
            kept += 1
            if kept==128:
                break
    assert kept==128
assert all(next(it,None) is None for it in (attempts,selected,runs))
print('Verified 384 paired builds and 24576 held-out words')
