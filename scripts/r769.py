"""Synthesize four-probe batch panels for restricted R743 vocabularies."""
from itertools import combinations
from random import Random
from time import perf_counter_ns as now
from pathlib import Path
import json
import sys
from r753 import masks, keys
from check_r755 import hits
from r766 import maps

static_start = now()
pairs = list(combinations(range(35), 2))
index = {p:i for i,p in enumerate(pairs)}
cuts = [sum(1 << i for i,(a,b) in enumerate(pairs) if (m>>a ^ m>>b)&1) for m in masks]
static_ns = now()-static_start
all_ids = list(range(126))
methods = ['exact','full','random4','random16','direct','assist']


def data(seed, n, seen):
    rng = Random(seed)
    tasks = []
    while len(tasks) < n:
        ids = tuple(sorted(rng.sample(range(35),8)))
        orbit = min(tuple(sorted(p[i] for i in ids)) for p in maps)
        if orbit not in seen:
            seen.add(orbit)
            tasks.append(ids)
    return tasks


def features(ids):
    return [0]+[1+i for i in ids]+[36+index[p] for p in combinations(ids,2)]


def greedy(ids, pool, exact=False):
    remaining = sum(1 << index[p] for p in combinations(ids,2))

    def search(left, slots, candidates):
        if not left:
            return []
        if slots == 0:
            return None
        unique = {}
        for i in candidates:
            gain = cuts[i]&left
            if gain:
                unique.setdefault(gain,i)
        ranked = sorted(unique,key=int.bit_count,reverse=True)
        if sum(g.bit_count() for g in ranked[:slots]) < left.bit_count():
            return None
        for j,g in enumerate(ranked):
            rest = search(left^g, slots-1, [unique[h] for h in ranked[j+1:]])
            if rest is not None:
                return [unique[g]]+rest
            if not exact:
                break
        return None

    panel = search(remaining,4,pool)
    if panel is None:
        return None
    return (panel+[i for i in pool if i not in panel])[:4]


def compile_panel(ids,panel):
    if panel is None:
        return None
    if len(panel)!=4 or len(set(panel))!=4 or any(type(i)!=int or not 0<=i<126 for i in panel):
        raise ValueError(panel)
    table = [-1]*16
    for k in ids:
        code = sum(((masks[i]>>k)&1)<<j for j,i in enumerate(panel))
        if table[code]!=-1:
            return None
        table[code] = k
    for k in ids:
        observed = sum((keys[k] in hits[i])<<j for j,i in enumerate(panel))
        if table[observed]!=k:
            raise AssertionError('independent replay failed')
    return table


def build(ids, method, seed, weights=None, fallback=None):
    start = now()
    if method == 'rare':
        panel = fallback(ids)
        mid = now()
        table = compile_panel(ids,panel)
        end = now()
        return dict(proposal=panel,panel=panel,first=table is not None,table=table,
                    ns=[0,mid-start,end-mid,0])
    if method in ('assist','direct'):
        scores = weights[features(ids)].sum(axis=0)
        pool = (-scores).argsort(kind='stable')[:16].tolist()
    elif method.startswith('random'):
        pool = Random(seed).sample(all_ids,16)
    else:
        pool = all_ids
    ranked = now()
    panel = pool[:4] if method in ('direct','random4') else greedy(ids,pool,method=='exact')
    selected = now()
    table = compile_panel(ids,panel)
    first = table is not None
    proposal = panel
    checked = now()
    if not first and method!='exact':
        panel = fallback(ids) if fallback else greedy(ids,all_ids,True)
        table = compile_panel(ids,panel)
    end = now()
    return dict(proposal=proposal,panel=panel,first=first,table=table,
                ns=[ranked-start,selected-ranked,checked-selected,end-checked])


def fit(tasks):
    import numpy as np
    start = now()
    labels = [build(ids,'full',0)['panel'] for ids in tasks]
    taught = now()
    x = np.zeros((len(tasks),631))
    y = np.zeros((len(tasks),126))
    for j,(ids,panel) in enumerate(zip(tasks,labels)):
        if panel is not None:
            x[j,features(ids)] = 1
            y[j,panel] = 1
    weights = np.linalg.solve(x.T@x+np.eye(631),x.T@y)
    return weights,labels,[taught-start,now()-taught]


def run(root):
    seen = set()
    for seed in range(7691,7694):
        start = now()
        train = data(seed,512,seen)
        data_ns = now()-start
        weights,labels,times = fit(train)
        with (root/f'train{seed}.json').open('x') as f:
            json.dump(dict(ids=train,labels=labels,ns=[data_ns]+times,bytes=weights.nbytes),f)
            print(file=f)
        tests = data(seed+100,100,seen)
        with (root/f'test{seed}.jsonl').open('x') as f:
            for j,ids in enumerate(tests):
                rows = {}
                for rep in range(3):
                    order = methods.copy()
                    Random(seed*1000+j*3+rep).shuffle(order)
                    for method in order:
                        r = build(ids,method,seed*1000+j,weights)
                        if rep == 0:
                            rows[method] = r
                            r['ns'] = [r['ns']]
                        else:
                            assert rows[method]['panel']==r['panel']
                            rows[method]['ns'].append(r['ns'])
                print(json.dumps(dict(ids=ids,rows=rows)),file=f)
        print(seed,times,flush=True)


if __name__=='__main__':
    run(Path(sys.argv[1]))
