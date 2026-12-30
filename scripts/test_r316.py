"""Recompute all bank losses, policy steps and final labels independently."""
import json
from pathlib import Path
import random
import sys
import numpy as np
from test_r310 import equivalent,run

root = Path(sys.argv[1])
old = Path('results/r315')
scores = json.loads((old/'scores.json').read_text())
digests = [r['digest'] for p in map(json.loads,(old/'runs.jsonl').read_text().splitlines()) for r in p['F']['rows']]
with (old/'tasks.jsonl').open() as f, (root/'tasks.jsonl').open() as g:
    for i,(src,row) in enumerate(zip(map(json.loads,f),map(json.loads,g),strict=True)):
        key = src['key']
        assert key==row['key']==scores[i]['key'] and row['digest']==digests[i]
        edges,mask = src['gold']
        gold = edges+[mask]
        pool = np.frombuffer(bytes.fromhex(row['bank']),np.uint8).reshape(-1,12)
        t = pool[:,1:]
        h = np.zeros((511,len(t)),np.uint8)
        idx = np.arange(len(t))
        for q in range(1,511):
            h[q] = t[idx,2*h[(q-1)//2]+(q-1)%2]
        votes = (t[:,10]>>h)&1
        qs,ys = np.array(src['trace']).T
        initial = (votes[qs]!=ys[:,None]).sum(0)
        assert np.array_equal(initial,pool[:,0])
        assert row['sizes']==dict(N=int(sum(initial<=initial[0]+1)),W=len(pool))
        assert initial.max()<=initial[0]+2
        assert row['policies']['N']['steps']==src['steps']
        rng = random.Random(key+900000000)
        test = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
        truth = [run(gold,w) for w in test]
        for source in 'NW':
            n = row['sizes'][source]
            loss = initial.copy()
            available = sorted(set(range(511))-set(qs))
            random.Random(key+610000000).shuffle(available)
            noise = random.Random(key+620000000)
            steps = row['policies'][source]['steps']
            assert len(steps)==8
            for q,y,k in steps:
                best = loss[:n].min()
                margin = np.zeros(511,int)
                for level,scale in [(best,19),(best+1,1)]:
                    cols = np.flatnonzero(loss[:n]==level)
                    margin += scale*(2*votes[:,cols].sum(1,dtype=int)-len(cols))
                assert q==available.pop(abs(margin[available]).argmin())
                w = bin(q+1)[3:].translate(str.maketrans('01','ab'))
                assert y==run(gold,w)^int(noise.random()<.05)
                loss += votes[q]!=y
                assert k==loss[:n].argmin()
            for a,size in row['sizes'].items():
                rec = row['results'][a+source]
                k = loss[:size].argmin()
                model = bytes(t[k])
                assert rec['index']==k and equivalent(model,gold)==(rec['reason']=='exact')
                assert rec['correct']==sum(run(model,w)==y for w,y in zip(test,truth))
                pos = row['position']
                if pos<size:
                    assert list(t[pos])==gold
                    assert rec['reason']==('exact' if pos==k else 'tie' if loss[pos]==loss[k] else 'beaten')
                else:
                    assert not (t[:size]==gold).all(1).any()
                    assert rec['reason']==('cap' if pos==1024 else 'tier')
        assert row['results']['NN']['correct']==scores[i]['correct']
        assert (row['results']['NN']['reason']=='exact')==scores[i]['exact']
assert i==1151
print('Verified 1152 shortlist digests, 18432 question choices and 4608 products')
