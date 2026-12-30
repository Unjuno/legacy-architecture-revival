"""Depth-two acquisition policies for synthetic R596 collision tables."""
from collections import Counter
from itertools import product, combinations
import json
import os
from pathlib import Path
import random
import subprocess
import sys
from time import perf_counter_ns as now

import numpy as np
import scipy
from scipy.stats import t
from r596 import names, edges, queries, compile_table, truth, options, families

bits = range(5)
masks = list(product(range(2), repeat=5))
trees = [(a,b,c) for a,b,c in product(bits,repeat=3) if a not in (b,c)]
fixed = [(a,b,b) for a,b in combinations(bits,2)]
arms = ['none','one','first','fixed','greedy','adaptive']


def route(tree, observe):
    if not tree:
        return ()
    first = observe(tree[0])
    return (first,) if len(tree)==1 else (first,observe(tree[1+first]))


def fit(arm, counts):
    if arm == 'greedy':
        def split(pool, indices):
            return min(indices, key=lambda i: abs(sum(counts[m]*(2*m[i]-1) for m in pool)))
        a = split(masks,bits)
        choices = [(a, *(split([m for m in masks if m[a]==v],
                               [i for i in bits if i!=a]) for v in (0,1)))]
    else:
        choices = dict(none=[()], one=[(i,) for i in bits], first=[(0,1,1)],
                       fixed=fixed, adaptive=trees)[arm]
    best = -1
    for tree in choices:
        leaves = {}
        for m in masks:
            key = route(tree,m.__getitem__)
            if key not in leaves or counts[m]>counts[leaves[key]]:
                leaves[key] = m
        score = sum(counts[m] for m in leaves.values())
        if score > best:
            best = score
            result = tree, leaves
    return result


def evaluate(x, tree, leaves):
    base = options(x)[2]
    gold = truth(x)
    assert gold==base
    records = []
    for m in masks:
        hidden = tuple(a^b for a,b in zip(gold,m))
        asked = []
        def observe(i):
            asked.append(i)
            return hidden[i]^base[i]
        start = now()
        guess = leaves[route(tree,observe)]
        y = tuple(a^b for a,b in zip(base,guess))
        table = tuple((names[i],names[j],('hit',)) for (i,j),bit in
                      zip(edges+[(i,i) for i in bits],x+y,strict=True) if bit)
        execute = compile_table(table)
        built = now()
        hits = [row['concept'] for row in execute(queries)]
        end = now()
        assert hits == [i for i,v in enumerate(y) if v]
        assert len(set(asked)) == len(asked) == min(2,len(tree))
        assert all(hidden[i]==y[i] for i in asked)
        records.append([asked,masks.index(guess),sum(a!=b for a,b in zip(y,hidden)),
                        built-start,end-built])
    return records


def sample(seed, carriers):
    rng = random.Random(seed)
    order = rng.sample(list(bits),5)
    modes = [tuple(int(s[i]) for i in order) for s in ('00000','01000','10000','10100')]
    counts = Counter(rng.choices(masks,weights=[1+32*(m in modes) for m in masks],k=64))
    x = rng.choice(carriers)
    return modes,counts,x,rng.sample(arms,len(arms))


def run(root,carriers):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
                numpy=np.__version__,scipy=scipy.__version__,cpu=list(os.sched_getaffinity(0)),
                hardware=subprocess.getoutput("grep -m2 -E 'model name|MHz' /proc/cpuinfo"))
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    with (root/'runs.jsonl').open('x') as f:
        for seed in range(59801,59833):
            modes,counts,x,order = sample(seed,carriers)
            row = dict(seed=seed,x=x,modes=modes,counts=[counts[m] for m in masks])
            for arm in order:
                start = now()
                tree,leaves = fit(arm,counts)
                elapsed = now()-start
                row[arm] = [tree,elapsed,evaluate(x,tree,leaves)]
            print(json.dumps(row),file=f)


def audit(root,carriers):
    rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    assert [r['seed'] for r in rows]==list(range(59801,59833))
    report = {}
    for arm in arms:
        scores,times,build = [],[],[]
        for row in rows:
            modes,counts,x,order = sample(row['seed'],carriers)
            assert list(x)==row['x'] and row['counts']==[counts[m] for m in masks]
            assert list(map(list,modes))==row['modes']
            tree,elapsed,records = row[arm]
            assert tuple(tree)==fit(arm,counts)[0] and elapsed>0
            build.append(elapsed)
            shifted = [m[1:]+m[:1] for m in modes]
            totals = np.zeros((3,2))
            for m,(asked,index,errors,b,e) in zip(masks,records,strict=True):
                path = tree[:1]
                if len(tree)==3:
                    path.append(tree[2] if m[tree[0]] else tree[1])
                assert path==asked and b>0 and e>0
                compatible = [v for v in masks if all(v[i]==m[i] for i in asked)]
                assert masks[index]==max(compatible,key=counts.__getitem__)
                assert errors==sum(a!=z for a,z in zip(m,masks[index]))
                times.append([b,e,b+e])
                for i,w in enumerate([1+32*(m in modes),1+32*(m in shifted),5]):
                    totals[i] += np.array([errors==0,1-errors/5])*w/160
            assert np.isclose(totals[2,0],2**min(2,len(tree))/32)
            scores.append(totals)
        report[arm] = dict(mean=np.mean(scores,axis=0).tolist(),scores=np.array(scores).tolist(),
                           fit_ns=np.quantile(build,[0,.5,1]).tolist(),
                           replay_ns=np.quantile(times,[0,.5,1],axis=0).tolist())
        print(arm,np.round(report[arm]['mean'],4).tolist(),np.median(build),np.median(times,axis=0))
    for ref in ['fixed','greedy']:
        diff = np.subtract(report['adaptive']['scores'],report[ref]['scores'])[:,0,0]
        rad = t.ppf(.975,31)*diff.std(ddof=1)/np.sqrt(32)
        report[ref+'_contrast'] = [diff.mean()-rad,diff.mean(),diff.mean()+rad]
    lo,_,hi = report['fixed_contrast']
    report['status'] = 'PASS' if lo>=.1 else 'FAIL' if hi<.1 else 'UNCERTAIN'
    print(report['status'],report['fixed_contrast'],report['greedy_contrast'])
    path = root/'report.json'
    if path.exists():
        assert report==json.loads(path.read_text())
    else:
        path.write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    root = Path(sys.argv[1])
    carriers = [x for g in families()[21:] for x in g]
    if sys.argv[2:]!=['check']:
        run(root,carriers)
    audit(root,carriers)
