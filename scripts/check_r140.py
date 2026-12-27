"""Replay with packed mismatch buckets and set-valued word coverage."""
import json
import random
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
import r110_family_generalization as m

early = sys.argv[2:]==['--r141']
gap = 2 if early else 4
cat = m.build_catalog()
_,_,table,pos,full = m.outcome_table(cat)


def update(levels,q,y):
    wrong = pos[q] if not y else full ^ pos[q]
    return [(v & ~wrong) | (prev & wrong)
            for v,prev in zip(levels+[0],[0]+levels)]


def check(src,r):
    assert (src['key'],src['target'])==(r['key'],r['target'])
    levels = [full]
    noise = random.Random(r['key']+900000000)
    for n,(q,y) in enumerate(src['48']['trace'][:44],1):
        assert y==int(table[r['target'],q])^int(noise.random()<.05)
        levels = update(levels,q,y)
        best = next(i for i,v in enumerate(levels) if v)
        if n>=24 and levels[best].bit_count()==1 and not any(levels[best+1:best+gap]):
            break
    else:
        assert 'prefix' not in r
        return
    assert n==r['prefix']
    leader = levels[best].bit_length()-1
    assert leader==r['leader']
    rivals = set(m.candidate_indices(next(filter(bool,levels[best+1:]))))
    assert len(rivals)==r['rivals']
    covers = [set() for _ in m.WORDS]
    for v in rivals:
        for q in np.flatnonzero(table[v]!=table[leader]):
            covers[q].add(v)
    options = [i for i,s in enumerate(covers) if s]
    count = min(len(options),4)
    flips = [int(noise.random()<.05) for _ in range(count)]
    for name in ('greedy','random'):
        z = r[name]
        qs = [q for q,_ in z['trace']]
        assert len(set(qs))==len(qs)==count
        if name=='random':
            assert qs==random.Random(r['key']+700000000).sample(options,count)
        remaining = rivals.copy()
        scores = levels
        for i,(q,y) in enumerate(z['trace']):
            if name=='greedy':
                assert q==max((w for w in options if w not in qs[:i]),
                              key=lambda w:(len(remaining & covers[w]),len(covers[w])))
            remaining -= covers[q]
            assert y==int(table[r['target'],q])^flips[i]
            scores = update(scores,q,y)
        assert len(remaining)==z['missed']
        winners = next(filter(bool,scores))
        if not early:
            assert winners & (1<<leader)
        assert z['chosen']==(winners & -winners).bit_length()-1


report = {}
bounds = []
for seed in (13901,13902,13903,13803):
    src = list(map(json.loads,Path(f'results/r{seed//100}/{seed}.jsonl').read_text().splitlines()))
    rows = list(map(json.loads,(Path(sys.argv[1])/f'{seed}.jsonl').read_text().splitlines()))
    if seed==13803:
        src = [src[501]]
    for old,r in zip(src,rows,strict=True):
        check(old,r)
    if seed==13803:
        continue
    rows = [r for r in rows if 'prefix' in r]
    assert len(rows)>=100
    block = report[seed] = dict(eligible=len(rows),plain=sum(r['leader']==r['target'] for r in rows))
    for name in ('greedy','random'):
        block[name] = dict(complete=sum(r[name]['missed']==0 for r in rows),
                           exact=sum(r[name]['chosen']==r['target'] for r in rows),
                           changes=[r['key'] for r in rows if r[name]['chosen']!=r['leader']],
                           us=(np.quantile([r[name]['ns'] for r in rows],[0,.5,1])/1000).tolist())
    delta = np.array([(r['greedy']['missed']==0)-(r['random']['missed']==0) for r in rows])
    if early:
        delta = np.array([int(r['greedy']['chosen']==r['target'])-int(r['random']['chosen']==r['target']) for r in rows])
        for name in ('random','greedy'):
            block[name]['gains'] = sum(r[name]['chosen']==r['target']!=r['leader'] for r in rows)
            block[name]['losses'] = sum(r[name]['chosen']!=r['target']==r['leader'] for r in rows)
    draws = np.random.default_rng(seed).choice(delta,(10000,len(rows))).mean(axis=1)
    ci = np.quantile(draws,[.025,.975])
    bounds.append(ci)
    block['contrast'] = [delta.mean(),*ci,int(sum(delta>0)),int(sum(delta<0))]
report['decision'] = 'PASS' if min(x[0] for x in bounds)>=.10 else (
    'FAIL' if max(x[1] for x in bounds)<.10 else 'UNCERTAIN')
if early:
    report['decision'] = 'UNCERTAIN' if any(x==y for x,y in bounds) else (
        'PASS' if min(x for x,y in bounds)>=.01 else
        'FAIL' if max(y for x,y in bounds)<.01 else 'UNCERTAIN')
print(json.dumps(report,indent=2))
