"""Nested observation budgets with frozen questions and common test words."""
from contextlib import ExitStack
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import numpy as np
from r250 import construct
from r260 import scan
from r264 import prepare
from r273 import clock, library, m
from r251_exact import run


def inputs(lib,r,key):
    trace = r['arms']['0']['trace']
    start = clock()
    pool = scan(lib,trace[:40])
    loss = pool[:,0].astype(int)
    shared = clock()-start
    for n in range(40,49):
        if n>40:
            start = clock()
            q,y = trace[n-1]
            state = np.zeros(len(pool),int)
            for ch in m.WORDS[q]:
                state = pool[np.arange(len(pool)),1+2*state+(ch=='b')]
            loss += ((pool[:,11]>>state)&1)!=y
            shared += clock()-start
        start = clock()
        pack,compile_ns,bank,table,*_ = construct(key,pool,loss,16)
        elapsed = clock()-start
        ids = loss.argsort(kind='stable')[:16]
        top = pool[ids]
        top[:,0] = loss[ids]
        for row in top:
            assert row[0]==sum(run(row[1:].tobytes(),bin(q+1)[3:])!=y for q,y in trace[:n])
        short = dict(bank=bank.hex(),table=table.hex(),final=top.tobytes().hex(),
                     total_ns=shared+elapsed)
        record = prepare(dict(key=key,gold=r['gold'],short=short))
        record.update(key_source=r['key'],final=short['final'],prefix_ns=shared,
                      pack_ns=pack,compile_ns=compile_ns)
        yield n,record


def main(root,path):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    start = clock()
    lib = library(path)
    setup = clock()-start
    with ExitStack() as stack,open('results/r282_retry/runs.jsonl') as src:
        files = {}
        for n in range(40,49):
            folder = root/str(n)
            folder.mkdir()
            files[n] = stack.enter_context((folder/'inputs.jsonl').open('x'))
        for i,r in enumerate(map(json.loads,src)):
            assert r['key']==(28301+i//256)*10000+i%256
            key = (38501+i//256)*1000+i%256
            for n,record in inputs(lib,r,key):
                print(json.dumps(record),file=files[n])
            assert time.process_time()<600
        assert i==767
    meta = dict(cpu=m.cpu_model_name(),affinity=cpu,python=sys.version,numpy=np.__version__,
                setup_ns=setup,cpu_s=time.process_time(),compiler=subprocess.getoutput('cc -dumpfullversion'),
                revision=subprocess.getoutput('git rev-parse HEAD'))
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
