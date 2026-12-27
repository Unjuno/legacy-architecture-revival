import sys
import json
import random
from pathlib import Path
import numpy as np
sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
import r110_family_generalization as m

cat = m.build_catalog()
root = Path(sys.argv[1])
report = {}
bounds = []
for seed in range(17101,17104):
    rows = list(map(json.loads,(root/f'{seed}.jsonl').read_text().splitlines()))
    prior = list(map(json.loads,Path(f'results/r170/{seed-100}.jsonl').read_text().splitlines()))
    assert len(rows)==len(prior)==256
    hits = {n:[] for n in (16,64,256)}
    for i,(r,p) in enumerate(zip(rows,prior)):
        assert r['target']==p['target'] and r['chosen']==p['F']['chosen']
        assert r['key']==seed*1000+i
        t,a = cat[r['chosen']][:2]
        models = r['models']
        assert models['D']==[*t,a]
        sparse = models['S']
        assert len(sparse)==19 and sparse[-1]==a
        neural = np.array(models['N'])
        for h in range(4):
            assert neural[32+h]==(a>>h)&1
            for bit in (0,1):
                dest = t[2*h+bit]
                assert sparse[2*(1<<h)+bit]==1<<dest
                assert np.array_equal(neural[:32].reshape(2,4,4)[bit,h],np.eye(4)[dest])
        rng = random.Random(r['key'])
        rng.sample('DNS',3)
        old = random.Random(p['key']+500000000)
        seen = {''.join(old.choices('ab',k=64)) for _ in range(64)}
        for n in rng.sample([16,64,256],3):
            batch = r['batches'][str(n)]
            states = []
            while len(states)<64:
                w = ''.join(rng.choices('ab',k=n))
                if w in seen:
                    continue
                seen.add(w)
                u,v = 0,0
                trans,mask = cat[r['target']][:2]
                for ch in w:
                    u = t[2*u+(ch=='b')]
                    v = trans[2*v+(ch=='b')]
                states.append(((a>>u)&1,(mask>>v)&1))
            assert batch['outputs']==[x for x,y in states]
            hits[n].append(sum(x==y for x,y in states))
            orders = ['DNS','DSN','NDS','NSD','SDN','SND']
            rng.shuffle(orders)
            assert ''.join(orders)==batch['order']
            assert len(batch['ns'])==18 and min(batch['ns'])>0
    stats = report[seed] = {}
    ix = np.random.default_rng(seed).integers(256,size=(10000,256))
    shared = np.mean([s[0] for p in prior for s in p['F']['samples']])
    stats['shared_build_ns'] = shared
    for n in hits:
        block = stats[n] = dict(accuracy=sum(hits[n])/(64*256))
        averages = {}
        for arm in 'DNS':
            batches = [r['batches'][str(n)] for r in rows]
            elapsed = np.array([[x for k,x in zip(b['order'],b['ns']) if k==arm] for b in batches])
            averages[arm] = elapsed.mean(1)
            convert = np.mean([r['compile_ns'][arm] for r in rows])
            block[arm] = dict(ns=elapsed.mean(),range_ns=np.quantile(elapsed,[0,.5,1]).tolist(),
                              strings_per_s=64e9/elapsed.mean(),conversion_ns=convert,
                              projected_ms=[(shared+convert+j*elapsed.mean())/1e6 for j in (1,100,10000)])
        for control in 'NS':
            d,x = averages['D'],averages[control]
            ci = np.quantile(d[ix].sum(1)/x[ix].sum(1),[.025,.975])
            block['D/'+control] = [d.mean()/x.mean(),*ci]
            if n==64 and control=='N':
                bounds.append(ci)
report['decision'] = ('PASS' if all(u<=.5 for l,u in bounds) else
                      'FAIL' if all(l>.5 for l,u in bounds) else 'UNCERTAIN')
print(json.dumps(report,indent=2))
