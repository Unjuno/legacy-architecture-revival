"""Matched native query rules with a common stopping decision."""
import ctypes as ct
import json
from pathlib import Path
import random
import resource
import sys
import time

import numpy as np
from r228 import callback, exclusions, five_targets, library, m, other, panel, scan
from r233 import build

clock = time.perf_counter_ns


def excluded():
    seen = exclusions()
    for p in ('r228/runs','r232/tasks','r237/tasks'):
        seen.update(tuple(r['gold'][0]) for r in map(json.loads,open(f'results/{p}.jsonl')))
    return seen


def query(lib,a,key,pool,answer):
    start = clock()
    trace = np.empty((4,2),np.int32)
    if a=='R':
        rng = random.Random(key+2000000)
        trace[:,0] = [rng.randrange(511) for _ in range(4)]
    work = np.zeros(3,np.int32)
    loss = np.empty(1024,np.uint8)
    k = lib.extend240(ord(a),pool.ctypes.data,callback(answer),trace.ctypes.data,
                      work.ctypes.data,loss.ctypes.data)
    assert 0<=k<1024
    updated = loss.astype(int)
    elapsed = clock()-start
    assert k==updated.argmin()
    return updated,dict(trace=trace.tolist(),select_ns=elapsed)


def evaluate(key,pool,loss,log,vote,raw,truth,gold):
    models,bank = build(key,pool,loss)
    log.update(bank)
    order = random.Random(key).sample('DAC',3)
    buf = (ct.c_uint8*64)()
    samples = []
    for j in range(3):
        for k in order[j:]+order[:j]:
            code = ord(dict(D='d',A='J',C='c')[k])
            model = models[k]
            start = clock()
            for _ in range(16):
                if vote(code,model,raw,buf):
                    raise ValueError(k)
            samples.append((k,clock()-start))
            assert log.setdefault(k+'_labels',bytes(buf).hex())==bytes(buf).hex()
            log[k] = int((np.array(buf)==truth).sum())
            if k!='A':
                log[k+'_exact'] = m.equivalent((model[:10],model[10]),gold)
    log['samples'] = samples
    return log


def study(root,path,*,fresh=False,replicate=False):
    root.mkdir()
    seen = excluded()
    if replicate:
        fresh = True
        with open("results/r242/runs.jsonl") as old:
            seen.update(tuple(r["gold"][0]) for r in map(json.loads,old))
    if fresh:
        with open('results/r240/runs.jsonl') as old:
            seen.update(tuple(r['gold'][0]) for r in map(json.loads,old))
    start = clock()
    lib = library(str(path/'lib.so'))
    lib.extend240.argtypes = [ct.c_int,ct.c_void_p,callback]+[ct.c_void_p]*3
    vote = ct.CDLL(str(path/'vote.so')).vote188
    vote.argtypes = [ct.c_int,ct.c_char_p,ct.c_char_p,ct.c_void_p]
    setup = clock()-start
    with (root/'runs.jsonl').open('x') as fh:
        for seed in (range(24901,24904) if replicate else range(24201,24204) if fresh else range(24001,24004)):
            stream = five_targets(seed,seen)
            for i in range(256):
                key = seed*1000+i
                gold = next(stream)
                raw = bytes(random.Random(key+500000000).choices(b'ab',k=4480))
                truth = np.array([m.accepts(*gold,raw[j:j+70].decode()) for j in range(0,4480,70)])
                start = clock()
                rng = random.Random(key)
                noise = [int(rng.random()<.05) for _ in range(48)]
                qs = panel+random.Random(key+1000000).sample(other,16)
                trace = [(q,m.accepts(*gold,m.WORDS[q])^z) for q,z in zip(qs,noise)]
                pool = scan(lib,trace)
                common = clock()-start

                def answer(q,j):
                    return m.accepts(*gold,m.WORDS[q])^noise[40+j]

                loss,log = query(lib,'B',key,pool,answer)
                start = clock()
                pool[:,0] = loss
                gate = int((loss==loss.min()).sum())>1
                gate_ns = clock()-start
                rec = dict(key=key,gold=gold,trace=trace,common_ns=common,gate=gate,gate_ns=gate_ns)
                rec['B'] = evaluate(key,pool,loss,log,vote,raw,truth,gold)
                assert gate==(bytes.fromhex(log['bank'])[1]==0)
                if gate or fresh:
                    for a in ('A' if fresh else random.Random(key).sample('RAWX',4)):
                        updated,extra = query(lib,a,key,pool,lambda q,j:answer(q,j+4))
                        rec[a] = evaluate(key,pool,updated,extra,vote,raw,truth,gold)
                print(json.dumps(rec),file=fh)
                assert time.process_time()<360
    meta = dict(cpu=m.cpu_model_name(),numpy=np.__version__,python=sys.version,setup_ns=setup,
                peak_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,cpu_s=time.process_time())
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    study(Path(sys.argv[1]),Path(sys.argv[2]).resolve(),fresh=sys.argv[3:]==["--r242"],replicate=sys.argv[3:]==["--r249"])
