"""Conditional winner ceilings. Standard library, no teacher calls."""
from collections import Counter
from functools import cache
from itertools import combinations
import json
import math
import os
from pathlib import Path
import random
import subprocess
import sys
import time

fields = range(8)


def extensions(edges):
    pred = [0]*8
    for i,j in edges:
        pred[j] |= 1<<i

    @cache
    def count(mask):
        if not mask:
            return 1
        return sum(count(mask ^ (1<<i)) for i in fields
                   if mask>>i&1 and not pred[i]&mask)

    def visit(prefix,left):
        if not left:
            yield prefix
        for i in left:
            if all(b!=i or a not in left for a,b in edges):
                yield from visit(prefix+(i,),left-{i})

    orders = list(visit((),set(fields)))
    assert len(orders)==count(255)>0
    return orders


def balance(edges):
    reach = [{b for a,b in edges if i==a} for i in fields]
    for i in fields:
        for row in reach:
            if i in row:
                row.update(reach[i])
    return tuple(sorted(fields,key=lambda i:sum(i in r for r in reach)-len(reach[i])))


def analyze(row,groups):
    task = row['task']
    edges = list(map(tuple,task['edges']))
    orders = extensions(edges)
    assert tuple(task['order']) in orders
    qs = [(i,j) for i,j in combinations(fields,2) if (i,j) not in edges and (j,i) not in edges]
    assert len(qs)==14
    picks = [row['picks'][f'multi{fit}'][3] for fit in range(50901,50904)]
    preferred = sum(1<<i for i in fields if task['d'][i]>0)
    answers = [[o.index(i)<o.index(j) for o in orders] for i,j in qs]
    results = []
    for group in groups:
        @cache
        def winner(order):
            live = group
            for i in order:
                good = [x for x in live if not (x^preferred)>>i&1]
                live = good or live
                if len(live)==1:
                    return live[0]
            raise AssertionError

        truth = [winner(o) for o in orders]
        zero = max(Counter(truth).values())
        optimal,actual = [],[]
        for k,(i,j) in enumerate(qs):
            votes = [Counter(),Counter()]
            for bit,w in zip(answers[k],truth):
                votes[bit][w] += 1
            optimal.append(sum(max(v.values(),default=0) for v in votes))
            assert zero<=optimal[-1]<=len(orders)
            if k in picks:
                hits = 0
                for bit,v in enumerate(votes):
                    if not v:
                        continue
                    order = balance(edges+[(i,j) if bit else (j,i)])
                    if bit==answers[k][orders.index(tuple(task['order']))]:
                        blob = bytes(2*x+(preferred>>x&1) for x in order)
                        assert blob.hex()==row['payloads'][k+1]
                    hits += v[winner(order)]
                assert hits<=optimal[-1]
                actual.append((k,hits))
        results.append(dict(zero=zero,optimal=optimal,balance=[dict(actual)[k] for k in picks]))
    return dict(count=len(orders),picks=picks,groups=groups,scores=results)


def main(root):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    rngs = [random.Random(seed) for seed in range(53101,53104)]
    start = time.perf_counter()
    totals = Counter()
    with (root/'runs.jsonl').open('x') as f:
        for i,line in enumerate(Path('results/r509/runs.jsonl').read_text().splitlines()):
            r = analyze(json.loads(line),[rng.sample(range(256),64) for rng in rngs])
            print(json.dumps(dict(graph=i,**r)),file=f)
            n = r['count']
            totals['order0'] += 1/n
            totals['order1'] += min(2,n)/n
            totals['fixed'] += max(map(sum,zip(*(g['optimal'] for g in r['scores']))))/(3*n)
            for g in r['scores']:
                totals['adaptive'] += max(g['optimal'])/(3*n)
                totals['zero'] += g['zero']/(3*n)
                totals['learned_plurality'] += sum(g['optimal'][k] for k in r['picks'])/(9*n)
                totals['learned_balance'] += sum(g['balance'])/(9*n)
    assert i==511
    means = {k:v/512 for k,v in totals.items()}
    radius = math.sqrt(math.log(40)/(2*1536))
    val = means['adaptive']
    status = 'PASS' if val+radius<.99 else 'FAIL' if val-radius>=.99 else 'UNCERTAIN'
    report = dict(means=means,radius=radius,status=status,seconds=time.perf_counter()-start,
                  revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
                  cpu=list(os.sched_getaffinity(0)),hw=subprocess.getoutput('grep -m1 "model name" /proc/cpuinfo'),
                  MHz=subprocess.getoutput('grep -m1 MHz /proc/cpuinfo'))
    (root/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report)


if __name__=='__main__':
    main(Path(sys.argv[1]))
