"""Fresh isolated workers, new R410 tasks."""
import gzip
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import numpy as np
from r381 import inputs,worker,m,prepare368,five_targets


def main(root,folder,panel=410):
    assert panel in (410,412)
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    meta = dict(cpu=m.cpu_model_name(),affinity=cpu,python=sys.version,numpy=np.__version__,
                compiler=subprocess.getoutput('g++ -dumpfullversion'),
                revision=subprocess.getoutput('git rev-parse HEAD'),runs=[])
    seen,_,_ = prepare368(str(folder/'select.so'),cpu,native=True)
    for n in [368,369,*range(371,375),*range(376,380),381,385,388,389,390,392,395,400,404]+([410] if panel==412 else []):
        with gzip.open(f'results/r{n}/tasks.jsonl.gz','rt') as src:
            seen.update(tuple(r['gold'][0]) for r in map(json.loads,src))
    meta['excluded'] = len(seen)
    with gzip.open(root/'tasks.jsonl.gz','xt') as dst:
        for seed in range(panel*100+1,panel*100+4):
            rows,buf = inputs(seed,five_targets(seed,seen))
            rng = random.Random(seed+panel)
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
    main(Path(sys.argv[1]),Path(sys.argv[2]),*map(int,sys.argv[3:]))
