"""Paired timing on archived four-answer loss vectors."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import numpy as np
from r257 import clock, construct, count, m

BUDGETS = [0,16,64,256]


def measure(r,x,i):
    key = r['key']
    assert key==x['key']
    ref = x['active']
    pool = np.frombuffer(bytes.fromhex(r['short']['final']),np.uint8).reshape(16,12)
    loss = np.array(ref['loss'],int)
    target = bytes((*r['gold'][0],r['gold'][1]))
    voting = len(ref['bank'])>26
    common = x['common_ns']+ref['total_ns']-ref['pack_ns']-ref['compile_ns']
    results = {}
    samples = []
    for j in range(4):
        first = (i+j)%4
        for n in BUDGETS[first:]+BUDGETS[:first]:
            start = clock()
            if n:
                _,_,bank,table,_,_,_ = construct(key,pool,loss,16,probe_count=n)
            else:
                table = pool[loss.argmin(),1:].tobytes()
            elapsed = clock()-start
            if n:
                assert bank.hex()==ref['bank']
            assert results.setdefault(n,table)==table
            samples.append([n,elapsed])
    assert results[256].hex()==ref['table'] and results[0].hex()==x['direct']['table']
    return dict(key=key,voting=voting,common_ns=common,samples=samples,
                table={n:t.hex() for n,t in results.items()},
                hits={n:count(t,target,70) for n,t in results.items()},
                exact={n:t==target for n,t in results.items()})


if __name__=='__main__':
    root = Path(sys.argv[1])
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    with open('results/r270/selected.jsonl') as a,open('results/r270/runs.jsonl') as b, \
         (root/'runs.jsonl').open('x') as log:
        for i,(r,x) in enumerate(zip(map(json.loads,a),map(json.loads,b),strict=True)):
            print(json.dumps(measure(r,x,i)),file=log,flush=True)
            assert time.process_time()<360
    meta = dict(cpu=m.cpu_model_name(),affinity=cpu,python=sys.version,numpy=np.__version__,
                cpu_s=time.process_time(),revision=subprocess.getoutput('git rev-parse HEAD'))
    (root/'meta.json').write_text(json.dumps(meta,indent=2))
