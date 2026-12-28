"""Single-reply tie resolution. Only answer() sees the hidden target online."""
import gzip
import json
import os
from pathlib import Path
import platform
import random
import subprocess
import sys
from time import perf_counter_ns as clock


def predict(t,q):
    h = 0
    for b in bin(q+1)[3:]:
        h = t[2*h+int(b)]
    return (t[10]>>h)&1


def choose(tables,unused,arm,rng):
    if arm=='R':
        return rng.choice(unused)
    def gain(q):
        yes = sum(predict(t,q) for t in tables)
        return yes*(len(tables)-yes)*(98 if q<127 else 82)**2
    return max(unused,key=gain)


def answer(target,q,u):
    return predict(target,q)^int(u<(.01 if q<127 else .09))


def update(tables,q,y):
    return next((i for i,t in enumerate(tables) if predict(t,q)==y),0)


def trial(key,tables,used,target):
    rng = random.Random(key+402000000)
    for seed in range(40201,40204):
        u = random.Random(key*100000+seed).random()
        for rep in range(3):
            for arm in rng.sample('TR',2):
                start = clock()
                unused = [q for q in range(511) if q not in used]
                q = choose(tables,unused,arm,random.Random(seed*10**9+key) if arm=='R' else None)
                ask = clock()
                y = answer(target,q,u)
                select = clock()
                idx = update(tables,q,y)
                end = clock()
                yield dict(seed=seed,rep=rep,arm=arm,q=q,y=y,idx=idx,
                           choose_ns=ask-start,reply_ns=select-ask,update_ns=end-select,total_ns=end-start)


def load(n):
    with gzip.open(f'results/r{n}/tasks.jsonl.gz') as f:
        yield from map(json.loads,f)


def main(root):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    meta = dict(cpu=next(s.strip() for s in Path('/proc/cpuinfo').read_text().splitlines()
                         if s.startswith('model name')),platform=platform.platform(),python=sys.version,
                affinity=cpu,revision=subprocess.getoutput('git rev-parse HEAD'))
    with (root/'meta.json').open('x') as f:
        print(json.dumps(meta,indent=2),file=f)
    with (root/'tasks.jsonl').open('x') as out:
        for ref,row in zip(load(400),load(401),strict=True):
            key = row['key']
            assert key==ref['key']
            trace = next(t for t in ref['runs'] if t['arm']=='H')['trace']
            used = {q for q,_ in trace}
            assert len(used)==48
            gold = bytes(ref['gold'][0]+[ref['gold'][1]])
            buf = bytes.fromhex(row['tables'])
            tables = [buf[i:i+11] for i in range(0,len(buf),11)]
            runs = list(trial(key,tables,used,gold)) if len(tables)>1 else []
            print(json.dumps(dict(key=key,runs=runs)),file=out)


if __name__=='__main__':
    main(Path(sys.argv[1]))
