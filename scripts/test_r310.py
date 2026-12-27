"""Replay every frontier with scalar loss and independent product traversal."""
import json
from pathlib import Path
import random
import sys
import numpy as np


def run(t,word):
    s = 0
    for ch in word:
        s = t[2*s+int(ch=='b')]
    return (t[10]>>s)&1


def equivalent(t,u):
    work = [(0,0)]
    seen = set()
    while work:
        i,j = work.pop()
        if (i,j) in seen:
            continue
        seen.add((i,j))
        if ((t[10]>>i)^(u[10]>>j))&1:
            return False
        work.extend((t[2*i+k],u[2*j+k]) for k in (0,1))
    return True



from itertools import permutations


def candidates(t):
    yield t
    for j in range(10):
        for k in range(5):
            x = list(t)
            x[j] = k
            if x!=t:
                yield x


def fit(t,examples):
    counts = [[0,0] for _ in range(5)]
    for word,y in examples:
        h = 0
        for bit in word:
            h = t[2*h+bit]
        counts[h][y] += 1
    return sum(map(min,counts)),sum(1<<i for i,(a,b) in enumerate(counts) if b>a)


def audit(rec,parents,mode,examples,cache,gold,test,truth,rounds=8,graphs=None):
    visited = [set() for _ in range(4)]
    evaluated = set()
    best = 49
    assert len(rec['path'])==rounds
    for step,moves in enumerate(rec['path']):
        if step==8 and rec.get('reset'):
            parents = list(map(bytes.fromhex,rec['reset']))
            visited = [set() for _ in range(4)]
        pool = []
        for lane,parent in enumerate(parents):
            visited[lane].add(parent)
            pool.extend(bytes(t) for t in candidates(list(parent)))
        for t in pool:
            if t not in cache:
                loss,mask = fit(t,examples)
                u = t+bytes([mask])
                cache[t] = loss,u,equivalent(u,gold)
            loss,u,_ = cache[t]
            if loss<best:
                best,model = loss,u
        evaluated.update(pool)
        if mode=='W':
            available = {t:j for j,t in reversed(list(enumerate(pool))) if all(t not in v for v in visited)}
            selection = sorted(available.values(),key=lambda j:(cache[pool[j]][0],j))[:4]
        else:
            selection = []
            for lane,v in enumerate(visited):
                start = lane*41
                selection.append(min((cache[pool[j]][0],j) for j in range(start,start+41)
                                     if mode=='I' or pool[j] not in v)[1])
        assert moves==selection
        parents = [pool[j] for j in moves]
    assert best==rec['loss'] and model.hex()==rec['model']
    assert len(evaluated)==rec['distinct']
    assert any(cache[t][2] for t in evaluated)==rec['covered']
    if graphs is not None:
        assert bool(graphs & evaluated)==rec['graph']
    assert equivalent(model,gold)==rec['exact']
    labels = bytes(run(model,w) for w in test)
    assert labels.hex()==rec['labels']
    assert sum(x==y for x,y in zip(labels,truth))==rec['correct']


if __name__=='__main__':
    root = Path(sys.argv[1])
    with open('results/r300/tasks.jsonl') as f, (root/'tasks.jsonl').open() as g, open('results/r309/tasks.jsonl') as h:
        for i,(r,row,old) in enumerate(zip(map(json.loads,f),map(json.loads,g),map(json.loads,h),strict=True)):
            block = 30001+i//128
            if i%128==0:
                source = list(map(json.loads,Path(f'results/r307/{block}P.jsonl').read_text().splitlines()))
            key = row['key']
            src = source[i%128]
            assert key==r['key']==old['key']==src['key']==block*1000+i%128
            trace = r['trace']+[[s['q'],s['y']] for s in src['steps']]
            examples = [(list(map(int,bin(q+1)[3:])),y) for q,y in trace]
            edges,mask = r['gold']
            gold = edges+[mask]
            rng = random.Random(key+900000000)
            test = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
            truth = [run(gold,w) for w in test]
            cache = {}
            for a in 'GB':
                parents = [bytes.fromhex(old[a]['initial'])[:10]]+list(map(bytes.fromhex,row['extra']))
                for mode in 'IAW':
                    audit(row[a+mode],parents,mode,examples,cache,gold,test,truth)
    assert i==383
    print('Verified 18432 rounds, 3022848 candidate visits and 294912 labels')
