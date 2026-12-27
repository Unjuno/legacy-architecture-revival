"""Independent split, observation, product and output audit."""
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
             'r292/tasks','r293/tasks','r294/tasks','r222/tasks','r298/tasks','r300/tasks','r313/tasks']:
    with open('results/'+path+'.jsonl') as src:
        seen.update(tuple(r['gold'][0]) for r in map(json.loads,src))
for seed in range(22601,22604):
    seen.update(tuple(t) for t,b in json.loads(Path(f'results/r226/{seed}.json').read_text())['tasks'])

from test_r310 import equivalent,run

root = Path(sys.argv[1])
assert len(seen)==json.loads((root/'meta.json').read_text())['excluded']
pairs = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
assert len(pairs)==18
score = []
for i,r in enumerate(map(json.loads,(root/'tasks.jsonl').read_text().splitlines())):
    pair = pairs[i//64]
    assert pair['order']==''.join(list(itertools.permutations('NPF'))[(i//64)%6])
    key = r['key']
    assert key==(31501+i//384)*1000+i%384
    t,b = r['gold']
    assert tuple(t) not in seen
    seen.add(tuple(t))
    gold = t+[b]
    for a in 'NPF':
        seq = pair[a]
        assert len(seq['rows'])==64 and seq['setup']>0 and seq['peak']*1024>seq['capacity']>0
        task = seq['rows'][i%64]
        assert task['key']==key and task['digest']==pair['F']['rows'][i%64]['digest']
        assert min(task[k] for k in ('scan','observe','active','execute'))>0
    qs = set()
    for seed,trace,n in [(key,r['trace'],40),(key+620000000,r['steps'],8)]:
        rng = random.Random(seed)
        assert len(trace)==n
        for q,y,*rest in trace:
            assert 0<=q<511 and q not in qs
            qs.add(q)
            assert y==run(gold,words[q])^int(rng.random()<.05)
    model = bytes.fromhex(r['model'])
    assert len(model)==11 and max(model[:10])<5 and 0<model[10]<31
    rng = random.Random(key+900000000)
    test = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
    labels = bytes(run(model,x) for x in test)
    assert labels.hex()==r['labels']
    score.append(dict(key=key,exact=equivalent(model,gold),
                      correct=sum(run(gold,x)==y for x,y in zip(test,labels))))
assert len(score)==1152
print('Verified 1152 graphs, 55296 observations and 147456 predictions')
if not (root/'scores.json').exists():
    (root/'scores.json').write_text(json.dumps(score))
else:
    assert score==json.loads((root/'scores.json').read_text())
