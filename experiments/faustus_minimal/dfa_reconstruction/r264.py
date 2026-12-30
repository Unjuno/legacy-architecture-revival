"""Prepare fresh requests and independently reconstruct the capped vote."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time

import numpy as np
from r249_deploy import deploy, order

sys.path.insert(0,'scripts')
from test_r250 import predict, student

ARMS = 'gjdc'


def prepare(r):
    key = r['key']
    x = r['short']
    bank = bytes.fromhex(x['bank'])
    table = bytes.fromhex(x['table'])
    assert table==student(key,bank)
    final = bytes.fromhex(x['final'])
    assert len(final)==192
    levels = list(final[::12])
    assert levels==sorted(levels)
    tables = [final[i+1:i+12] for i in range(0,192,12) if final[i]<=levels[0]+12]
    assert all(max(t[:10])<5 and 0<t[10]<31 for t in tables)
    weights = [19**(levels[len(tables)-1]-v) for v in levels[:len(tables)]]
    total = sum(weights)
    if 2*weights[0]>total:
        assert bank==bytes(2)+tables[0]
    else:
        records = b''.join(t+w.to_bytes(8,'little') for t,w in zip(tables,weights))
        assert bank==len(tables).to_bytes(2,'little')+total.to_bytes(8,'little')+records
    target = bytes((*r['gold'][0],r['gold'][1]))
    raw,_ = order(key,0,ARMS)
    truth = bytearray()
    labels = {k:bytearray() for k in 'jdc'}
    for i in range(0,len(raw),70):
        word = [b-97 for b in raw[i:i+70]]
        votes = [predict(t,word) for t in tables]
        yes = sum(w*v for w,v in zip(weights,votes))
        labels['j'].append(votes[0] if 2*yes==total else int(2*yes>total))
        labels['d'].append(votes[0])
        labels['c'].append(predict(table,word))
        truth.append(predict(target,word))
    return dict(key=key,truth=truth.hex(),labels={k:v.hex() for k,v in labels.items()},
                model=dict(j=bank.hex(),c=table.hex(),d=tables[0].hex()),
                compiled_exact=table==target,direct_exact=tables[0]==target,
                build_ns=x['total_ns'])


if __name__=='__main__':
    root = Path(sys.argv[1])
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    if len(sys.argv)>2:
        deploy(root,sys.argv[2],sys.argv[3],int(sys.argv[4]),ARMS)
    else:
        with open('results/r263/runs.jsonl') as src,(root/'inputs.jsonl').open('x') as out:
            for r in map(json.loads,src):
                print(json.dumps(prepare(r)),file=out)
                assert time.process_time()<360
        meta = dict(affinity=cpu,python=sys.version,numpy=np.__version__,
                    cpu=subprocess.getoutput("grep -m1 'model name' /proc/cpuinfo"),
                    compiler=subprocess.getoutput('cc -dumpfullversion'),
                    revision=subprocess.getoutput('git rev-parse HEAD'))
        (root/'meta.json').write_text(json.dumps(meta,indent=2))
