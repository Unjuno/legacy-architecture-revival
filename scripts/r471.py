"""Identify a signed priority descriptor. No dynamic code generation."""
import json
import os
from pathlib import Path
import random
import subprocess
import sys
from time import perf_counter_ns as now

from r470 import (FIELDS, ORDERS, SIGNS, decide, delta, direct, label,
                  lookup, priority, records, signs, statuses)

QUESTIONS = SIGNS[:13]


def agenda(s):
    return label(tuple(10+v for v in s),(10,10,10))


def filter_orders(pool,s,y):
    left = [o for o in pool if priority(s,o)==y]
    if not left:
        raise ValueError('inconsistent transcript')
    return left


def split(pool):
    return min(QUESTIONS,key=lambda s:abs(sum(priority(s,o)-1 for o in pool)))


def recover(ask,mode):
    history = []
    def query(s):
        y = ask(s)
        if y not in (0,2):
            raise ValueError('strict comparison required')
        history.append((s,y))
        return y-1

    if mode=='greedy':
        pool = ORDERS
        while len(pool)>1 and len(history)<6:
            s = split(pool)
            pool = filter_orders(pool,s,1+query(s))
        return pool[0],history
    direction = [query(tuple(int(i==j) for j in range(3))) for i in range(3)]
    axes = [0,1,2]
    for i,j in ((0,1),(1,2),(0,1)):
        a,b = axes[i],axes[j]
        x = [0,0,0]
        x[a],x[b] = direction[a],-direction[b]
        if query(tuple(x))<0:
            axes[i],axes[j] = b,a
    order = tuple(axes),tuple(direction[k] for k in axes)
    if mode=='enumerate':
        pool = ORDERS
        for s,y in history:
            pool = filter_orders(pool,s,y)
        assert len(pool)==1
        order = pool[0]
    return order,history


def bind(order):
    perm,d = order
    if (len(perm)!=3 or len(d)!=3 or any(type(i)!=int for i in (*perm,*d))
            or sorted(perm)!=[0,1,2] or not set(d)<={-1,1}):
        raise ValueError('invalid priority descriptor')
    a,b,c = (FIELDS[i] for i in perm)
    u,v,w = d
    def run(rows):
        best,winners = None,[]
        for i,r in enumerate(rows):
            key = (u*r[a],v*r[b],w*r[c])
            if best is None or key>best:
                best,winners = key,[i]
            elif key==best:
                winners.append(i)
        return statuses(len(rows),winners)
    return run


def census():
    draws = [random.Random(seed).sample(QUESTIONS,6) for seed in range(47101,47125)]
    out = []
    for target in ORDERS:
        def ask(s):
            return priority(s,target)
        row = dict(target=target)
        for mode in ('direct','enumerate','greedy'):
            row[mode] = recover(ask,mode)
        row['random'] = []
        for draw in draws:
            pool = ORDERS
            for s in draw:
                pool = filter_orders(pool,s,ask(s))
            row['random'].append([pool[0],len(pool)])
        out.append(row)
    return out


def replay(v):
    rng = random.Random(v['seed']+1000)
    start = now()
    pool = ORDERS
    for (a,b),y in zip(v['pairs'],v['labels']):
        pool = filter_orders(pool,signs(delta(a,b)),y)
    assert len(pool)==v['consistent']
    extra = None
    if len(pool)>1:
        s = split(pool)
        y = agenda(s)
        extra = (s,y)
        pool = filter_orders(pool,s,y)
    repaired = bind(pool[0])
    row = dict(seed=v['seed'],repair_ns=now()-start,extra=extra,remaining=pool)
    builds = {}
    trials = []
    for _ in range(7):
        trial = {}
        for mode in rng.sample(['direct','enumerate','greedy'],3):
            start = now()
            order,hist = recover(agenda,mode)
            runner = bind(order)
            trial[mode] = now()-start
            assert builds.setdefault(mode,(order,hist))==(order,hist)
            if mode=='direct':
                generated = runner
        trials.append(trial)
    row.update(builds=builds,build_ns=trials)
    start = now()
    table = lookup(bytes(agenda(s) for s in SIGNS))
    row['table_build_ns'] = now()-start
    methods = dict(descriptor=generated,known=direct,table=lambda x:decide(x,table))
    for name in ('small','wide'):
        inputs = list(map(records,v[name]['groups']))
        outputs = dict(repaired=list(map(repaired,inputs)))
        timings = []
        for _ in range(7 if name=='wide' else 1):
            trial = {}
            for k in rng.sample(list(methods),3):
                start = now()
                result = list(map(methods[k],inputs))
                trial[k] = now()-start
                assert outputs.setdefault(k,result)==result
            timings.append(trial)
        row[name] = dict(outputs=outputs,ns=timings)
    return row


if __name__=='__main__':
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    root = Path(sys.argv[1])
    root.mkdir()
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
                cpu=list(os.sched_getaffinity(0)),hw=subprocess.getoutput("grep -m1 'model name' /proc/cpuinfo"),
                MHz=subprocess.getoutput("grep -m1 MHz /proc/cpuinfo"))
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    (root/'census.json').write_text(json.dumps(census())+'\n')
    with (root/'runs.jsonl').open('x') as f:
        for v in map(json.loads,Path('results/r470/runs.jsonl').read_text().splitlines()):
            print(json.dumps(replay(v)),file=f,flush=True)
