"""Matched shortlist refresh, with an exhaustive rank audit."""
import ctypes as ct
import json
from pathlib import Path
import random
import sys
import time

import numpy as np
from r253 import clock, count, library, m, scan, update
from r250 import construct
from test_r250 import student


def order(pool,mid,last):
    at40 = pool[:,0].astype(int)
    at48 = update(pool,mid)
    at52 = update(pool,mid+last)
    result = pool[np.lexsort((at40,at48,at52))]
    result[:,0] = np.sort(at52)
    return result


def task(lib,t,ref):
    key = t['key']
    mid = t['B']['trace']+t['A']['trace']
    last = ref['balance']['trace']
    trace = np.array(t['trace']+mid+last,np.int32)
    assert trace.shape==(52,2)
    start = clock()
    original = scan(lib,t['trace'])
    initial = clock()-start
    start = clock()
    frozen = order(original,mid,last)[:16]
    frozen_ns = clock()-start
    start = clock()
    pool = np.empty_like(original)
    assert lib.refresh256(trace.ctypes.data,pool.ctypes.data)==1024
    scan_ns = clock()-start
    start = clock()
    # Restore the 40-answer losses on the new pool. Input order breaks
    # remaining ties by catalogue ID within each 52-answer loss.
    prefix = pool.copy()
    prefix[:,0] = 0
    prefix[:,0] = update(prefix,t['trace'])
    fresh = order(prefix,mid,last)[:16]
    sort_ns = clock()-start
    target = bytes(t['gold'][0]+[t['gold'][1]])
    expected = np.empty((2,16,12),np.uint8)
    ranks = np.empty(2,np.int32)
    start = clock()
    n = lib.audit256(trace.ctypes.data,target,expected.ctypes.data,ranks.ctypes.data)
    audit_ns = clock()-start
    assert n>1024
    fallback = bool(pool[-1,0]<=pool[15,0])
    if fallback:
        fresh = expected[0]
    assert np.array_equal(expected[0],fresh) and np.array_equal(expected[1],pool[:16])
    assert (ranks[1]<=1024)==any(bytes(a[1:])==target for a in original)
    rec = dict(key=key,initial_ns=initial,frozen_ns=frozen_ns,scan_ns=scan_ns,
               sort_ns=sort_ns,audit_ns=audit_ns,fallback=fallback,catalogue=n,
               rank52=int(ranks[0]),rank40=int(ranks[1]))
    arms = dict(frozen=frozen,fresh=fresh,plain=pool[:16])
    for name in random.Random(key).sample(list(arms),3):
        a = arms[name]
        prep,comp,bank,table,tables,levels,k = construct(key,a,a[:,0].astype(int),16)
        assert student(key,bank)==table
        rec[name] = dict(bank_ns=prep,compile_ns=comp,table=table.hex(),choice=k,
                         tables=[bytes(v).hex() for v in tables],loss=levels.tolist(),
                         exact=table==target,included=target.hex() in [bytes(v).hex() for v in tables],
                         majority=len(bank)==13,hits=count(table,target,70))
    for k in ('hits','table','included','exact','loss'):
        assert rec['frozen'][k]==ref['balance'][k]
    return rec


if __name__=='__main__':
    root = Path(sys.argv[1])
    root.mkdir()
    start = clock()
    lib = library(sys.argv[2])
    setup = clock()-start
    lib.refresh256.argtypes = [ct.c_void_p]*2
    lib.audit256.argtypes = [ct.c_void_p,ct.c_char_p,ct.c_void_p,ct.c_void_p]
    tasks = {r['key']:r for r in map(json.loads,open('results/r249/tasks/runs.jsonl'))}
    with open('results/r255/runs.jsonl') as src, (root/'runs.jsonl').open('x') as out:
        for ref in map(json.loads,src):
            print(json.dumps(task(lib,tasks[ref['key']],ref)),file=out,flush=True)
            assert time.process_time()<360
    (root/'meta.json').write_text(json.dumps(dict(cpu=m.cpu_model_name(),python=sys.version,
        numpy=np.__version__,setup_ns=setup,cpu_s=time.process_time()),indent=2))
