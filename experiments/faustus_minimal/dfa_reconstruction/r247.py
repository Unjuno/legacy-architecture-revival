"""Compile by expected disagreement, using exact integer costs."""
import ctypes as ct
import json
from pathlib import Path
import random
import resource
import sys
import time

import numpy as np
from r245 import library, m, predictions, rerank, scan


def costs(votes, weights):
    total = int(weights.sum())
    yes = weights @ votes.astype(np.int64)
    margin = 2*yes-total
    label = np.where(margin==0,votes[0],margin>0)
    mismatch = votes!=label
    hard = mismatch.sum(1)
    # The sum across probes can exceed signed 64 bits.
    excess = mismatch @ np.abs(margin).astype(object)
    return hard,excess+sum(map(int,np.minimum(yes,total-yes)))


def select(lib,key,tables,loss):
    weights = 19**(loss[-1]-loss)
    if weights[0]*2>weights.sum():
        return True,{cap:(0,0,None) for cap in (16,1024)}
    probes = random.Random(key+400000000).choices([0,1],k=256*70)
    votes = predictions(tables,np.array(probes,np.uint8).reshape(256,70))
    hard,risk = costs(votes,weights)
    parts = np.zeros((len(loss),2),np.uint64)
    levels = loss.astype(np.uint8)
    assert tables.flags.c_contiguous and tables.shape==(len(loss),11) and len(loss)<=1024
    lib.costs247(tables.ctypes.data,levels.ctypes.data,len(loss),
                 bytes(97+b for b in probes),parts.ctypes.data)
    assert risk.tolist()==[int(lo)+(int(hi)<<64) for lo,hi in parts]
    result = {}
    for cap in (16,1024):
        h = int(hard[:cap].argmin())
        s = int(risk[:cap].argmin())
        result[cap] = h,s,[int(risk[h]),int(risk[s]),256*int(weights.sum())]
    return False,result


def task(lib,r,ref):
    key = r['key']
    assert key==ref['key']
    extra = r['B']['trace']+(r['A']['trace'] if r['gate'] else [])
    pool = scan(lib,r['trace'])
    ids,loss = rerank(pool,extra)
    tables = np.ascontiguousarray(pool[ids,1:])
    majority,choices = select(lib,key,tables,loss)
    assert majority==ref['majority']
    rec = dict(key=key,majority=majority,rank=ref['rank'])
    bits = random.Random(key+500000000).choices([0,1],k=64*70)
    words = [''.join('ab'[b] for b in bits[i:i+70]) for i in range(0,len(bits),70)]
    target = r['gold'][0]+[r['gold'][1]]
    truth = [m.accepts(*r['gold'],word) for word in words]
    for cap,(h,s,cost) in choices.items():
        old = ref[str(cap)]
        assert h==old['index'] and tables[h].tolist()==old['table']
        t = tables[s].tolist()
        labels = bytes(m.accepts(t[:10],t[10],word) for word in words)
        rec[cap] = dict(index=s,table=t,labels=labels.hex(),exact=t==target,cost=cost,
                        correct=sum(x==y for x,y in zip(labels,truth)))
    return rec


def main(root,path):
    lib = library(path)
    lib.costs247.argtypes = [ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_char_p,ct.c_void_p]
    lib.costs247.restype = None
    root.mkdir()
    with open('results/r242/runs.jsonl') as a, open('results/r246/runs.jsonl') as b, (root/'runs.jsonl').open('x') as f:
        for r,ref in zip(map(json.loads,a),map(json.loads,b),strict=True):
            print(json.dumps(task(lib,r,ref)),file=f,flush=True)
            assert time.process_time()<360
    meta = dict(cpu=m.cpu_model_name(),python=sys.version,numpy=np.__version__,cpu_s=time.process_time(),
                peak_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
