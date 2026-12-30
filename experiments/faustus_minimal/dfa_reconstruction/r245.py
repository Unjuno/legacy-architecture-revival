"""Nested likelihood banks, frozen acquisition and student choices."""
import json
from pathlib import Path
import random
import resource
import sys
import time

import numpy as np
from r228 import library, m, scan

caps = (16,64,256,1024)


def rerank(pool, extra):
    loss = pool[:,0].astype(int)
    for q,y in extra:
        state = np.zeros(len(pool),int)
        for bit in bin(q+1)[3:]:
            state = pool[np.arange(len(pool)),1+2*state+int(bit)]
        loss += ((pool[:,11]>>state)&1)!=y
    ids = loss.argsort(kind='stable')
    ids = ids[loss[ids]<=loss.min()+12]
    return ids, loss[ids]


def predictions(tables, bits):
    h = np.zeros((len(tables),len(bits)),np.uint8)
    idx = np.arange(len(tables))[:,None]
    for b in bits.T:
        h = tables[idx,2*h+b]
    return (tables[:,10,None]>>h)&1


def task(lib,r):
    key = r['key']
    x = r['A'] if r['gate'] else r['B']
    extra = r['B']['trace']+(x['trace'] if r['gate'] else [])
    start = time.perf_counter_ns()
    pool = scan(lib,r['trace'])
    ids,loss = rerank(pool,extra)
    tables = pool[ids,1:]
    elapsed = time.perf_counter_ns()-start
    assert ids[:16].tolist()==x['ids'] and loss[:16].tolist()==x['errors']
    probes = random.Random(key+400000000).choices([0,1],k=256*70)
    tests = random.Random(key+500000000).choices([0,1],k=64*70)
    bits = np.array(probes+tests,np.uint8).reshape(320,70)
    target = r['gold'][0]+[r['gold'][1]]
    truth = predictions(np.array([target]),bits[256:])[0]
    assert truth.tolist()==[m.accepts(*r['gold'],''.join('ab'[b] for b in word)) for word in bits[256:]]
    hits = np.flatnonzero((tables==target).all(1))
    rec = dict(key=key,scan_rank_ns=elapsed,rank=int(hits[0])+1 if len(hits) else None,
               truth=bytes(truth.tolist()).hex(),hist=np.bincount(loss-loss[0]).tolist())
    weights = 19**(loss[-1]-loss)
    dominant = 2*weights[0]>np.cumsum(weights)
    needed = 1 if dominant[-1] else len(ids)
    votes = predictions(tables[:needed],bits)
    for cap in caps:
        n = min(cap,len(ids))
        majority = bool(dominant[n-1])
        if majority:
            teacher,choice = votes[0],0
        else:
            margin = weights[:n]@(2*votes[:n].astype(np.int64)-1)
            teacher = np.where(margin==0,votes[0],margin>0)
            choice = int((votes[:16,:256]!=teacher[:256]).sum(1).argmin())
        student = votes[choice,256:]
        rec[cap] = dict(n=n,majority=majority,choice=choice,exact=tables[choice].tolist()==target,
                        labels=bytes(teacher[256:].tolist()).hex(),student=bytes(student.tolist()).hex(),
                        A=int((teacher[256:]==truth).sum()),C=int((student==truth).sum()))
    base = rec[16]
    assert base['majority']==bool(bytes.fromhex(x['bank'])[1])
    assert base['labels']==x['A_labels'] and base['student']==x['C_labels']
    assert tables[base['choice']].tolist()==x['compiled'] and base['exact']==x['C_exact']
    return rec


def main(root,path):
    lib = library(path)
    root.mkdir()
    with open('results/r242/runs.jsonl') as source, (root/'runs.jsonl').open('x') as f:
        for r in map(json.loads,source):
            print(json.dumps(task(lib,r)),file=f)
            assert time.process_time()<360
    meta = dict(cpu=m.cpu_model_name(),python=sys.version,numpy=np.__version__,cpu_s=time.process_time(),
                peak_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
