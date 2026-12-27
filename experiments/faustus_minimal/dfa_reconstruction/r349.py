"""Weight retrieval and final selection independently on a common transcript."""
import ctypes as ct
import gzip
import json
import os
from pathlib import Path
import random
import sys
import time
import numpy as np
from r348 import supply,clock,excluded,five_targets,setup,words,m


def trial(lib,key,gold,weights):
    bank,j,trace,supplier = supply(lib,key,gold,'H')
    test = words(key,900000000)
    truth = bytes(m.accepts(*gold,w) for w in test)
    target = list(gold[0])+[gold[1]]
    row = dict(key=key,gold=gold,trace=trace,supply=supplier,pool=bank.tobytes().hex())
    for a in random.Random(key+349).sample(['D','LC','EC','LM','EM'],5):
        tick = clock()
        if a=='D':
            tables = bank[:,1:]
            k = j
        else:
            w = weights[a[1]]
            x = np.asarray(trace,np.int32)
            if a[0]=='E':
                tables = np.empty((1024,11),np.uint8)
                assert lib.retrieve349(x.ctypes.data,w.ctypes.data,tables.ctypes.data)==1024
            else:
                tables = np.ascontiguousarray(bank[:,1:])
            k = lib.choose349(x.ctypes.data,w.ctypes.data,tables.ctypes.data)
        assert 0<=k<1024
        raw = bytes(tables[k])
        assert len(raw)==11 and max(raw[:10])<5 and 0<raw[10]<31
        model = raw[:10],raw[10]
        built = clock()
        labels = bytes(m.accepts(*model,w) for w in test)
        end = clock()
        rec = dict(build=built-tick,execute=end-built,model=raw.hex(),labels=labels.hex(),
                   covered=bool((tables==target).all(1).any()),exact=bool(m.equivalent(model,gold)),
                   correct=sum(x==y for x,y in zip(labels,truth)))
        if a[0]=='E':
            rec['tables'] = tables.tobytes().hex()
        row[a] = rec
    return row


def main(root, so):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0, {cpu})
    seen = excluded(True)
    with open('results/r340/tasks.jsonl') as f:
        seen.update(tuple(r['gold'][0]) for r in map(json.loads, f))
    with gzip.open('results/r341/tasks.jsonl.gz','rt') as f:
        seen.update(tuple(r['gold'][0]) for r in map(json.loads, f))
    with gzip.open("results/r342/tasks.jsonl.gz","rt") as f:
        seen.update(tuple(r["gold"][0]) for r in map(json.loads, f))
    with gzip.open("results/r343/tasks.jsonl.gz","rt") as f:
        seen.update(tuple(r["gold"][0]) for r in map(json.loads, f))
    with gzip.open("results/r346/tasks.jsonl.gz","rt") as f:
        seen.update(tuple(r["gold"][0]) for r in map(json.loads, f))
    with gzip.open("results/r347/tasks.jsonl.gz","rt") as f:
        seen.update(tuple(r["gold"][0]) for r in map(json.loads, f))
    with gzip.open("results/r348/tasks.jsonl.gz","rt") as f:
        seen.update(tuple(r["gold"][0]) for r in map(json.loads, f))
    meta, lib = setup(so, cpu, True)
    for fn in (lib.retrieve349,lib.choose349):
        fn.argtypes = [ct.c_void_p]*3
    meta['excluded'] = len(seen)
    meta['fits'] = [f['H'] for f in json.loads(Path('results/r348/meta.json').read_text())['fits']]
    with gzip.open(root/'tasks.jsonl.gz','xt',compresslevel=1) as dst:
        for j,fit in enumerate(meta['fits']):
            seed = 34901+j
            weights = {a:np.array(fit['weights'][a],np.int32) for a in 'CM'}
            stream = five_targets(seed,seen)
            for i in range(512):
                row = trial(lib,seed*10000+i,next(stream),weights)
                print(json.dumps(row,separators=(',',':')),file=dst)
                assert time.process_time()<360
    meta['cpu_s'] = time.process_time()
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
