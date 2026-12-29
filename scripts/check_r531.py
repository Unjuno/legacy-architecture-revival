"""Independent exhaustive permutation and signed rank replay."""
import itertools
import json
import math
from pathlib import Path
import random
import numpy as np

root = Path('results/r531')
pool = np.array(list(itertools.permutations(range(8))),dtype=np.int16)
rng = [random.Random(i) for i in range(53101,53104)]
rows = (root/'runs.jsonl').read_text().splitlines()
assert len(rows)==512
scores = []
for idx,(src,raw) in enumerate(zip(Path('results/r509/runs.jsonl').read_text().splitlines(),rows,strict=True)):
    source = json.loads(src)
    task,r = source['task'],json.loads(raw)
    assert idx==r['graph']
    edges = set(map(tuple,task['edges']))
    ranks = pool
    for i,j in sorted(edges):
        ranks = ranks[ranks[:,i]<ranks[:,j]]
    assert len(ranks)==r['count']
    weights = 128>>ranks
    questions = [(i,j) for i in range(8) for j in range(i+1,8)
                 if (i,j) not in edges and (j,i) not in edges]
    assert r['picks']==[source['picks'][f'multi{x}'][3] for x in range(50901,50904)]
    for prng,group,g in zip(rng,r['groups'],r['scores'],strict=True):
        assert group==prng.sample(range(256),64)
        bits = ((np.array(group)[:,None]>>np.arange(8))&1)*task['d']
        winners = (weights@bits.T).argmax(axis=1)
        assert np.bincount(winners).max()==g['zero']
        for k,(i,j) in enumerate(questions):
            best,hits = 0,0
            for side in (ranks[:,i]<ranks[:,j],ranks[:,i]>ranks[:,j]):
                if not side.any():
                    continue
                counts = np.bincount(winners[side],minlength=64)
                best += counts.max()
                if k in r['picks']:
                    # An edge is implied iff all remaining orders agree.
                    a = ranks[side]
                    rel = (a[:,:,None]<a[:,None,:]).all(axis=0)
                    order = np.argsort(rel.sum(0)-rel.sum(1),kind='stable')
                    hits += counts[(bits[:,order]@(128>>np.arange(8))).argmax()]
            assert best==g['optimal'][k]
            for p,v in zip(r['picks'],g['balance'],strict=True):
                if p==k:
                    assert v==hits
        scores.append(max(g['optimal'])/len(ranks))
report = json.loads((root/'report.json').read_text())
assert len(scores)==1536 and math.isclose(np.mean(scores),report['means']['adaptive'])
assert np.mean(scores)+math.sqrt(math.log(40)/3072)<.99 and report['status']=='PASS'
print(len(scores),np.mean(scores),np.__version__)
