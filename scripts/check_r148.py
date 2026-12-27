"""Dense acquisition replay and backward exact agreement counts."""
import sys
import json
import random
from pathlib import Path
import numpy as np
sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
import r110_family_generalization as m


def backward(a,b):
    pairs = [(i,j) for i in range(4) for j in range(4)]
    edges = [[4*a[0][2*i+s]+b[0][2*j+s] for s in range(2)] for i,j in pairs]
    v = [int((a[1]>>i)%2==(b[1]>>j)%2) for i,j in pairs]
    for _ in range(64):
        v = [v[x]+v[y] for x,y in edges]
    return v[0]


from itertools import permutations
from collections import Counter


def states(t):
    # R110 words in breadth-first order, children at 2i+1 and 2i+2.
    reach = [0]
    for i in range(255):
        s = reach[i]
        reach.extend(t[2*s:2*s+2])
    return reach


def repair(t,a,trace):
    route = states(t)
    def score(mask):
        errors = sum(((mask>>route[q])&1)!=y for q,y in trace)
        return errors,(mask^a).bit_count()
    return min(range(16),key=score)


def isomorphic(t,u):
    for order in permutations((1,2,3)):
        p = (0,)+order
        if all(p[t[2*i+s]]==u[2*p[i]+s] for i in range(4) for s in (0,1)):
            return True
    return False


cat = m.build_catalog()
legal = {c[:2] for c in cat}
report = {}
bounds = []
for seed in range(14701,14704):
    rows = list(map(json.loads,Path(f'results/r147/{seed}.jsonl').read_text().splitlines()))
    data = list(map(json.loads,(Path(sys.argv[1])/f'{seed}.jsonl').read_text().splitlines()))
    assert len(rows)==len(data)==256
    diag = {k:Counter(dict(reachable=0,isomorphic=0,mask_match=0)) for k in 'BD'}
    for i,(r,d) in enumerate(zip(rows,data)):
        assert d['target']==r['target'] and d['donor']==rows[(i+1)%256]['target']
        g = cat[d['target']][:2]
        expected = {k:r[k]['machine'] for k in 'ABD'}
        expected['gold'] = g
        for k in 'BD':
            t,a = expected[k]
            diag[k]['reachable'] += len(set(states(t)))==4
            diag[k]['isomorphic'] += isomorphic(t,g[0])
            diag[k]['mask_match'] += a==g[1]
            expected[k+'_repair'] = (t,repair(t,a,r['trace']))
            for key,src in dict(A=expected['A'],gold=g,other=cat[d['donor']]).items():
                expected[k+'_'+key+'_T'] = (src[0],a)
                expected[k+'_'+key+'_M'] = (t,src[1])
        truth = [(g[1]>>s)&1 for s in states(g[0])]
        assert d['arms'].keys()==expected.keys()
        for name,(t,a) in expected.items():
            v = d['arms'][name]
            assert v['machine']==[list(t),a]
            assert v['valid']==((tuple(t),a) in legal)
            assert v['exact']==(truth==[(a>>s)&1 for s in states(t)])
            assert v['agree']==backward((t,a),g)
            if name in 'ABD':
                assert v['exact']==r[name]['exact']
        assert d['arms']['gold']['exact']
    stats = report[seed] = dict(diag=diag)
    for name in expected:
        vals = [d['arms'][name] for d in data]
        stats[name] = [sum(v['exact'] for v in vals),sum(v['valid'] for v in vals),
                       sum(v['agree'] for v in vals)/2**72]
    delta = np.array([int(d['arms']['D_gold_T']['exact'])-int(d['arms']['D_gold_M']['exact']) for d in data])
    ci = np.quantile(np.random.default_rng(seed).choice(delta,(10000,256)).mean(1),[.025,.975])
    stats['contrast'] = [delta.mean(),*ci,int(sum(delta>0)),int(sum(delta<0))]
    bounds.append(ci)
report['decision'] = 'UNCERTAIN' if any(l==u for l,u in bounds) else (
    'PASS' if min(l for l,u in bounds)>=.05 else
    'FAIL' if max(u for l,u in bounds)<.05 else 'UNCERTAIN')
print(json.dumps(report,indent=2))
