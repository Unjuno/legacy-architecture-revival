"""Reassemble both R267 phases for the same serving requests."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import numpy as np
from r264 import ARMS, deploy, prepare


def after(r,x):
    assert r['key']==x['key']
    active = x['active']
    pool = bytes.fromhex(r['short']['final'])
    losses = active['loss']
    ids = sorted(range(16),key=losses.__getitem__)
    final = b''.join(bytes([losses[i]])+pool[12*i+1:12*i+12] for i in ids)
    return dict(r,short=dict(active,final=final.hex()))


if __name__=='__main__':
    root = Path(sys.argv[1])
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    if len(sys.argv)>2:
        deploy(root,sys.argv[2],sys.argv[3],int(sys.argv[4]),ARMS,block=128)
    else:
        for name in ('before','after'):
            (root/name).mkdir()
        with open('results/r267/selected.jsonl') as src, open('results/r267/runs.jsonl') as runs, \
             (root/'before/inputs.jsonl').open('x') as a,(root/'after/inputs.jsonl').open('x') as b:
            for r,x in zip(map(json.loads,src),map(json.loads,runs),strict=True):
                first,last = prepare(r),prepare(after(r,x))
                assert first['truth']==last['truth']
                print(json.dumps(first),file=a)
                print(json.dumps(last),file=b)
                assert time.process_time()<360
        meta = dict(affinity=cpu,python=sys.version,numpy=np.__version__,
                    cpu=subprocess.getoutput("grep -m1 'model name' /proc/cpuinfo"),
                    compiler=subprocess.getoutput('cc -dumpfullversion'),
                    revision=subprocess.getoutput('git rev-parse HEAD'))
        (root/'meta.json').write_text(json.dumps(meta,indent=2))
