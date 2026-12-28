"""Select C or G for a block using an independent parity reference."""
import json
import os
from pathlib import Path
import random
import subprocess
import sys
from time import perf_counter_ns as clock

WORDS = ('aaaa','aaab','aaba','aabb','abaa','abab','abba','abbb',
         'aaabaaa','bbbbaaba')
CHANNELS = ((1,9),(5,20),(20,5),(30,30))


def stop(replies):
    if len(replies)!=len(WORDS) or any(type(y)!=int or y not in (0,1) for y in replies):
        raise ValueError('expected ten binary replies')
    return sum((x.count('b')%2)!=y for x,y in zip(WORDS,replies))>=2


def respond(word,rate,u):
    state = 0
    for symbol in word:
        state = (state,1-state)[symbol=='b']
    return state^int(u<rate/100)


def main(root):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    meta = dict(cpu=subprocess.getoutput("grep -m1 'model name' /proc/cpuinfo"),
                affinity=cpu,python=sys.version,revision=subprocess.getoutput('git rev-parse HEAD'),
                words=WORDS,channels=CHANNELS)
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    with (root/'checks.jsonl').open('x') as dst:
        for seed in range(41401,41404):
            rng = random.Random(seed)
            for block in range(6):
                u = [rng.random() for _ in WORDS]
                for short,long in CHANNELS:
                    replies = [respond(x,short if len(x)<=6 else long,v) for x,v in zip(WORDS,u)]
                    start = clock()
                    decision = stop(replies)
                    ns = clock()-start
                    print(json.dumps(dict(seed=seed,block=block,rates=[short,long],
                                          replies=replies,stop=decision,ns=ns)),file=dst)


if __name__=='__main__':
    main(Path(sys.argv[1]))
