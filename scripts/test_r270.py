"""Replay sampling, admission, observation losses and both selectors."""
from pathlib import Path
import random
import sys
from test_r250 import student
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
    tied = [i for i in ids if loss[i]==min(loss)]
    expected = {}
    if len(tied)>1:
        options = []
        for q in range(511):
            v = [run(t,bin(q+1)[3:]) for t in pool]
            if len({v[i] for i in tied})==2:
                options.append((q,abs(sum((2*b-1)*19**(max(loss)-e)
                                          for b,e in zip(v,loss)))))
        expected['target'] = min(options,key=lambda pair:pair[1])[0]
        expected['random'] = random.Random(key+800000000).choice(options)[0]
    for name in ('target','random','matched'):
        arm = x[name]
        trace = a['trace'].copy()
        updated = loss.copy()
        if expected:
            q = expected['random' if name=='random' else 'target']
            word = bin(q+1)[3:]
            flips = random.Random(key+600000000)
            y = run(target,word)^int([flips.random() for _ in range(5)][4]<.05)
            trace.append([q,y])
            updated = [v+int(run(t,word)!=y) for t,v in zip(pool,loss)]
        assert arm['trace']==trace and arm['loss']==updated
        idx = sorted(range(16),key=updated.__getitem__)
        table = pool[idx[0]]
        if name=='matched':
            idx = [i for i in idx if updated[i]<=min(updated)+12]
            weights = [19**(updated[idx[-1]]-updated[i]) for i in idx]
            bank = bytes(2)+table
            if 2*weights[0]<=sum(weights):
                bank = len(idx).to_bytes(2,'little')+sum(weights).to_bytes(8,'little')
                bank += b''.join(pool[i]+w.to_bytes(8,'little') for i,w in zip(idx,weights))
            assert arm['bank']==bank.hex()
            table = student(key,bank)
        else:
            assert not arm['bank']
        assert table.hex()==arm['table'] and arm['exact']==(target==table)
        assert count(table,target,70)==arm['hits']


root = Path(sys.argv[1])
seen = excluded()
for name in ('r240','r242','r249/tasks','r260','r261','r262','r263'):
    seen.update(tuple(r['gold'][0]) for r in records('results/'+name+'/runs.jsonl'))
for name in ('r265','r267','r269'):
    seen.update(tuple(r['gold'][0]) for r in records('results/'+name+'/screen.jsonl'))
attempts = records(root/'screen.jsonl')
selected = records(root/'selected.jsonl')
runs = records(root/'runs.jsonl')
for seed in range(27001,27004):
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
print('Verified 384 tasks and 1920 builds')
