"""Replay observed losses, question choices and likelihood votes independently."""
import json
from pathlib import Path
import random
import sys
import numpy as np

sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
from r239 import base, library, m, scan

lib = library(sys.argv[2])
rows = list(map(json.loads,(Path(sys.argv[1])/'runs.jsonl').open()))
replicate = sys.argv[3:]==["--r249"]
fresh = replicate or sys.argv[3:]==['--r242']
native = fresh or sys.argv[3:]==['--r240']
allocation = sys.argv[3:]==['--r241']
if allocation:
    native = True
    original = map(json.loads,open('results/r240/runs.jsonl'))
    merged = []
    for source,new in zip(original,rows,strict=True):
        assert source['key']==new['key']
        merged.append(dict(source,A=new['A']))
    rows = merged
assert len(rows)==768
if native:
    from r240 import excluded, panel, other
    seen = excluded()
    if fresh:
        if replicate:
            with open("results/r242/runs.jsonl") as old:
                seen.update(tuple(t["gold"][0]) for t in map(json.loads,old))
        with open('results/r240/runs.jsonl') as old:
            seen.update(tuple(t['gold'][0]) for t in map(json.loads,old))
        assert [r['key'] for r in rows]==[s*1000+i for s in (range(24901,24904) if replicate else range(24201,24204)) for i in range(256)]
    tasks,logs = rows, [dict(r['B'],key=r['key']) for r in rows]
else:
    assert sum(r['gate'] for r in rows)==208
    tasks,logs = [map(json.loads,(base/f'{s}.jsonl').open()) for s in ('tasks','acquired')]
for r,t,ref in zip(rows,tasks,logs,strict=True):
    key = r['key']
    assert key==t['key']==ref['key']
    assert r['gate']==(bytes.fromhex(ref['bank'])[1]==0)
    rng = random.Random(key)
    flips = [int(rng.random()<.05) for _ in range(48)]
    if native:
        topology = tuple(t['gold'][0])
        assert topology not in seen
        seen.add(topology)
        qs = panel+random.Random(key+1000000).sample(other,16)
        assert t['trace']==[[q,m.accepts(*t['gold'],m.WORDS[q])^z] for q,z in zip(qs,flips)]
    pool = scan(lib,t['trace'],0)
    cache = {}

    def predict(q):
        if q not in cache:
            state = np.zeros(1024,int)
            for bit in bin(q+1)[3:]:
                state = pool[np.arange(1024),1+2*state+int(bit)]
            cache[q] = (pool[:,11]>>state)&1
        return cache[q]

    loss = np.sum([predict(q)!=y for q,y in t['trace']+ref['trace']],axis=0)
    bits = np.array(random.Random(key+400000000).choices([0,1],k=256*70)+
                    random.Random(key+500000000).choices([0,1],k=64*70)).reshape(320,70)
    target = t['gold'][0]+[t['gold'][1]]
    labels = {}
    def outputs(model):
        k = tuple(model)
        if k not in labels:
            h = np.zeros(320,int)
            for b in bits.T:
                h = np.asarray(model)[2*h+b]
            labels[k] = (model[10]>>h)&1
        return labels[k]

    truth = outputs(target)[256:]
    short = {}
    for a in 'BA' if allocation or fresh else (('BRAWX' if r['gate'] else 'B') if native else 'BRAW'):
        log = r[a]
        initial = native and a=='B'
        current = pool[:,0].astype(int) if initial else loss.copy()
        rng = random.Random(key+2000000)
        assert len(log['trace'])==(0 if a=='B' and not native else 4)
        for j,(q,y) in enumerate(log['trace']):
            if a=='R':
                assert q==rng.randrange(511)
            else:
                ids = sorted(range(1024),key=current.__getitem__)[:16]
                for k in ids:
                    if k not in short:
                        h = np.zeros(511,int)
                        for p in range(1,511):
                            h[p] = pool[k,1+2*h[(p-1)//2]+(p-1)%2]
                        short[k] = (int(pool[k,11])>>h)&1
                v = np.array([short[k] for k in ids])
                weights = np.ones(16,dtype=int)
                if a in 'WX':
                    weights = np.array([19**(12-int(current[k]-current[ids[0]]))
                              if current[k]-current[ids[0]]<=12 else 0 for k in ids])
                yes = weights@v
                balance = np.minimum(yes,weights.sum()-yes)
                if a in 'ABX':
                    balance[v[0]==v[1]] = -1
                assert q==int(balance.argmax())
            assert y==m.accepts(*t['gold'],m.WORDS[q])^flips[(40 if initial else 44)+j]
            current += predict(q)!=y
        ids = [k for k in sorted(range(1024),key=current.__getitem__)[:16] if current[k]<=current.min()+12]
        assert ids==log['ids'] and current[ids].tolist()==log['errors']
        models = pool[ids,1:].tolist()
        votes = np.array([outputs(x) for x in models])
        weights = [19**int(current[ids[-1]]-current[k]) for k in ids]
        bank = bytes([len(ids),2*weights[0]>sum(weights)])+b''.join(
            bytes(x)+w.to_bytes(8,'little') for x,w in zip(models,weights))
        assert bank.ljust(306,b'\0').hex()==log['bank']
        yes = 2*(np.array(weights)@votes)
        teacher = np.where(yes==sum(weights),votes[0],yes>sum(weights))
        choice = int((votes[:,:256]!=teacher[:256]).sum(1).argmin())
        assert models[choice]==log['compiled']
        for label,p in zip('DAC',[votes[0],teacher,votes[choice]]):
            if native:
                assert bytes.fromhex(log[label+'_labels'])==bytes(p[256:].tolist())
            assert log[label]==int((p[256:]==truth).sum())
        assert log['C_exact']==(target==models[choice]) and log['D_exact']==(target==models[0])
print('Verified tasks:',len(rows),'eligible:',sum(r['gate'] for r in rows))
