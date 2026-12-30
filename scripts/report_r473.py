"""Audit replies and decode transcripts by exhaustive tuple comparisons."""
from collections import Counter,defaultdict
from functools import lru_cache
import gzip
import itertools as it
import json
from pathlib import Path
import sys

root = Path(sys.argv[1])
orders = list(it.product(it.permutations(range(3)),it.product((-1,1),repeat=3)))
patterns = list(it.product((-1,0,1),repeat=3))


def answer(x,o):
    v = tuple(x[i]*d for i,d in zip(*o))
    return int(v>(0,0,0))+int(v>=(0,0,0))


pred = {x:[answer(x,o) for o in orders] for x in patterns}
assert len(set(zip(*pred.values())))==48


@lru_cache(None)
def distances(h):
    return [sum(pred[x][i]!=y for x,y in h) for i in range(48)]


@lru_cache(None)
def verify(h,adaptive):
    assert len(h)==10 and h[-1]==((0,0,0),1)
    assert all(y in (0,2) and x!=(0,0,0) for x,y in h[:-1])
    if adaptive:
        for j in range(6,9):
            errors = distances(h[:j])
            def worst(x):
                def volume(y):
                    updated = [e+int(p!=y) for e,p in zip(errors,pred[x])]
                    return updated.count(0)*(9-j)+updated.count(1)
                return max(map(volume,(0,2)))
            assert h[j][0]==min(patterns[:13],key=worst)
    pool = [i for i,d in enumerate(distances(h)) if d<=1]
    return pool[0] if len(pool)==1 else -1


prior = {}
for line in Path('results/r472/census.jsonl').read_text().splitlines():
    i,rank,hidden,mask,r = json.loads(line)
    if rank is None:
        prior[i,mask] = orders.index(tuple(map(tuple,r['candidate']))) if r['V'][1] else -1
adjacent = {(1<<j)|(1<<((j+1)%10)) for j in range(10)}
counts = defaultdict(Counter)
classes = defaultdict(lambda:defaultdict(set))
with gzip.open(root/'runs.jsonl.gz','rt') as f:
    for i,m in it.product(range(48),range(1024)):
        a,b,v,u,q = json.loads(next(f))
        assert (a,b)==(i,m) and v[0]==u[0] and u[0][:6]==q[0][:6]
        if (i,m) in prior:
            assert prior[i,m]==v[1]
        marks = {}
        for k,(raw,o) in zip('VUQ',(v,u,q)):
            h = tuple((tuple(x),y) for x,y in raw)
            for j,(x,y) in enumerate(h):
                correct = pred[x][i]
                assert y==(2-correct if m>>j&1 else correct)
            decoded = verify(h,k=='Q')
            if k!='V':
                assert o==decoded
            else:
                matching = [j for j,d in enumerate(distances(h[6:])) if d==0]
                assert o==(matching[0] if all(y==2 for x,y in h[6:9]) else -1)
            if m.bit_count()<=1:
                classes[k][h].add(i)
            marks[k] = 'H' if o==-1 else 'C' if o==i else 'W'
        weights = dict(clean=int(m==0),single=int(m.bit_count()==1),
                       iid=19**(10-m.bit_count()),burst=30*int(m==0)+int(m in adjacent))
        for law,w in weights.items():
            c = counts[law]
            c['n'] += w
            for k,t in marks.items():
                c[k+t] += w
            for k in 'UQ':
                c['V'+marks['V']+k+marks[k]] += w
    assert not f.read()

out = {}
for law,c in counts.items():
    assert c['n']==48*dict(clean=1,single=10,iid=20**10,burst=40)[law]
    stats = {k:[100*c[k+t]/c['n'] for t in 'CWH'] for k in 'VUQ'}
    for k in 'UQ':
        if law=='clean':
            continue
        stats[k+'_gate'] = 'PASS' if (20*(c[k+'C']-c['VC'])>=c['n'] and c[k+'W']<=c['VW']) else 'FAIL'
        stats[k+'_safe'] = counts['clean'][k+'C']==48 and counts['single'][k+'W']==0
    out[law]=stats
out['ambiguity'] = {k:dict(Counter(map(len,groups.values()))) for k,groups in classes.items()}
print(out)
with (root/'summary.json').open('x') as f:
    print(json.dumps(dict(summary=out,weights=counts),indent=2),file=f)
