"""Depth scaling of empirical collision acquisition."""
from itertools import product
from pathlib import Path
import json
import os
import random
import subprocess
import sys
from time import perf_counter_ns as now

import numpy as np
import scipy
import sklearn
from sklearn.neural_network import MLPRegressor
from r599 import split, task, families, masks
from r596 import names, edges, queries, compile_table, truth, options

arms = ['enum','dp','greedy','neural']
seeds = range(60101,60105)


def lattice(d):
    levels = [[s for s in product((-1,0,1),repeat=5) if s.count(-1)==5-i]
              for i in range(d+1)]
    layers = []
    for states,children in zip(levels,levels[1:]):
        axes = np.array([[i for i,v in enumerate(s) if v==-1] for s in states])
        links = np.array([[[children.index(s[:a]+(b,)+s[a+1:]) for b in range(2)]
                           for a in allowed] for s,allowed in zip(states,axes)])
        layers.append((axes,links))
    cells = np.array([[j for j,m in enumerate(masks) if all(x<0 or x==y for x,y in zip(s,m))]
                      for s in levels[-1]])
    return layers,cells


def enumerate_trees(layers):
    def visit(level,state):
        if level==len(layers):
            return [((),(state,))]
        out = []
        for k,(l,r) in enumerate(layers[level][1][state]):
            for (a,x),(b,y) in product(visit(level+1,l),visit(level+1,r)):
                out.append(((k,)+a+b,x+y))
        return out
    trees,cells = zip(*visit(0,0))
    return np.array(trees),np.array(cells)


def build(h,layers,cells,arm,table=None,model=None):
    counts = h[cells]
    modes = counts.argmax(1)
    scores = counts.max(1)
    actions = []
    if arm=='enum':
        trees,leaves = table
        selected = trees[scores[leaves].sum(1).argmax()]
    elif arm=='neural':
        logits = model.predict(h[None,:]/6).reshape(-1,5)
    else:
        if arm=='greedy':
            scores = counts.sum(1)
        for _,links in reversed(layers):
            pairs = scores[links]
            if arm=='greedy':
                actions.append(abs(pairs[:,:,0]-pairs[:,:,1]).argmin(1))
                scores = pairs[:,0].sum(1)
            else:
                values = pairs.sum(2)
                actions.append(values.argmax(1))
                scores = values.max(1)
    program = []
    def emit(i,s):
        if i==len(layers):
            return int(cells[s,modes[s]])
        axes,links = layers[i]
        if arm=='enum':
            k = selected[len(program)]
        elif arm=='neural':
            k = logits[len(program),axes[s]].argmax()
        else:
            k = actions[-1-i][s]
        a = int(axes[s,k])
        program.append(a)
        l,r = links[s,k]
        return a,emit(i+1,l),emit(i+1,r)
    return emit(0,0),program


def replay(tree,x):
    base = options(x)[2]
    gold = truth(x)
    times,guesses = [],[]
    for m in masks:
        hidden = tuple(a^b for a,b in zip(gold,m))
        start = now()
        node = tree
        while isinstance(node,tuple):
            i = node[0]
            node = node[1+(hidden[i]^base[i])]
        y = tuple(a^b for a,b in zip(base,masks[node]))
        rules = tuple((names[i],names[j],('hit',)) for (i,j),b in
                      zip(edges+[(i,i) for i in range(5)],x+y,strict=True) if b)
        hits = [r['concept'] for r in compile_table(rules)(queries)]
        times.append(now()-start)
        assert hits==[i for i,b in enumerate(y) if b]
        guesses.append(node)
    return guesses,times


def groups():
    values,keys = split()
    mapping = dict(zip(keys,values))
    keys.sort()
    random.Random(601).shuffle(keys)
    return [mapping[k] for k in keys]


def run(root):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    data = groups()
    graphs = [x for g in families()[21:] for x in g]
    meta = dict(python=sys.version,numpy=np.__version__,scipy=scipy.__version__,
                sklearn=sklearn.__version__,revision=subprocess.getoutput('git rev-parse HEAD'),
                cpu=list(os.sched_getaffinity(0)),hardware=subprocess.getoutput("grep -m2 -E 'model name|MHz' /proc/cpuinfo"))
    with (root/'runs.jsonl').open('x') as f:
        for d in [2,3]:
            start = now()
            layers,cells = lattice(d)
            middle = now()
            table = enumerate_trees(layers)
            stats = meta[d] = dict(lattice_ns=middle-start,enum_ns=now()-middle,
                                   enum_bytes=sum(a.nbytes for a in table),training=[])
            assert len(table[0])=={2:80,3:6480}[d]
            for seed in seeds:
                start = now()
                rng = random.Random(seed)
                train = [task(g,rng)[0] for g in data[:22] for _ in range(100)]
                labels = np.eye(5)[[build(h,layers,cells,'dp')[1] for h in train]].reshape(len(train),-1)
                middle = now()
                model = MLPRegressor(hidden_layer_sizes=(32,),activation='tanh',random_state=seed,
                                     max_iter=100).fit(np.array(train)/6,labels)
                stats['training'].append([middle-start,now()-middle,model.n_iter_])
                rng = random.Random(-seed)
                for i in range(22,38):
                    for _ in range(6):
                        h,w = task(data[i],rng)
                        x = rng.choice(graphs)
                        row = dict(depth=d,seed=seed,family=i,h=h.tolist(),w=w.tolist(),graph=x)
                        for rep in range(3):
                            for arm in rng.sample(arms,len(arms)):
                                start = now()
                                tree,_ = build(h,layers,cells,arm,table,model)
                                elapsed = now()-start
                                guesses,times = replay(tree,x)
                                if not rep:
                                    row[arm] = [tree,guesses,[]]
                                assert row[arm][:2]==[tree,guesses]
                                row[arm][2].append([elapsed,times])
                        assert row['enum'][:2]==row['dp'][:2]
                        print(json.dumps(row),file=f)
                (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')


if __name__=='__main__':
    run(Path(sys.argv[1]))
