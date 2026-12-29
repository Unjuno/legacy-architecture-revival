"""Check scores, labels and counterfactuals without the training routines."""
from pathlib import Path
from itertools import permutations,combinations
from collections import Counter
import json
import random
import sys
import numpy as np
from r545 import report

root = Path(sys.argv[1])
assert report(root)==json.loads((root/'report.json').read_text())
tables = {}
for seed in [54521,54522,54523]:
    w = np.fromfile(root/f'{seed}.net','<f4')
    table = np.fromfile(root/f'{seed}.table','<f4')
    assert len(w)==97 and len(table)==4096
    for key in range(4096):
        hidden = w[80:96].copy()
        for i in range(4):
            hidden += np.float32((key>>(9-3*i)&7)/7)*w[16*i:16*i+16]
        assert table[key]==sum(np.maximum(hidden,0)*w[64:80],start=w[96])
    tables[str(seed)] = table
if len(sys.argv)>2:
    folder = Path(sys.argv[2])
    keys = json.loads((folder/'keys.json').read_text())
    for name in tables:
        scores = np.full(4096,-1)
        for (n,s,a,b),rank in zip(keys,(folder/f'{name}.tie').read_bytes(),strict=True):
            scores[n*512+s*64+a*8+b] = 16*(a+b)+rank
        tables[name] = scores
tables['classical'] = np.array([(k&7)+(k>>3&7) for k in range(4096)])
outputs = {a:(root/f'{a}.bin').read_bytes() for a in tables}
gold = (root/'gold.bin').read_bytes()
trees = list(map(json.loads,Path('results/r537/trees.jsonl').read_text().splitlines()))
pool = np.array(list(permutations(range(8))),dtype=np.int16)
graphs = []
for i,line in enumerate(Path('results/r509/runs.jsonl').read_text().splitlines()):
    task = json.loads(line)['task']
    edges = set(map(tuple,task['edges']))
    ranks = pool
    for a,b in sorted(edges):
        ranks = ranks[ranks[:,a]<ranks[:,b]]
    ranks = np.array(sorted(map(tuple,ranks.argsort(axis=1).tolist()))).argsort(axis=1)
    pairs = [q for q in combinations(range(8),2) if q not in edges and q[::-1] not in edges]
    answers = np.array([ranks[:,a]<ranks[:,b] for a,b in pairs]).T
    q,yes,no = trees[i]['tree']
    leaf = 2*answers[:,q]+np.where(answers[:,q],answers[:,yes[0]],answers[:,no[0]])
    kept = {}
    for l in range(4):
        ids = np.where(leaf==l)[0]
        x = 2*answers[ids].astype(np.int64)-1
        x = np.column_stack([x]+[x[:,a]*x[:,b] for a,b in combinations(range(14),2)])
        chosen = []
        for j in range(min(7,len(ids))):
            residual = len(ids)*(x[chosen].sum(axis=0)+x)-(j+1)*x.sum(axis=0)
            costs = (residual**2).sum(axis=1)
            costs[chosen] = np.iinfo(np.int64).max
            chosen.append(int(costs.argmin()))
        kept[l] = ids[chosen]
    graphs.append((task['d'],ranks,answers,leaf,kept))

counts = np.zeros((2,4096),dtype=int)
changed = Counter()
for split in [0,1]:
    pos = 0
    for seed in range(54501+4*split,54505+4*split):
        rng = random.Random(seed)
        for _ in range(1024):
            d,ranks,answers,leaf,kept = graphs[rng.randrange(512)]
            j = rng.randrange(len(ranks))
            ids = kept[leaf[j]]
            groups = np.array([rng.sample(range(256),64) for _ in range(8)])
            bits = ((groups[:,:,None]>>np.arange(8))&1)*d
            winners = (bits@(128>>ranks[np.r_[j,ids]].T)).argmax(axis=1)
            for g,win in zip(groups,winners):
                truth = g[win[0]]
                keys,pred = [],[]
                for q in range(15):
                    votes = [Counter(),Counter()]
                    for i,winner in zip(ids,win[1:]):
                        votes[int(q>0 and answers[i,q-1])][winner] += 1
                    (a,b),(_,c) = sorted((sum(v.values()),max(v.values(),default=0)) for v in votes)
                    key = len(ids)*512+a*64+b*8+c
                    active = votes[int(q>0 and answers[j,q-1])]
                    w = min(active,key=lambda x:(-active[x],x)) if active else 0
                    keys.append(key)
                    pred.append(g[w])
                    if not split:
                        counts[0,key] += 1
                        counts[1,key] += int(pred[-1]==truth)
                if split:
                    assert gold[pos]==truth
                    for name,table in tables.items():
                        assert min(table[keys])>=0 if len(sys.argv)>2 else True
                        q = int(table[keys].argmax()) if len(set(win[1:]))>1 else 0
                        assert outputs[name][2*pos:2*pos+2]==bytes([q,pred[q]])
                    for fit in tables:
                        a,b = [outputs[k][2*pos] for k in ['classical',fit]]
                        if a!=b:
                            changed[fit, 'tie' if tables['classical'][keys[a]]==tables['classical'][keys[b]] else 'different']+=1
                pos += 1
assert np.array_equal(counts,np.load(root/'counts.npy'))
print('All train counts, test outputs and tables verified',changed)
