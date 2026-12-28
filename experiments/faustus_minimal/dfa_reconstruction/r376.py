"""Joint accuracy and latency trial on new graphs."""
import gzip
import json
import os
from pathlib import Path
import random
import sys
import numpy as np
from r375 import run, bind, clock, words, m, calibrate, RATES
from r368 import prepare368, five_targets


def main(root,so,worker):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    seen,meta,lib = prepare368(so,cpu,native=True)
    for n in (368,369,371,372,373,374):
        with gzip.open(f'results/r{n}/tasks.jsonl.gz','rt') as src:
            seen.update(tuple(r['gold'][0]) for r in map(json.loads,src))
    meta['excluded'] = len(seen)
    solver = bind(lib,worker,meta)
    with gzip.open(root/'tasks.jsonl.gz','xt') as dst:
        for seed in range(37601,37604):
            stream = five_targets(seed,seen)
            for i in range(128):
                key = seed*10000+i
                gold = next(stream)
                row = dict(key=key,gold=gold)
                if i%16==0:
                    tick = clock()
                    flips = np.random.default_rng(key+376000000).random((64,9))<RATES['H']
                    elapsed = clock()-tick
                    w,p,fit = calibrate(flips)
                    row['cal'] = elapsed+fit['base']+fit['convert']
                row['w'] = w.tolist()
                test = words(key,976000000)
                truth = bytes(m.accepts(*gold,x) for x in test)
                rng = random.Random(key+376)
                banks = []
                for rep in range(3):
                    for a in rng.sample('AM',2):
                        rec = run(lib,solver,key,gold,test,w,p['C'],a,3000,banks=banks)
                        if not rep:
                            raw = bytes.fromhex(rec['model'])
                            labels = bytes.fromhex(rec['labels'])
                            row[a] = dict(exact=bool(m.equivalent((raw[:10],raw[10]),gold)),
                                          correct=sum(x==y for x,y in zip(labels,truth)),samples=[])
                        for k in ('model','labels','cost','trace'):
                            v = rec.pop(k)
                            assert row[a].setdefault(k,v)==v
                        row[a]['samples'].append(dict(rep=rep,**rec))
                assert len(set(banks))==1
                row['pool'] = banks[0].hex()
                print(json.dumps(row,separators=(',',':')),file=dst)
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),*sys.argv[2:])
