"""Recover paired correctness transitions on every R532 group."""
import itertools
import json
from pathlib import Path
import random
import sys
import numpy as np

root = Path(sys.argv[1])
rngs = [random.Random(seed) for seed in range(53201,53233)]
pool = np.array(list(itertools.permutations(range(8))),dtype=np.int16)
totals = []
rows = (root/'runs.jsonl').read_text().splitlines()
with (root/'changes.jsonl').open('x') as out:
    for i,(line,raw) in enumerate(zip(Path('results/r509/runs.jsonl').read_text().splitlines(),rows,strict=True)):
        t = json.loads(line)['task']
        r = json.loads(raw)
        ranks = pool
        for a,b in sorted(t['edges']):
            ranks = ranks[ranks[:,a]<ranks[:,b]]
        assert len(ranks)==r['n']
        groups = np.array([rng.sample(range(256),64) for rng in rngs])
        bits = ((groups[:,:,None]>>np.arange(8))&1)*t['d']
        gold = (bits@(128>>ranks.T)).argmax(axis=1)

        def follow(node,idx,depth):
            if depth==0:
                w = (bits[:,:,node['rule']]@(128>>np.arange(8))).argmax(axis=1)
                correct[:,idx] = gold[:,idx]==w[:,None]
                return
            a,b = node['q']
            branch = ranks[idx,a]<ranks[idx,b]
            parts = [p for p in (idx[branch],idx[~branch]) if len(p)]
            for child,part in zip(node['branches'],parts,strict=True):
                follow(child,part,depth-1)

        hits = {}
        for name,node in r['trees'].items():
            for depth in (1,2):
                correct = np.zeros_like(gold,dtype=bool)
                follow(node,np.arange(len(ranks)),depth)
                assert np.array_equal(correct.sum(axis=1),np.array(r['scores'][name])[:,depth-1])
            hits[name] = correct
        counts = {}
        for name in sorted(hits):
            if name.startswith('multi'):
                code = hits['cheap']*2+hits[name]
                counts[name] = np.bincount(code.ravel(),minlength=4).tolist()
                totals.append(np.array(counts[name])/code.size)
        print(json.dumps(dict(graph=i,counts=counts)),file=out)
p = np.mean(totals,axis=0)
assert np.isclose(p[1]-p[2],json.loads((root/'report.json').read_text())['gap'])
print(p)
