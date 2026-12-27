"""Refresh the hypothesis set before four matched noisy questions."""
import ctypes as ct
import json
from pathlib import Path
import random
import sys
import time
import numpy as np

from r254 import ask
from r256 import clock, construct, count, library, m, order, scan, student, update


def task(lib,t,prior):
    key = t['key']
    mid = t['B']['trace']+t['A']['trace']
    prefix = t['trace']+mid
    trace = np.array(prefix,np.int32)
    assert trace.shape==(48,2)
    original = scan(lib,t['trace'])
    start = clock()
    loss = update(original,mid)
    original[:,0] = loss
    late = original[loss.argsort(kind='stable')[:256]]
    late_ns = clock()-start
    start = clock()
    early = np.empty_like(late)
    assert lib.early257(trace.ctypes.data,early.ctypes.data)==256
    early_ns = clock()-start
    rng = random.Random(key)
    flips = [int(rng.random()<.05) for _ in range(52)][48:]

    def answer(q,j):
        return m.accepts(*t['gold'],m.WORDS[q])^flips[j]

    rec = dict(key=key,shared=len(set(map(bytes,early)) & set(map(bytes,late))))
    for name in random.Random(key).sample(['late','early'],2):
        candidates = late if name=='late' else early
        start = clock()
        last = ask(candidates,answer)
        asked = clock()
        obs = np.array(prefix+last,np.int32)
        full = np.empty_like(original)
        assert lib.refresh256(obs.ctypes.data,full.ctypes.data)==1024
        fallback = bool(full[-1,0]<=full[15,0])
        base = full.copy()
        base[:,0] = 0
        base[:,0] = update(base,t['trace'])
        final = order(base,mid,last)[:16]
        ranked = clock()
        expected = np.empty((2,16,12),np.uint8)
        check = np.empty_like(early)
        ranks = np.empty(2,np.int32)
        target = bytes(t['gold'][0]+[t['gold'][1]])
        n = lib.audit257(obs.ctypes.data,target,expected.ctypes.data,ranks.ctypes.data,check.ctypes.data)
        audit_ns = clock()-ranked
        assert n==3705306 and np.array_equal(check,early)
        if fallback:
            final = expected[0]
        assert np.array_equal(final,expected[0])
        prep,comp,bank,compiled,tables,levels,k = construct(key,final,final[:,0].astype(int),16)
        assert compiled==student(key,bank)
        rec[name] = dict(trace=last,rank52=int(ranks[0]),fallback=fallback,
                         questions_pool=candidates.tobytes().hex(),
                         tables=[bytes(x).hex() for x in tables],loss=levels.tolist(),
                         table=compiled.hex(),choice=k,majority=len(bank)==13,
                         hits=count(compiled,target,70),exact=compiled==target,
                         retained=any(bytes(x)==target for x in tables),
                         available=any(bytes(x[1:])==target for x in candidates),
                         pool_ns=late_ns if name=='late' else early_ns,ask_ns=asked-start,
                         final_ns=ranked-asked+prep+comp+fallback*audit_ns,audit_ns=audit_ns)
    assert rec['late']['rank52']==prior['rank52']
    for k in ('tables','table','loss','choice','hits','exact','majority'):
        assert rec['late'][k]==prior['fresh'][k]
    return rec


if __name__=='__main__':
    root = Path(sys.argv[1])
    root.mkdir()
    start = clock()
    lib = library(sys.argv[2])
    setup = clock()-start
    lib.refresh256.argtypes = lib.early257.argtypes = [ct.c_void_p]*2
    lib.audit257.argtypes = [ct.c_void_p,ct.c_char_p]+[ct.c_void_p]*3
    tasks = {r['key']:r for r in map(json.loads,open('results/r249/tasks/runs.jsonl'))}
    with open('results/r256/runs.jsonl') as src, (root/'runs.jsonl').open('x') as out:
        for ref in map(json.loads,src):
            print(json.dumps(task(lib,tasks[ref['key']],ref)),file=out,flush=True)
            assert time.process_time()<360
    (root/'meta.json').write_text(json.dumps(dict(cpu=m.cpu_model_name(),python=sys.version,
        numpy=np.__version__,setup_ns=setup,cpu_s=time.process_time()),indent=2))
