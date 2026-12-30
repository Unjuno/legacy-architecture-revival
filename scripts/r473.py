"""Exact ten-reply reference policy census. Integers encode candidate sets."""
import gzip
import json
import os
from pathlib import Path
import random
import subprocess
import sys
from time import perf_counter_ns as clock
from r471 import ORDERS, QUESTIONS, SIGNS, recover, priority, bind
from r472 import certificate

ALL = (1<<len(ORDERS))-1


def index():
    return {s:sum(1<<i for i,o in enumerate(ORDERS) if priority(s,o)==2) for s in SIGNS}


def update(state,agree):
    clean,one = state
    return clean & agree, (one & agree) | (clean & ~agree)


def select(state,masks,left):
    def imbalance(s):
        a,b = update(state,masks[s])
        c,d = update(state,ALL ^ masks[s])
        return abs((left+1)*(a.bit_count()-c.bit_count())+b.bit_count()-d.bit_count())
    return min(QUESTIONS,key=imbalance)


def acquire(ask,mode,masks):
    state = (ALL,0)
    def query(x):
        nonlocal state
        y = ask(x)
        if mode!='V':
            state = update(state,masks[x] if y==2 else ALL ^ masks[x])
        return y
    candidate,_ = recover(query,'direct')
    if mode=='Q':
        for left in (2,1,0):
            query(select(state,masks,left))
        tie = ask((0,0,0))
    else:
        probes = certificate(candidate)
        answers = [query(x) for x in probes[:3]]
        tie = ask(probes[3])
        if mode=='V':
            return candidate if answers==[2]*3 and tie==1 else None
    pool = state[0]|state[1]
    if tie==1 and pool.bit_count()==1:
        return ORDERS[pool.bit_length()-1]
    return None


def run(root):
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    root.mkdir()
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
                cpu=list(os.sched_getaffinity(0)),hw=subprocess.getoutput("grep -m1 'model name' /proc/cpuinfo"),
                MHz=subprocess.getoutput("grep -m1 MHz /proc/cpuinfo"))
    codes = {o:i for i,o in enumerate(ORDERS)}
    codes[None] = -1
    logs = {}
    times = []
    for seed in range(47301,47304):
        start = clock()
        masks = index()
        trial = dict(index=clock()-start)
        for mode in random.Random(seed).sample(list('VUQ'),3):
            start = clock()
            out = []
            for teacher in ORDERS:
                for mask in range(1024):
                    history = []
                    def ask(x):
                        y = priority(x,teacher)
                        if mask>>len(history)&1:
                            y = 2-y
                        history.append((x,y))
                        return y
                    chosen = acquire(ask,mode,masks)
                    if chosen is not None:
                        bind(chosen)
                    out.append((history,codes[chosen]))
            trial[mode] = clock()-start
            assert logs.setdefault(mode,out)==out
        times.append(trial)
    meta['ns'] = times
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    with gzip.open(root/'runs.jsonl.gz','xt') as f:
        for j in range(48*1024):
            print(json.dumps([j//1024,j%1024,*[logs[m][j] for m in 'VUQ']],
                             separators=(',',':')),file=f)


if __name__=='__main__':
    run(Path(sys.argv[1]))
