"""Replay R403, then separately time each realized suffix."""
import ctypes as ct
import gzip
import json
from pathlib import Path
import random
import sys
from time import perf_counter_ns as clock
import numpy as np
import r403
from r381 import words, m
from r402 import answer, choose


def timed(row, arm, test, gold, u):
    key = row['key']
    trace = next(t['trace'] for t in row['runs'] if t['arm']=='H')
    start = clock()
    prefix = trace[:47]
    q = trace[47][0]
    w = np.array(row['w'],np.int32)
    bank = np.frombuffer(bytes.fromhex(row['pool']),np.uint8)
    if arm!='B':
        tables,_,_ = r403.solve(prefix,w,bank)
        if len(tables)>1:
            used = {x for x,_ in prefix}
            unused = [x for x in range(511) if x not in used]
            rng = None if arm=='T' else random.Random((40300+int(arm[1]))*10**9+key)
            q = choose(tables,unused,arm[0],rng)
    selected = clock()
    y = answer(gold,q,u)
    winners,_,_ = r403.solve(prefix+[[q,y]],w,bank)
    t = winners[0]
    built = clock()
    labels = bytes(m.accepts(t[:10],t[10],x) for x in test)
    end = clock()
    return dict(arm=arm,q=q,y=y,model=t.hex(),labels=labels.hex(),
                select=selected-start,build=built-selected,execute=end-built,total=end-start)


if __name__=='__main__':
    root = Path(sys.argv[1])
    r403.lib = ct.CDLL(sys.argv[2])
    r403.lib.solve403.argtypes = [ct.c_int]+[ct.c_void_p]*4+[ct.c_int,ct.c_void_p]
    with gzip.open(root/'tasks.jsonl.gz') as src:
        r403.main(root,map(json.loads,src))
    with gzip.open(root/'tasks.jsonl.gz') as src, gzip.open(root/'times.jsonl.gz','xt') as out:
        for row in map(json.loads,src):
            key = row['key']
            test = words(key,981000000)
            gold = bytes(row['gold'][0]+[row['gold'][1]])
            rng = random.Random(key)
            u = [rng.random() for _ in range(48)][-1]
            rng = random.Random(key+404000000)
            for rep in range(3):
                for a in rng.sample(['B','T','R1','R2','R3'],5):
                    print(json.dumps(dict(key=key,rep=rep,**timed(row,a,test,gold,u))),file=out)
