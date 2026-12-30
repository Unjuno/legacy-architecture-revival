"""Build signed orders, simulated oracle replies and independent group answers."""
import itertools
import json
from pathlib import Path
import random
import struct
import sys
import time
import numpy as np
from r531 import extensions
from r504 import missing


def compile_graph(t):
    e = list(map(tuple,t['edges']))
    orders = sorted(extensions(e))
    qs = missing(e)
    rules = [bytes(2*i+(t['d'][i]>0) for i in o) for o in orders]
    masks = [sum((o.index(i)<o.index(j))<<k for k,(i,j) in enumerate(qs)) for o in orders]
    return orders,masks,[r+struct.pack('<H',m) for r,m in zip(rules,masks)]


def acquire(graph,tree,reply):
    orders,masks,records = graph
    ids = list(range(len(orders)))
    count = 0
    while tree:
        k,yes,no = tree
        ids = [i for i in ids if not ((masks[i]^reply)>>k&1)]
        tree = yes if reply>>k&1 else no
        count += 1
    return ids,b''.join(records[i] for i in ids),count


def reference(t,groups,qs,reply,selected,true_order):
    # Positional dot products and explicit answer histograms.
    ranks = np.argsort(selected,axis=1)
    bits = ((np.array(groups)[:,:,None]>>np.arange(8))&1)*t['d']
    winners = (bits@(128>>ranks.T)).argmax(axis=1)
    gold = (bits[:,:,true_order]@(128>>np.arange(8))).argmax(axis=1)
    indexed = winners+64*np.arange(8)[:,None]
    counts = np.bincount(indexed.ravel(),minlength=512).reshape(8,64)
    rows = [counts]
    gains = [counts.max(axis=1)]
    for k,(a,b) in enumerate(qs):
        yes = np.bincount(indexed[:,ranks[:,a]<ranks[:,b]].ravel(),minlength=512).reshape(8,64)
        no = counts-yes
        gains.append(yes.max(axis=1)+no.max(axis=1))
        rows.append(yes if reply>>k&1 else no)
    for j,q in enumerate(np.argmax(gains,axis=0)):
        yield bytes([q,groups[j][rows[q][j].argmax()],groups[j][gold[j]]])


def build(root,path,run=538):
    tasks = [json.loads(s)['task'] for s in Path('results/r509/runs.jsonl').read_text().splitlines()]
    trees = list(map(json.loads,Path('results/r537/trees.jsonl').read_text().splitlines()))
    start = time.perf_counter_ns()
    graphs = [compile_graph(t) for t in tasks]
    compile_ns = time.perf_counter_ns()-start
    with path.open('xb') as f,(root/'expected.bin').open('xb') as gold,(root/'tasks.jsonl').open('x') as log:
        for seed in range(100*run+1,100*run+5):
            rng = random.Random(seed)
            for _ in range(1024):
                i = rng.randrange(512)
                t = tasks[i]
                orders,masks,records = graphs[i]
                h = rng.randrange(len(orders))
                start = time.perf_counter_ns()
                ids,blob,count = acquire(graphs[i],trees[i]['tree'],masks[h])
                ns = time.perf_counter_ns()-start
                assert h in ids and len(ids)<=648 and count<=2
                groups = [rng.sample(range(256),64) for _ in range(8)]
                f.write(struct.pack('<HH',len(ids),masks[h])+blob+bytes(sum(groups,[])))
                qs = [q for q in itertools.combinations(range(8),2)
                      if list(q) not in t['edges'] and list(q[::-1]) not in t['edges']]
                gold.write(b''.join(reference(t,groups,qs,masks[h],[orders[j] for j in ids],orders[h])))
                print(json.dumps(dict(seed=seed,graph=i,hidden=h,orders=len(ids),asks=count,ns=ns)),file=log)
    return compile_ns


if __name__=='__main__':
    root = Path(sys.argv[1])
    root.mkdir()
    ns = build(root,Path(sys.argv[2]))
    (root/'compile_ns.txt').write_text(str(ns)+'\n')
