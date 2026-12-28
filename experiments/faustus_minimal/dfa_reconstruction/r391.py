"""Fresh isolated workers, R390 replay."""
import gzip
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import numpy as np
from r381 import inputs,worker,m


def main(root,folder):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    meta = dict(cpu=m.cpu_model_name(),affinity=cpu,python=sys.version,numpy=np.__version__,
                compiler=subprocess.getoutput('g++ -dumpfullversion'),
                revision=subprocess.getoutput('git rev-parse HEAD'),runs=[])
    with gzip.open('results/r390/tasks.jsonl.gz') as src:
        old = list(map(json.loads,src))
    with gzip.open(root/'tasks.jsonl.gz','xt') as dst:
        for seed in range(39001,39004):
            refs = old[(seed-39001)*128:(seed-39000)*128]
            rows,buf = inputs(seed,((tuple(r['gold'][0]),r['gold'][1]) for r in refs))
            rng = random.Random(seed+391)
            records = [dict(key=r['key'],gold=r['gold'],w=r['w'],cal_ns=r.get('cal',0),runs=[]) for r in rows]
            for rep in range(3):
                for arm in rng.sample('SHB',3):
                    run = worker(str(folder/"worker"),seed,'F',np.arange(160675),rows,buf,mode=arm)
                    run.update(arm=arm,rep=rep)
                    meta['runs'].append(run)
                    for row,record in zip(rows,records,strict=True):
                        z = row['F']
                        assert record.setdefault('pool',z['pool'])==z['pool']
                        record['runs'].append(dict(arm=arm,rep=rep,**{
                            k:z[k] for k in ('trace','cost','model','labels','exact','correct','retrieval','selection','build','execute','total','seed_ns','index','upper','scored','visits','leaves')}))
            for record in records:
                print(json.dumps(record,separators=(',',':')),file=dst)
            (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
