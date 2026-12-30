"""Frozen wide and narrow banks from identical observations."""
import ctypes as ct
import json
from pathlib import Path
import random
import sys
import time

import numpy as np
from r245 import library, m, predictions, rerank, scan
from r246 import teacher
from r247 import costs, select
from r248 import pack

clock = time.perf_counter_ns


def build(lib,r):
    key = r['key']
    x = r['A'] if r['gate'] else r['B']
    extra = r['B']['trace']+(r['A']['trace'] if r['gate'] else [])
    pool = scan(lib,r['trace'])
    start = clock()
    ids,loss = rerank(pool,extra)
    tables = np.ascontiguousarray(pool[ids,1:])
    weights = 19**(loss[-1]-loss)
    wide = pack(tables,weights)
    middle = clock()
    k = 0
    if len(wide)>13:
        probes = random.Random(key+400000000).choices([0,1],k=256*70)
        votes = predictions(tables,np.array(probes,np.uint8).reshape(256,70))
        k = int(costs(votes,weights)[1].argmin())
    compiled = tables[k].tobytes()
    end = clock()
    narrow = pack(tables[:16],weights[:16])
    packed = clock()
    assert ids[:16].tolist()==x['ids']
    majority, choices = select(lib,key,tables,loss)
    assert choices[1024][1]==k and majority==(len(wide)==13)
    bits = random.Random(key+500000000).choices([0,1],k=64*70)
    words = [''.join('ab'[b] for b in bits[i:i+70]) for i in range(0,len(bits),70)]
    truth = bytes(m.accepts(*r['gold'],w) for w in words)
    votes = predictions(tables,np.array(bits,np.uint8).reshape(64,70))
    labels = dict(d=votes[0],c=votes[k],J=teacher(votes,weights),
                  j=teacher(votes[:16],weights[:16]))
    labels = {a:bytes(v.tolist()).hex() for a,v in labels.items()}
    assert labels['d']==x['D_labels'] and labels['j']==x['A_labels']
    assert bytes.fromhex(labels['c'])==bytes(m.accepts(compiled[:10],compiled[10],w) for w in words)
    shared = r['common_ns']+r['B']['select_ns']+r['gate_ns']+(x['select_ns'] if r['gate'] else 0)
    return dict(key=key,truth=truth.hex(),labels=labels,model=dict(d=tables[0].tobytes().hex(),
                c=compiled.hex(),J=wide.hex(),j=narrow.hex()),shared_ns=shared,
                wide_ns=middle-start,compile_ns=end-middle,narrow_pack_ns=packed-end,
                direct_exact=x['D_exact'],compiled_exact=m.equivalent((compiled[:10],compiled[10]),r['gold']))


if __name__=='__main__':
    root = Path(sys.argv[1])
    lib = library(sys.argv[2])
    lib.costs247.argtypes = [ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_char_p,ct.c_void_p]
    lib.costs247.restype = None
    with (root/'tasks/runs.jsonl').open() as source, (root/'inputs.jsonl').open('x') as f:
        for r in map(json.loads,source):
            print(json.dumps(build(lib,r)),file=f,flush=True)
            assert time.process_time()<360
