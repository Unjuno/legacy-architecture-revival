"""Rebuild each archived rule from unanimous precedence in its posterior."""
from pathlib import Path
from itertools import permutations
import json
import random
import sys
import numpy as np

pool = np.array(list(permutations(range(8))),dtype=np.int16)
source = Path('results/r509/runs.jsonl').read_text().splitlines()
run = int(sys.argv[1])
width = {534:4,535:16}[run]
buckets = [[] for _ in source]
for seed in range(run*100+1,run*100+5):
    rng = random.Random(seed)
    for _ in range(1024):
        i = rng.randrange(512)
        buckets[i].extend(rng.sample(range(256),64) for _ in range(width))


def verify(t,r,groups):
    ranks = pool
    for i,j in sorted(t['edges']):
        ranks = ranks[ranks[:,i]<ranks[:,j]]
    assert len(ranks)==r['n']
    bits = ((np.array(groups)[:,:,None]>>np.arange(8))&1)*t['d']
    gold = (bits@(128>>ranks.T)).argmax(axis=1)
    def walk(node,idx,depth):
        sub = ranks[idx]
        implied = (sub[:,:,None]<sub[:,None,:]).all(axis=0)
        order = np.argsort(implied.sum(0)-implied.sum(1),kind='stable')
        assert order.tolist()==node['rule']
        if depth>=2:
            winner = (bits[:,:,order]@(128>>np.arange(8))).argmax(axis=1)
            counts[:,depth-2] += (gold[:,idx]==winner[:,None]).sum(axis=1)
        if depth<3:
            i,j = node['q']
            side = sub[:,i]<sub[:,j]
            parts = [p for p in (idx[side],idx[~side]) if len(p)]
            for child,ids in zip(node['branches'],parts,strict=True):
                walk(child,ids,depth+1)
    for name,node in r['trees'].items():
        counts = np.zeros((len(groups),2),dtype=int)
        walk(node,np.arange(len(ranks)),0)
        assert counts.reshape(-1,width,2).sum(axis=1).tolist()==r['scores'][name]


for line in Path(f'results/r{run}/runs.jsonl').read_text().splitlines():
    row = json.loads(line)
    i = row['graph']
    verify(json.loads(source[i])['task'],row,buckets[i])
print(run,'verified every emitted rule and control score')
