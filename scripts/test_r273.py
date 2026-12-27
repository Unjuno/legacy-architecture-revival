"""Independent scalar replay of evidence, eligibility, banks and results."""
import random
import sys
from pathlib import Path
from test_r250 import student
from test_r266 import records, run, count

sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
from r263 import excluded, five_targets


def check(r):
    key = r['key']
    e = r['evidence']
    target = bytes((*r['gold'][0],r['gold'][1]))
    raw = bytes.fromhex(e['final'])
    assert len(raw)==192
    tables = [raw[i+1:i+12] for i in range(0,192,12)]
    assert len(set(tables))==16
    costs = [0]*16
    assert 48<=len(e['trace'])<=52
    for phase,offset in [('trace',0),('extra',600000000)]:
        rng = random.Random(key+offset)
        if phase=='extra':
            assert costs==sorted(costs)==list(raw[::12])
            assert len(e[phase])==(4 if costs[0]==costs[1] else 0)
        for q,y in e[phase]:
            assert 0<=q<511
            word = bin(q+1)[3:]
            assert run(target,word)^int(rng.random()<.05)==y
            if phase=='extra':
                weights = [19**(max(costs)-c) for c in costs]
                def margin(i):
                    bits = bin(i+1)[3:]
                    return abs(sum(w*(2*run(t,bits)-1) for t,w in zip(tables,weights)))
                assert q==min(range(511),key=margin)
            costs = [c+int(run(t,word)!=y) for t,c in zip(tables,costs)]
    assert costs==e['loss']
    ids = sorted(range(16),key=costs.__getitem__)
    ids = [i for i in ids if costs[i]<=min(costs)+12]
    weights = [19**(costs[ids[-1]]-costs[i]) for i in ids]
    first = tables[ids[0]]
    if 2*weights[0]>sum(weights):
        bank = bytes(2)+first
    else:
        bank = len(ids).to_bytes(2,'little')+sum(weights).to_bytes(8,'little')
        bank += b''.join(tables[i]+w.to_bytes(8,'little') for i,w in zip(ids,weights))
    compiled = student(key,bank)
    for name in ('reference','grouped','direct'):
        x = r[name]
        t = first if name=='direct' else compiled
        assert x['bank']==('' if name=='direct' else bank.hex())
        assert x['table']==t.hex() and x['exact']==(target==t)
        assert x['hits']==count(t,target,70) and sum(x['ns'])==x['total_ns']


seen = excluded()
for name in ('r240','r242','r249/tasks','r260','r261','r262','r263'):
    seen.update(tuple(r['gold'][0]) for r in records('results/'+name+'/runs.jsonl'))
for name in ('r265','r267','r269','r270'):
    seen.update(tuple(r['gold'][0]) for r in records('results/'+name+'/screen.jsonl'))
rows = records(Path(sys.argv[1])/'runs.jsonl')
for seed in range(27301,27304):
    stream = five_targets(seed,seen)
    for i in range(512):
        t,mask = next(stream)
        r = next(rows)
        assert r['key']==seed*10000+i and r['gold']==[list(t),mask]
        arms = ['reference','grouped','direct']
        j = (seed+i)%3
        assert r['order']==arms[j:]+arms[:j]
        check(r)
assert next(rows,None) is None
print('Verified all 4608 builds')
