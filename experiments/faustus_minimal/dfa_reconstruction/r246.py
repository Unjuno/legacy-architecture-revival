"""Vary student prefix only, holding the teacher and probe panel fixed."""
import ctypes as ct
import json
from pathlib import Path
import random
import resource
import sys
import time

import numpy as np
from r245 import caps, library, m, predictions, rerank, scan


def teacher(votes, weights):
    margin = weights @ (2*votes.astype(np.int64)-1)
    return np.where(margin==0,votes[0],margin>0)


def compile_options(lib,key,tables,loss,weights,majority):
    probes = random.Random(key+400000000).choices([0,1],k=256*70)
    bits = np.array(probes,np.uint8).reshape(256,70)
    votes = predictions(tables,bits)
    labels = votes[0] if majority else teacher(votes,weights)
    errors = (votes!=labels).sum(1)
    choices = {cap:int(errors[:cap].argmin()) for cap in caps}
    # A strict majority proves zero error for the first model. Otherwise
    # independently check the entire error vector and stable minimizers.
    if majority:
        assert not any(choices.values()) and errors[0]==0
    else:
        check = np.zeros(len(loss),np.int32)
        levels = loss.astype(np.uint8)
        assert tables.flags.c_contiguous and tables.shape==(len(loss),11)
        lib.verify246(tables.ctypes.data,levels.ctypes.data,len(loss),
                      bytes(97+b for b in probes),check.ctypes.data)
        assert np.array_equal(check,errors)
    return choices,errors


def run(lib,r,ref):
    key = r['key']
    assert key==ref['key']
    extra = r['B']['trace']+(r['A']['trace'] if r['gate'] else [])
    pool = scan(lib,r['trace'])
    ids,loss = rerank(pool,extra)
    tables = np.ascontiguousarray(pool[ids,1:])
    weights = 19**(loss[-1]-loss)
    majority = bool(2*weights[0]>weights.sum())
    old = ref['1024']
    assert len(ids)==old['n'] and majority==old['majority']
    choices,errors = compile_options(lib,key,tables,loss,weights,majority)
    assert choices[16]==old['choice']
    tests = random.Random(key+500000000).choices([0,1],k=64*70)
    bits = np.array(tests,np.uint8).reshape(64,70)
    votes = predictions(tables[:1] if majority else tables,bits)
    labels = votes[0] if majority else teacher(votes,weights)
    assert bytes(labels.tolist()).hex()==old['labels']
    truth = np.frombuffer(bytes.fromhex(ref['truth']),np.uint8)
    target = r['gold'][0]+[r['gold'][1]]
    hits = np.flatnonzero((tables==target).all(1))
    rank = int(hits[0])+1 if len(hits) else None
    assert rank==ref['rank']
    rec = dict(key=key,rank=rank,majority=majority,
               target_error=int(errors[rank-1]) if rank else None)
    for cap,i in choices.items():
        rec[cap] = dict(index=i,probe=int(errors[i]),test=int((votes[i]!=labels).sum()),
                        correct=int((votes[i]==truth).sum()),exact=rank==i+1,
                        table=tables[i].tolist(),labels=bytes(votes[i].tolist()).hex())
    assert rec[16]['labels']==old['student'] and rec[16]['correct']==old['C']
    return rec


def main(root,path):
    lib = library(path)
    lib.verify246.argtypes = [ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_char_p,ct.c_void_p]
    lib.verify246.restype = None
    root.mkdir()
    with open('results/r242/runs.jsonl') as a, open('results/r245/runs.jsonl') as b, (root/'runs.jsonl').open('x') as f:
        for r,ref in zip(map(json.loads,a),map(json.loads,b),strict=True):
            print(json.dumps(run(lib,r,ref)),file=f,flush=True)
            assert time.process_time()<360
    meta = dict(cpu=m.cpu_model_name(),python=sys.version,numpy=np.__version__,cpu_s=time.process_time(),
                peak_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
