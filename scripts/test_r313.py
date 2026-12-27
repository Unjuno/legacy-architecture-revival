"""Independent nested frontier, observation, split and deployment checks."""
import itertools
import json
from pathlib import Path
import random
import sys
import numpy as np

words = [''.join(x) for n in range(9) for x in itertools.product('ab',repeat=n)]
with np.load('results/r181/train.npz') as z:
    seen = set(map(tuple,z['y'][:,:50].reshape(-1,10,5).argmax(2)))
for path in ['r282_retry/runs','r285/inputs','r286/B/inputs','r291/tasks',
             'r292/tasks','r293/tasks','r294/tasks','r222/tasks','r298/tasks','r300/tasks']:
    with open('results/'+path+'.jsonl') as src:
        seen.update(tuple(r['gold'][0]) for r in map(json.loads,src))
for seed in range(22601,22604):
    seen.update(tuple(t) for t,b in json.loads(Path(f'results/r226/{seed}.json').read_text())['tasks'])

from test_r310 import candidates,equivalent,run


def audit(r):
    parents = [list(bytes.fromhex(t)) for t in r['starts']]
    expanded = set()
    evaluated = set()
    best = 49
    qs,ys = np.array(r['trace']).T
    idx = np.arange(164)
    states = np.zeros((511,164),np.uint8)
    assert len(r['path'])==64
    for j,moves in enumerate(r['path'],1):
        expanded.update(map(bytes,parents))
        pool = [bytes(t) for p in parents for t in candidates(p)]
        evaluated.update(pool)
        table = np.array([list(t) for t in pool],np.uint8)
        for depth in range(8):
            lo = (1<<depth)-1
            hi = 2*lo+1
            for bit in (0,1):
                states[hi+bit:2*hi+1:2] = table[idx,2*states[lo:hi]+bit]
        ends = states[qs]
        votes = np.array([((ends==s)*(2*ys-1)[:,None]).sum(0) for s in range(5)])
        costs = (ys.sum()-np.maximum(0,votes).sum(0)).tolist()
        for k,loss in enumerate(costs):
            if loss<best:
                best = loss
                mask = sum(1<<s for s in range(5) if votes[s,k]>0)
                model = pool[k]+bytes([mask])
        first = {t:k for k,t in reversed(list(enumerate(pool))) if t not in expanded}
        assert moves==sorted(first.values(),key=lambda k:(costs[k],k))[:4]
        parents = [list(pool[k]) for k in moves]
        if j in (8,16,32,64):
            arm = r['arms'][str(j)]
            assert (arm['loss'],arm['model'],arm['distinct'])==(best,model.hex(),len(evaluated))


with (Path(sys.argv[1])/'tasks.jsonl').open() as src:
    for i,r in enumerate(map(json.loads,src)):
        key = r['key']
        assert key==(31301+i//128)*1000+i%128
        t,b = r['gold']
        assert tuple(t) not in seen
        seen.add(tuple(t))
        gold = t+[b]
        rng = random.Random(key)
        assert len({q for q,y in r['trace']})==48
        for q,y in r['trace'][:40]:
            assert y==run(gold,words[q])^int(rng.random()<.05)
        for a in 'IA':
            noise = random.Random(key+620000000)
            steps = r['arms'][a]['steps']
            assert len(steps)==8
            qs = {q for q,y in r['trace'][:40]}
            for s in steps:
                assert s['q'] not in qs
                qs.add(s['q'])
                assert s['y']==run(gold,words[s['q']])^int(noise.random()<.05)
            if a=='I':
                assert [[s['q'],s['y']] for s in steps]==r['trace'][40:]
        rng = random.Random(key+900000000)
        test = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
        truth = [run(gold,w) for w in test]
        for arm in r['arms'].values():
            model = bytes.fromhex(arm['model'])
            assert equivalent(model,gold)==arm['exact']
            labels = bytes(run(model,w) for w in test)
            assert labels.hex()==arm['labels']
            assert sum(x==y for x,y in zip(labels,truth))==arm['correct']
        audit(r)
assert i==383
print('Verified 384 splits and transcripts, 24576 rounds, 2304 products and 294912 labels')
