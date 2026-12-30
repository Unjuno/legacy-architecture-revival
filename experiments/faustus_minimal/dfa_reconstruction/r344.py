"""Replay sequential acquisition before cap-16 compilation."""
import gzip
import json
import os
from pathlib import Path
import sys
import time
import numpy as np

from r339 import clock, setup, task
from r245 import rerank
from r250 import construct
from r264 import prepare


def build(lib, ref, key):
    row = task(lib, ref['key'], ref['gold'], None, True, policies='D')
    d = row['D']
    assert row['pool']==ref['pool']
    assert all(d[f]==ref['D'][f] for f in ('trace','model','labels'))
    direct = row['common']+d['rank']+d['select']
    start = clock()
    pool = np.frombuffer(bytes.fromhex(row['pool']),np.uint8).reshape(1024,12)
    ids,loss = rerank(pool,d['trace'][36:])
    assert len(ids)>=16
    ranked = pool[ids[:16]]
    ranked[:,0] = loss[:16]
    pack,compile_ns,bank,table,*_ = construct(key,ranked,loss[:16],16)
    assert len(table)==11 and max(table[:10])<5 and 0<table[10]<31
    elapsed = clock()-start
    short = dict(bank=bank.hex(),table=table.hex(),final=ranked.tobytes().hex(),
                 total_ns=direct+elapsed)
    result = prepare(dict(key=key,gold=row['gold'],short=short))
    assert result['model']['d']==d['model']
    result.update(acquisition_key=row['key'],direct_ns=direct,pack_ns=pack,
                  compile_ns=compile_ns,other_ns=elapsed-pack-compile_ns,final=short['final'])
    return result


def main(root,so):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    meta,lib = setup(so,cpu,True)
    meta['setup_ns'] = meta.pop('setup')
    with gzip.open('results/r343/tasks.jsonl.gz','rt') as src,(root/'inputs.jsonl').open('x') as dst:
        for i,line in enumerate(src):
            if i%1024>=256:
                continue
            r = json.loads(line)
            assert r['key']==(34301+i//1024)*10000+i%1024
            key = (44401+i//1024)*1000+i%1024
            print(json.dumps(build(lib,r,key)),file=dst)
            assert time.process_time()<360
    assert i==3071
    meta['cpu_s'] = time.process_time()
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
