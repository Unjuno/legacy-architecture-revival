"""Verify R600 partitions and independent mode completions."""
from collections import Counter
import json
from pathlib import Path
import random
import sys

import numpy as np
from scipy.stats import t
from r600 import arms, alignment, bits, cases, families, masks, restore, seeds, split, trees, lookup, codes
from r598 import fit


def audit(root):
    base,keys = split()
    groups = dict(zip(keys,base))
    keys.sort()
    random.Random(600).shuffle(keys)
    meta = json.loads((root/'meta.json').read_text())
    assert list(map(tuple,meta['signatures']))==keys
    graphs = [x for g in families()[21:] for x in g]
    expected = ((s,*case) for s in seeds for case in cases([groups[k] for k in keys],s,graphs))
    scores = {a:[] for a in arms}
    times = {a:[] for a in arms}
    transitions = Counter()
    with (root/'runs.jsonl').open() as f:
        for row,(seed,i,h,w,x,order) in zip(map(json.loads,f),expected,strict=True):
            assert [seed,i,h.tolist(),w.tolist(),list(x)]==[row[k] for k in ['seed','family','h','weights','graph']]
            z,perm,flip = alignment(h)
            mapped = (bits ^ flip)[:,perm]
            assert sorted(z)==sorted(h)
            assert np.all(np.diff(z@bits)>=0) and max(z@bits)<=12
            a,b,c = perm[codes].T
            remap = lookup[25*a+5*np.where(flip[a],c,b)+np.where(flip[a],b,c)]
            assert sorted(remap)==list(range(80))
            for j,tree in enumerate(trees):
                u,v,q = restore(tree,perm,flip)
                assert (u,v,q)==trees[remap[j]]
                p,l,r = tree
                assert np.array_equal(np.where(mapped[:,p],perm[r],perm[l]),np.where(bits[:,u],q,v))
            counts = Counter(dict(zip(masks,h.tolist())))
            assert tuple(row['greedy'][0])==fit('greedy',counts)[0]==tuple(row['vector'][0])
            assert tuple(row['exact'][0])==fit('adaptive',counts)[0]
            for arm in arms:
                tree,ns,guess,online = row[arm]
                assert tuple(tree) in trees and min(online)>0 and ns>0 and len(guess)==len(online)==32
                u,l,r = tree
                paths = [(m[u],m[r if m[u] else l]) for m in masks]
                winners = {p:max((j for j,q in enumerate(paths) if q==p),key=h.__getitem__) for p in set(paths)}
                assert guess==[winners[p] for p in paths]
                scores[arm].append(sum(w[j] for j in set(guess))/160)
                times[arm].append([ns,np.mean(online),ns+np.dot(w,online)/160])
            for j,weight in enumerate(w):
                transitions[str(int(row['raw100'][2][j]==j))+str(int(row['aligned100'][2][j]==j))]+=int(weight)
    report = dict(transitions=dict(transitions))
    for arm in arms:
        a = np.array(scores[arm]).reshape(4,16,24)
        report[arm] = dict(mean=a.mean(),seeds=a.mean(axis=(1,2)).tolist(),
                           ns=np.quantile(times[arm],[0,.5,1],axis=0).tolist(),
                           session_ms=np.sum(times[arm],axis=0)[2]/4e6)
        print(arm,a.mean(),report[arm]['ns'][1],report[arm]['session_ms'])
    for arm in ['aligned100','raw400']:
        delta = np.subtract(scores[arm],scores['raw100']).reshape(4,16,24).mean(axis=(0,2))
        rad = t.ppf(.9875,15)*delta.std(ddof=1)/4
        lo,hi = delta.mean()-rad,delta.mean()+rad
        report[arm]['interval'] = [lo,delta.mean(),hi]
        report[arm]['status'] = 'PASS' if lo>=.02 else 'FAIL' if hi<.02 else 'UNCERTAIN'
        print(arm,report[arm]['interval'],report[arm]['status'])
    path = root/'report.json'
    if path.exists():
        assert json.loads(path.read_text())==report
    else:
        path.write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    audit(Path(sys.argv[1]))
