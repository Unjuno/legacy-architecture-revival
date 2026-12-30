"""Fresh isolated workers, R385 replay."""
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
    with gzip.open('results/r385/tasks.jsonl.gz') as src:
        old = list(map(json.loads,src))
    with gzip.open(root/'tasks.jsonl.gz','xt') as dst:
        for seed in range(38501,38504):
            refs = old[(seed-38501)*128:(seed-38500)*128]
            rows,buf = inputs(seed,((tuple(r['gold'][0]),r['gold'][1]) for r in refs))
            rng = random.Random(seed+387)
            records = [dict(key=r['key'],gold=r['gold'],w=r['w'],cal_ns=r.get('cal',0),runs=[]) for r in rows]
            model = folder/'weights'
            with np.load(f'results/r339/{seed-4600}.npz') as net:
                model.write_bytes(b''.join(x.tobytes() for x in net.values()))
            for rep in range(3):
                for arm in rng.sample('SHB',3):
                    run = worker(str(folder/"worker"),seed,'F',np.arange(160675),rows,buf,mode=arm,model=str(model) if arm=="H" else None)
                    run.update(arm=arm,rep=rep)
                    meta['runs'].append(run)
                    for ref,row,record in zip(refs,rows,records,strict=True):
                        z = row['F']
                        assert ref['key']==row['key'] and ref['w']==row['w'] and ref['pool']==z['pool']
                        prev = next(t for t in ref['runs'] if t['arm']=='B')
                        assert z['trace'][:36]==prev['trace'][:36]
                        if arm=='B':
                            assert all(z[k]==prev[k] for k in ('trace','model','cost','labels'))
                        assert record.setdefault('pool',z['pool'])==z['pool']
                        record['runs'].append(dict(arm=arm,rep=rep,**{
                            k:z[k] for k in ('trace','cost','model','labels','exact','correct','retrieval','selection','build','execute','total','seed_ns','index','upper','scored','visits','leaves')}))
            for record in records:
                print(json.dumps(record,separators=(',',':')),file=dst)
            (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
