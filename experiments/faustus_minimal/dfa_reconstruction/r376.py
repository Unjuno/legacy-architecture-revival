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


def main(root,so,worker,cycle=376):
    arms = {376:"AM",377:"MBNH",378:"MNJST",379:"MCTL"}[cycle]
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    seen,meta,lib = prepare368(so,cpu,native=True)
    for n in [368,369,371,372,373,374,*range(376,cycle)]:
        with gzip.open(f'results/r{n}/tasks.jsonl.gz','rt') as src:
            seen.update(tuple(r['gold'][0]) for r in map(json.loads,src))
    meta['excluded'] = len(seen)
    meta["catalogue_ns"] = meta["setup"]
    solver = bind(lib,worker,meta)
    meta["binding_ns"] = meta["setup"]-meta["catalogue_ns"]
    with gzip.open(root/'tasks.jsonl.gz','xt') as dst:
        for seed in range(cycle*100+1,cycle*100+4):
            selectors = {}
            if cycle==377:
                from r377_policy import policies
                selectors = policies(seed,meta)
            if cycle==379:
                from r379_policy import policies
                selectors = policies(seed,meta,lib)
            if cycle==378:
                from r378_policy import policies
                selectors = policies(seed,meta)
            stream = five_targets(seed,seen)
            for i in range(128):
                key = seed*10000+i
                gold = next(stream)
                row = dict(key=key,gold=gold)
                if i%16==0:
                    tick = clock()
                    flips = np.random.default_rng(key+cycle*1000000).random((64,9))<RATES['H']
                    elapsed = clock()-tick
                    w,p,fit = calibrate(flips)
                    row['cal'] = elapsed+fit['base']+fit['convert']
                row['w'] = w.tolist()
                test = words(key,(cycle+600)*1000000)
                truth = bytes(m.accepts(*gold,x) for x in test)
                rng = random.Random(key+cycle)
                banks = []
                for rep in range(3):
                    for a in rng.sample(arms,len(arms)):
                        rec = run(lib,solver,key,gold,test,w,p['C'],a,3000,banks=banks,selector=selectors.get(a))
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
