"""Compile a bounded batch-size table. No rates enter the executor."""
from itertools import product
import gzip
import json
from math import prod
import os
from pathlib import Path
import random
import subprocess
import sys
from time import perf_counter_ns as clock
from r414 import WORDS,CHANNELS


def compile_table():
    # Heap index is a leading one followed by observed mismatch bits.
    mass = [0]*2048
    value = [0]*2048
    table = bytearray(1024)
    for i,bits in enumerate(product((0,1),repeat=10)):
        mass[1024+i] = sum(prod(p if b else 100-p for b,p in zip(bits,[s]*8+[l]*2))
                           for s,l in CHANNELS)
    for h in range(1023,0,-1):
        mass[h] = mass[2*h]+mass[2*h+1]
        n = h.bit_length()-1
        errors = h.bit_count()-1
        if errors>=2 or n-errors>=9:
            continue
        value[h],table[h] = min(((k+1)*mass[h]+sum(value[h<<k:(h+1)<<k]),k)
                                for k in range(1,11-n))
    return bytes(table),value[1]/mass[1]


def execute(ask,arm,table):
    n,errors,h,rounds = 0,0,1,0
    while errors<2 and n-errors<9:
        k = table[h] if arm=='D' else min(10-n,dict(F=10,S=1,P=2,B=5)[arm])
        if not 1<=k<=10-n:
            raise ValueError('illegal probe batch')
        replies = ask(n,k)
        if len(replies)!=k or any(type(y)!=int or y not in (0,1) for y in replies):
            raise ValueError('invalid reply')
        for y in replies:
            bit = (WORDS[n].count('b')%2)^y
            h = 2*h+bit
            errors += bit
            n += 1
        rounds += 1
    return errors>=2,n,rounds


def main(root):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    start = clock()
    table,objective = compile_table()
    elapsed = clock()-start
    (root/'schedule.bin').write_bytes(table)
    meta = dict(cpu=subprocess.getoutput("grep -m1 'model name' /proc/cpuinfo"),affinity=cpu,
                revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
                compile_ns=elapsed,objective=objective)
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    rng = random.Random(415)
    with gzip.open(root/'runs.jsonl.gz','xt') as dst:
        for i,bits in enumerate(product((0,1),repeat=10)):
            def ask(n,k):
                return bits[n:n+k]
            for rep in range(3):
                for a in rng.sample('FSPBD',5):
                    start = clock()
                    decision,n,r = execute(ask,a,table)
                    ns = clock()-start
                    print(json.dumps([i,rep,a,decision,n,r,ns]),file=dst)


if __name__=='__main__':
    main(Path(sys.argv[1]))
