"""Scalar teacher, independent product traversal and full bank loss."""
import gzip
import json
from pathlib import Path
import random
import sys
import numpy as np
from test_r350 import votes
from test_r310 import run,equivalent


def audit(root,*,fresh=False,shared=42,first_seed=38501,bank_only=False):
    stats = {a:dict(exact=0,correct=0,gains=0,losses=0,changed_trace=0) for a in 'BHS'}
    with gzip.open(root/'tasks.jsonl.gz') as f, gzip.open('results/r381/tasks.jsonl.gz') as g:
        seen = set()
        for n,(line,original) in enumerate(zip(f,g,strict=True),1):
            row,ref = map(json.loads,(line,original))
            key = row['key']
            if fresh:
                seen.add(tuple(ref['gold'][0]))
                ref = dict(row,F=dict(next(z for z in row['runs'] if z['arm']=='B'),pool=row['pool']))
                assert key==(first_seed+(n-1)//128)*10000+(n-1)%128
            else:
                assert key==ref['key']
            assert len(row['runs'])==9
            old = ref['F']
            gold = ref['gold'][0]+[ref['gold'][1]]
            bank = np.frombuffer(bytes.fromhex(old['pool']),np.uint8).reshape(1024,12)
            pred = votes(bank[:,1:])
            rng = random.Random(key+981000000)
            test = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
            truth = bytes(run(gold,x) for x in test)
            for a,s in stats.items():
                trials = [z for z in row['runs'] if z['arm']==a]
                assert [z['rep'] for z in trials]==[0,1,2]
                z = trials[0]
                assert all(t[k]==z[k] for t in trials for k in
                           ('model','trace','labels','cost','visits','exact','correct','index','upper'))
                model = bytes.fromhex(z['model'])
                assert equivalent(model,gold)==z['exact']
                labels = bytes(run(model,x) for x in test)
                assert labels.hex()==z['labels']
                assert sum(x==y for x,y in zip(labels,truth))==z['correct']
                trace = z['trace']
                if fresh and a=='H':
                    assert trace[:shared]==old['trace'][:shared]
                assert trace[:36]==old['trace'][:36] and len(set(q for q,y in trace))==48
                noise = random.Random(key)
                cost = 0
                loss = np.zeros(1024,np.int64)
                for q,y in trace:
                    assert 0<=q<511
                    x = bin(q+1)[3:].replace('0','a').replace('1','b')
                    assert y==run(gold,x)^(noise.random()<(.09 if len(x)>=7 else .01))
                    w = ref['w'][len(x)]
                    cost += w*(run(model,x)!=y)
                    loss += w*(pred[q]!=y)
                assert cost==z['cost']<=z['upper']==loss.min() and z['index']==loss.argmin()
                if bank_only and a!="B":
                    assert trace==old["trace"] and z["visits"]==z["leaves"]==0
                    winners = bank[np.flatnonzero(loss==cost),1:]
                    assert model==(bytes(winners[0]) if a=="H" else min(map(bytes,winners)))
                s['exact']+=z['exact']
                s['correct']+=z['correct']
                s['gains']+=z['exact'] and not old['exact']
                s['losses']+=old['exact'] and not z['exact']
                s['changed_trace']+=trace!=old['trace']
    assert n==384
    if fresh:
        with gzip.open(root/'tasks.jsonl.gz') as f:
            graphs = {tuple(r['gold'][0]) for r in map(json.loads,f)}
        assert len(graphs)==384 and graphs.isdisjoint(seen)
    return stats


if __name__=='__main__':
    print(json.dumps(audit(Path(sys.argv[1])),indent=2))
