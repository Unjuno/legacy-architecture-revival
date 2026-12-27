"""Prepare exact compact teachers and frozen references outside serving."""
import json
from pathlib import Path
import random
import struct
import sys
import time

import numpy as np
from r245 import library, predictions, rerank, scan
from r247 import costs

clock = time.perf_counter_ns


def read(run):
    with open(f'results/r{run}/runs.jsonl') as f:
        return list(map(json.loads,f))


def pack(tables,w):
    if 2*w[0]>w.sum():
        return bytes(2)+tables[0].tobytes()
    return struct.pack('<HQ',len(w),int(w.sum()))+b''.join(
        t.tobytes()+struct.pack('<Q',v) for t,v in zip(tables,w))


def build(lib,r,t,s):
    key = r['key']
    assert key==t['key']==s['key']
    x = r['A'] if r['gate'] else r['B']
    extra = r['B']['trace']+(x['trace'] if r['gate'] else [])
    pool = scan(lib,r['trace'])
    start = clock()
    ids,loss = rerank(pool,extra)
    tables = np.ascontiguousarray(pool[ids,1:])
    weights = 19**(loss[-1]-loss)
    bank = pack(tables,weights)
    middle = clock()
    k = 0
    if len(bank)>13:
        probes = random.Random(key+400000000).choices([0,1],k=256*70)
        votes = predictions(tables,np.array(probes,np.uint8).reshape(256,70))
        k = int(costs(votes,weights)[1].argmin())
    compiled = tables[k].tolist()
    end = clock()
    a,c = t['1024'],s['1024']
    assert compiled==c['table'] and k==c['index']
    assert (len(bank)==13)==a['majority'] and len(bank)>=13
    assert all(v<5 for v in tables[:,:10].max(axis=0)) and tables[:,10].max()<32
    shared = r['common_ns']+r['B']['select_ns']+r['gate_ns']+(x['select_ns'] if r['gate'] else 0)
    log = dict(key=key,bank=bank.hex(),model=tables[0].tolist(),compiled=compiled,
               total_ns=shared,teacher_ns=middle-start,compile_ns=end-middle)
    score = dict(key=key,dominant=a['majority'],D_exact=x['D_exact'],C_exact=c['exact'],
                 D=[x['D']/64],A=[a['A']/64],C=[c['correct']/64])
    outputs = dict(D=x['D_labels'],A=a['labels'],C=c['labels'])
    ref = dict(key=key,outputs={k:list(bytes.fromhex(v)) for k,v in outputs.items()})
    return log,score,ref


if __name__=="__main__":
    dest = Path(sys.argv[1])
    lib = library(sys.argv[2])
    with (dest/'acquired.jsonl').open('x') as logs, (dest/'scores.jsonl').open('x') as scores:
        for i,args in enumerate(zip(read(242),read(245),read(247),strict=True)):
            log,score,ref = build(lib,*args)
            print(json.dumps(log),file=logs)
            print(json.dumps(score),file=scores)
            with (dest/f"{log['key']//1000}.jsonl").open('a' if i%256 else 'x') as f:
                print(json.dumps(ref),file=f)
            assert time.process_time()<360
