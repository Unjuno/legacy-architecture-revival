"""Collect only the new batches. Each worker owns a disjoint set of files."""
from pathlib import Path
import json
import sys
from time import perf_counter_ns as now
import numpy as np
from r660 import evaluation,pools
from r621 import teacher,ROOT


def collect(cache,model,out,worker):
    initial,_,short,long = pools(cache)
    dev,_ = evaluation(cache)
    prior = ROOT/'results'
    old = [json.loads(l) for l in (prior/'r638/batches.jsonl').read_text().splitlines()]
    assert [k for r in old if r['split']=='train' for k in r['ids']]==[r['id'] for r in initial]
    assert [r['id'] for r in short]==json.loads((prior/'r645/report.json').read_text())['report']['ids']
    assert [r['id'] for r in long]==json.loads((prior/'r646/report.json').read_text())['report']['long_ids']
    assert [r['id'] for r in dev]==[r['id'] for r in json.loads((prior/'r660/run.json').read_text())['result']['rows']]
    start = now()
    encode = teacher(model,embeddings=True)
    load = now()-start
    with (out/f'worker{worker}.jsonl').open('x') as f:
        for name,rows in [('long',long),('dev',dev)]:
            for i in range(worker*32,len(rows),128):
                start = now()
                z = encode(rows[i:i+32])
                ns = now()-start
                with (cache/f'r661{name}{i}.npy').open('xb') as g:
                    np.save(g,z)
                print(json.dumps(dict(part=name,i=i,n=len(z),ns=ns,load=load)),file=f,flush=True)


if __name__=='__main__':
    collect(*map(Path,sys.argv[1:4]),int(sys.argv[4]))
