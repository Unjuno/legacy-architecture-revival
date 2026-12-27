"""Interleave both R286 policies and an identical X student control."""
import json
import os
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch
import r249_deploy as bench

ARMS = 'GJgjcwz'


def archived(arm):
    with open(f'results/r286/{arm}/inputs.jsonl') as f:
        yield from map(json.loads,f)


def combine(root):
    root.mkdir()
    with (root/'inputs.jsonl').open('x') as dst:
        for i,(b,x) in enumerate(zip(archived('B'),archived('X'),strict=True)):
            assert b['key']==x['key']==(38701+i//768)*1000+i%768
            assert b['truth']==x['truth'] and b['gold']==x['gold']
            rec = dict(key=b['key'],truth=b['truth'])
            for field in ('model','labels'):
                rec[field] = dict(J=b[field]['j'],j=x[field]['j'],c=b[field]['c'],w=x[field]['c'])
            print(json.dumps(rec),file=dst)
    assert i==2303
    meta = dict(cpu=subprocess.getoutput("grep -m1 'model name' /proc/cpuinfo"),
                affinity=min(os.sched_getaffinity(0)),python=sys.version,
                compiler=subprocess.getoutput('cc -dumpfullversion'),
                revision=subprocess.getoutput('git rev-parse HEAD'))
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    root = Path(sys.argv[1])
    if len(sys.argv)==2:
        combine(root)
    else:
        with patch.dict(bench.route,z='c'),patch.dict(bench.source,z='w'):
            bench.deploy(root,sys.argv[2],sys.argv[3],int(sys.argv[4]),ARMS,768)
