"""Verify nested observations, candidate voting, hard compilation and predictions."""
import hashlib
import json
from pathlib import Path
import random
import sys

import numpy as np

sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
from active_policy import policy
from r233 import old, m, library, scan, budgets, arms

root = Path(sys.argv[1])
lib = library(sys.argv[2])
rows = map(json.loads,(root/'runs.jsonl').open())
tasks = map(json.loads,(old/'tasks.jsonl').open())
refs = map(json.loads,(old/'acquired.jsonl').open())
with (root/'scores.jsonl').open('x') as fh:
    for i,(r,t,ref) in enumerate(zip(rows,tasks,refs,strict=True)):
        key = r['key']
        assert key==t['key']==ref['key']==(23201+i//256)*1000+i%256
        pool = scan(lib,t['trace'],0)
        assert hashlib.sha256(pool.tobytes()).hexdigest()==ref['digest']
        rng = random.Random(key)
        noise = [int(rng.random()<.05) for _ in range(56)]

        def answer(q,j):
            return m.accepts(*t['gold'],m.WORDS[q])^noise[40+j]

        check = policy(pool.astype(int),'active',None,answer,16)
        assert list(map(list,check['trace']))==r['extra']
        words = []
        for offset,count in [(400000000,256),(500000000,64)]:
            raw = ''.join(random.Random(key+offset).choices('ab',k=70*count))
            words.extend(raw[j:j+70] for j in range(0,len(raw),70))
        assert len(set(words))==320
        truth = np.array([m.accepts(*t['gold'],w) for w in words[256:]])
        ids = sorted(set(k for n in budgets for k in r[str(n)]['ids']))
        tables = pool[ids,1:]
        bits = (np.frombuffer(''.join(words).encode(),np.uint8)==98).reshape(-1,70)
        h = np.zeros((len(tables),320),int)
        for b in bits.T:
            h = tables[np.arange(len(tables))[:,None],2*h+b]
        predictions = ((tables[:,10,None]>>h)&1).astype(int)
        loss = pool[:,0].astype(int)
        score = dict(key=key)
        for n in range(40,57):
            if n>40:
                q,y = r['extra'][n-41]
                state = np.zeros(len(pool),int)
                for bit in bin(q+1)[3:]:
                    state = pool[np.arange(len(pool)),1+2*state+int(bit)]
                loss += ((pool[:,11]>>state)&1)!=y
            if n not in budgets:
                continue
            log = r[str(n)]
            order = [j for j in sorted(range(len(pool)),key=loss.__getitem__)[:16]
                     if loss[j]<=loss.min()+12]
            assert order==log['ids'] and log['errors']==loss[order].tolist()
            weights = [19**int(loss[order[-1]]-loss[k]) for k in order]
            bank = bytes.fromhex(log['bank'])
            assert len(bank)==306 and bank[0]==len(order) and bank[1]==(2*weights[0]>sum(weights))
            for j,k in enumerate(order):
                pos = 2+19*j
                assert bank[pos:pos+11]==pool[k,1:].tobytes()
                assert int.from_bytes(bank[pos+11:pos+19],'little')==weights[j]
            votes = predictions[np.searchsorted(ids,order)]
            yes = 2*(np.array(weights)@votes)
            teacher = np.where(yes==sum(weights),votes[0],yes>sum(weights))
            winner = int((votes[:,:256]!=teacher[:256]).sum(1).argmin())
            assert pool[order[winner],1:].tolist()==log['compiled']
            target = t['gold'][0]+[t['gold'][1]]
            s = score[n] = dict(majority=bank[1],changed=int(winner!=0),
                D_exact=pool[order[0],1:].tolist()==target,C_exact=log['compiled']==target)
            for a,pred in zip(arms,(votes[0],teacher,votes[winner])):
                assert np.packbits(pred[256:]).tobytes().hex()==log['outputs'][a]
                times = [v for name,v in log['samples'] if name==a]
                assert len(times)==3 and min(times)>0
                s[a] = [float(np.mean(pred[256:]==truth)),float(np.mean(times)/16)]
        print(json.dumps(score),file=fh)
    assert i==767
print('768 traces and 7680 banks, compilations and three-route outputs verified')
