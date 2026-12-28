"""Replace question 48 and integrate the last noisy answer."""
import ctypes as ct
import json
import os
from pathlib import Path
import random
import subprocess
import sys
from time import perf_counter_ns as clock
import numpy as np
from r402 import load,choose,answer


def solve(trace,w,bank):
    start = clock()
    x = np.array(trace,np.int32)
    cost = ct.c_int()
    cap = 64
    while True:
        buf = np.empty((cap,11),np.uint8)
        count = lib.solve403(len(trace),x.ctypes.data,w.ctypes.data,bank.ctypes.data,
                             buf.ctypes.data,cap,ct.byref(cost))
        assert count>0
        if count<=cap:
            break
        cap = count
    tables = [bytes(t) for t in buf[:count]]
    return tables,cost.value,clock()-start


def policy(tables,prefix,original,key):
    if len(tables)==1:
        return dict.fromkeys(['B','T','R1','R2','R3'],original)
    used = {q for q,_ in prefix}
    unused = [q for q in range(511) if q not in used]
    return dict(B=original,T=choose(tables,unused,'T',None),
                **{f'R{i}':choose(tables,unused,'R',random.Random((40300+i)*10**9+key))
                   for i in range(1,4)})


def main(root,rows=None):
    if rows is None:
        root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    meta = dict(cpu=next(s.strip() for s in Path('/proc/cpuinfo').read_text().splitlines()
                         if s.startswith('model name')),affinity=cpu,python=sys.version,numpy=np.__version__,
                revision=subprocess.getoutput('git rev-parse HEAD'))
    with (root/("meta.json" if rows is None else "suffix_meta.json")).open('x') as f:
        print(json.dumps(meta,indent=2),file=f)
    with (root/'tasks.jsonl').open('x') as out:
        for row in (load(400) if rows is None else rows):
            key = row['key']
            z = next(t for t in row['runs'] if t['arm']=='H')
            prefix = z['trace'][:47]
            w = np.array(row['w'],np.int32)
            bank = np.frombuffer(bytes.fromhex(row['pool']),np.uint8)
            tables,cost,elapsed = solve(prefix,w,bank)
            start = clock()
            choices = policy(tables,prefix,z['trace'][47][0],key)
            policy_ns = clock()-start
            rng = random.Random(key)
            u = [rng.random() for _ in range(48)][-1]
            gold = bytes(row['gold'][0]+[row['gold'][1]])
            finals = {}
            for q in sorted(set(choices.values())):
                cases = []
                for y in (0,1):
                    winners,loss,ns = solve(prefix+[[q,y]],w,bank)
                    cases.append(dict(model=winners[0].hex(),cost=loss,ns=ns))
                finals[q] = dict(actual=answer(gold,q,u),cases=cases)
            print(json.dumps(dict(key=key,prefix_ns=elapsed,prefix_cost=cost,
                                  tables=b''.join(tables).hex(),choices=choices,policy_ns=policy_ns,
                                  finals=finals),separators=(',',':')),file=out)


if __name__=='__main__':
    lib = ct.CDLL(sys.argv[2])
    lib.solve403.argtypes = [ct.c_int]+[ct.c_void_p]*4+[ct.c_int,ct.c_void_p]
    main(Path(sys.argv[1]))
