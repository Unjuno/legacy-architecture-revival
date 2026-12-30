"""Audit via whole lexicographic vectors rather than first nonzero index."""
import itertools as it
import json
from pathlib import Path
import random
import sys
import numpy as np

root = Path(sys.argv[1])
patterns = list(it.product((-1,0,1),repeat=3))
orders = list(it.product(it.permutations(range(3)),it.product((-1,1),repeat=3)))


def vector(o,x):
    p,d = o
    assert sorted(p)==[0,1,2] and len(d)==3 and set(d)<={1,-1}
    return tuple(x[i]*k for i,k in zip(p,d))


def response(o,x):
    a = vector(o,x)
    return int(a>(0,0,0))+int(a>=(0,0,0))


def signature(o):
    return tuple(response(o,s) for s in patterns)


def verify(o,h):
    assert len(h)<=6
    for s,y in h:
        assert tuple(s) in patterns and response(o,s)==y


census = json.loads((root/'census.json').read_text())
assert len(census)==len(set(map(signature,orders)))==48
modes = ['direct','enumerate','greedy']
counts = dict.fromkeys(modes+['random','unique'],0)
for row,target in zip(census,orders):
    assert signature(row['target'])==signature(target)
    for k in modes:
        o,h = row[k]
        verify(target,h)
        verify(o,h)
        counts[k] += int(signature(o)==signature(target))
    assert row['direct'][1]==row['enumerate'][1]
    assert len(row['random'])==24
    for i,(o,n) in enumerate(row['random']):
        draw = random.Random(47101+i).sample(patterns[:13],6)
        pool = [u for u in orders if all(response(u,s)==response(target,s) for s in draw)]
        assert len(pool)==n and signature(o)==signature(pool[0])
        counts['random'] += int(signature(o)==signature(target))
        counts['unique'] += int(n==1)

old = list(map(json.loads,Path('results/r470/runs.jsonl').read_text().splitlines()))
runs = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
assert len(old)==len(runs)==24
truth = ((0,1,2),(1,-1,1))
gains = losses = errors = extra = missed = 0
for row,v in zip(runs,old):
    assert row['seed']==v['seed']
    for k in modes:
        o,h = row['builds'][k]
        verify(truth,h)
        assert signature(o)==signature(truth)
    pool = [u for u in orders if all(response(u,[a-b for a,b in zip(x,y)])==z
            for (x,y),z in zip(v['pairs'],v['labels']))]
    assert bool(row['extra'])==(len(pool)>1)
    if row['extra']:
        extra += 1
        s,y = row['extra']
        assert response(truth,s)==y
        pool = [u for u in pool if response(u,s)==y]
    assert list(map(signature,pool))==list(map(signature,row['remaining']))
    for name in ['small','wide']:
        for i,g in enumerate(v[name]['groups']):
            scores = [vector(truth,x) for x in g]
            best = max(scores)
            expected = ''.join('R' if x!=best else 'A' if scores.count(best)==1 else 'D' for x in scores)
            assert expected==v[name]['outputs']['agenda'][i]
            before = v[name]['outputs']['induced'][i]==expected
            out = row[name]['outputs']
            after = out['repaired'][i]==expected
            gains += int(after and not before)
            losses += int(before and not after)
            missed += int(not after)
            errors += int(out['descriptor'][i]!=expected)
            assert out['known'][i]==out['table'][i]==expected
out = dict(census=counts,H08='PASS' if counts['direct']==48 else 'FAIL',
           H06='PASS' if not missed and not losses else 'FAIL',gains=gains,losses=losses,
           extra=extra,errors=errors)
ix = np.random.default_rng(47199).integers(24,size=(20000,24))
for k in ('table','known'):
    margins = np.array([np.median([t[k]-2*t['descriptor'] for t in v['wide']['ns']]) for v in runs])
    lo,hi = np.quantile(margins[ix].mean(axis=1),[.0125,.9875])
    out[k] = dict(mean=margins.mean(),ci=[lo,hi],status='FAIL' if errors or hi<0 else 'PASS' if lo>0 else 'UNCERTAIN')
out['service_ns'] = {k:np.median([np.median([t[k] for t in v['wide']['ns']]) for v in runs])
                     for k in ['known','table','descriptor']}
out['build_ns'] = {k:np.median([np.median([t[k] for t in v['build_ns']]) for v in runs]) for k in modes}
out['build_ns']['table'] = np.median([v['table_build_ns'] for v in runs])
with (root/'summary.json').open('x') as f:
    print(json.dumps(out,indent=2),file=f)
print(out)
