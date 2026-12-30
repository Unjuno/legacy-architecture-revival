"""Fresh isolated workers, matched to the archived R381 full catalogue."""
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
    with gzip.open('results/r381/tasks.jsonl.gz','rt') as src, gzip.open(root/'tasks.jsonl.gz','xt') as dst:
        for seed in range(38101,38104):
            old = [json.loads(next(src)) for _ in range(128)]
            stream = ((tuple(r['gold'][0]),r['gold'][1]) for r in old)
            rows,buf = inputs(seed,stream)
            rng = random.Random(seed+384)
            records = [dict(key=r['key'],runs=[]) for r in rows]
            for rep in range(3):
                for arm in rng.sample('SHB',3):
                    run = worker(str(folder/"worker"),seed,'F',np.arange(160675),rows,buf,mode=arm)
                    run.update(arm=arm,rep=rep)
                    meta['runs'].append(run)
                    for ref,row,record in zip(old,rows,records,strict=True):
                        assert ref['key']==row['key'] and ref['w']==row['w']
                        z = row['F']
                        for k in (('pool',) if arm!='B' else ('pool','trace','model','cost','labels','exact','correct')):
                            if z[k]!=ref['F'][k]:
                                raise ValueError((seed,arm,rep,row['key'],k))
                        record['runs'].append(dict(arm=arm,rep=rep,**{
                            k:z[k] for k in ('trace','cost','model','labels','exact','correct','retrieval','selection','build','execute','total','seed_ns','index','upper','scored','visits','leaves')}))
            for record in records:
                print(json.dumps(record,separators=(',',':')),file=dst)
            (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
