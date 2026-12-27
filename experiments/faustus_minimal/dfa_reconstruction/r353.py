"""Matched transfer of calibrated acquisition to five frozen consumers."""
import ctypes as ct
import gzip
import json
import os
from pathlib import Path
import random
import sys
import time

import numpy as np
from r345 import clock,equivalents,loss,m,propose,setup,words
from r350 import Answer,trial
from r352 import factors


def evaluate(lib,old,fit,net):
    key,gold = old['key'],old['gold']
    w = np.asarray(fit['weights'],np.int32)
    priority = dict(L=np.ones(9,np.int32),C=factors(w))
    source = trial(lib,key,gold,w,priority,arms='LC')
    assert source['pool']==old['pool']
    bank = np.frombuffer(bytes.fromhex(source['pool']),np.uint8).reshape(1024,12)
    test = words(key,953000000)
    truth = bytes(m.accepts(*gold,x) for x in test)
    variants = equivalents(*gold)
    row = dict(key=key,gold=gold,common=source['common'])
    rng = random.Random(key+353)
    for s in rng.sample('LC',2):
        path = source[s]
        assert all(path[k]==old[s][k] for k in ('trace','model','labels'))
        trace = path['trace']
        group = row[s] = dict(trace=trace,acquire=path['acquire'])
        base = bytes.fromhex(path['model'])
        for a in rng.sample('BAGUK',5):
            start = clock()
            t,rec,models = propose(None,key,a,trace,bank,base,net)
            assert len(t)==11 and max(t[:10])<5 and t[10]<32
            model = t[:10],t[10]
            built = clock()
            labels = bytes(m.accepts(*model,x) for x in test)
            end = clock()
            if a in 'GUK':
                rec['covered'] = not variants.isdisjoint(models)
            rec.update(build=built-start+(path['select'] if a=='B' else 0),
                       execute=end-built,model=t.hex(),labels=labels.hex(),
                       correct=sum(x==y for x,y in zip(labels,truth)),
                       exact=bool(m.equivalent(model,gold)),errors=loss(t,trace))
            group[a] = rec
    return row


def main(root,so):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    meta,lib = setup(so,cpu,True)
    lib.acquire350.argtypes = [ct.c_void_p,ct.c_void_p,Answer,ct.c_void_p]
    lib.select348.argtypes = [ct.c_void_p]*4
    meta['load'] = []
    source = Path('results/r352')
    fits = json.loads((source/'meta.json').read_text())['fits']
    with gzip.open(source/'tasks.jsonl.gz','rt') as f,(root/'tasks.jsonl').open('x') as dst:
        for i,line in enumerate(f):
            if i%256==0:
                tick = clock()
                with np.load(f'results/r181/{18101+i//256}.npz') as archive:
                    net = tuple(archive[f'arr_{j}'] for j in range(4))
                meta['load'].append(clock()-tick)
            row = evaluate(lib,json.loads(line)['H64'],fits[i//16]['H64'],net)
            print(json.dumps(row,separators=(',',':')),file=dst)
            assert time.process_time()<360
    assert i==767
    meta['cpu_s'] = time.process_time()
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
