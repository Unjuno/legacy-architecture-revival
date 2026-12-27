"""Paired R226 warm replay and fixed-pool acquisition experiment."""
import ctypes as ct
import hashlib
import json
from pathlib import Path
import random
import resource
import sys
import time

import numpy as np
from active_policy import m

clock = time.perf_counter_ns
old = Path('results/r226')
panel = json.load(open('results/r152/panels.json'))['panel']
other = sorted(set(range(511))-set(panel))


def serve(row,words):
    raw = row.tobytes()
    assert len(raw)==11 and max(raw[:10])<5 and raw[10]<32
    model = raw[:10],raw[10]
    return bytes(m.accepts(*model,x) for x in words)


def replay(arm,key,gold,words,ref):
    start = clock()
    rng = random.Random(key)
    qs = panel+random.Random(key+1000000).sample(other,16)
    trace = [(q,m.accepts(*gold,m.WORDS[q])^int(rng.random()<.05)) for q in qs]
    t = np.array(trace,np.int32)
    body = np.empty((1024,12),np.uint8)
    stats = np.zeros(6,np.int32)
    n = lib.decode225(3 if arm=='V' else 0,0,t.ctypes.data,body.ctypes.data,stats.ctypes.data)
    assert n==1024
    pool = body[:,1:]
    pred = serve(pool[0],words)
    elapsed = clock()-start
    assert list(map(list,trace))==ref['trace']
    assert hashlib.sha256(body.tobytes()).hexdigest()==ref['digest']
    return elapsed,body,pred,rng


def extend(arm,body,key,answer,words):
    start = clock()
    loss = body[:,0].astype(int)
    states = np.zeros((len(body),511),np.uint8)
    idx = np.arange(len(body))
    for q in range(1,511):
        states[:,q] = body[idx,1+2*states[:,(q-1)//2]+(q-1)%2]
    votes = ((body[:,11,None]>>states)&1).astype(np.int16)
    prepared = clock()
    rng = random.Random(key+2000000)
    extra = []
    for j in range(8):
        if arm=='A':
            top = loss.argsort(kind='stable')[:16]
            opts = np.flatnonzero(votes[top[0]]!=votes[top[1]])
            q = int(opts[np.abs(votes[top].sum(0)[opts]-8).argmin()])
        else:
            q = rng.randrange(511)
        y = answer(q,j)
        extra.append((q,y))
        loss += votes[:,q]!=y
    k = int(loss.argmin())
    selected = clock()
    pred = serve(body[k,1:],words)
    end = clock()
    return dict(trace=extra,k=k,model=body[k,1:].tolist(),prepare_ns=prepared-start,
                extend_ns=selected-start,serve_ns=end-selected),pred


def run(seed,fh):
    tasks = json.loads((old/f'{seed}.json').read_text())['tasks']
    for i,(gold,ref) in enumerate(zip(tasks,map(json.loads,(old/f'{seed}B.jsonl').open()),strict=True)):
        key = ref['key']
        rng = random.Random(key+400000000)
        words = [''.join(rng.choices('ab',k=68)) for _ in range(100)]
        shuffle = random.Random(key)
        if i==0:
            for a in 'BV':
                replay(a,key,gold,words,ref)
        rec = dict(key=key,rounds=[])
        for _ in range(5):
            times = {}
            for a in shuffle.sample('BV',2):
                times[a],body,pred,noise = replay(a,key,gold,words,ref)
            rec['rounds'].append(times)
        truth = [m.accepts(*gold,x) for x in words]
        assert sum(x==y for x,y in zip(truth,pred))==ref['correct']
        flips = [int(noise.random()<.05) for _ in range(8)]

        def answer(q,j):
            return m.accepts(*gold,m.WORDS[q])^flips[j]

        for a in shuffle.sample('AR',2):
            log,pred = extend(a,body,key,answer,words)
            row = log['model']
            log.update(exact=m.equivalent((row[:10],row[10]),gold),
                       correct=sum(x==y for x,y in zip(truth,pred)))
            assert log['exact']==(log['k']==ref['rank'])
            rec[a] = log
        print(json.dumps(rec),file=fh)
        assert time.process_time()<360


if __name__=='__main__':
    root = Path(sys.argv[1])
    root.mkdir()
    lib = ct.CDLL(sys.argv[2])
    lib.build223.restype = ct.c_size_t
    lib.decode225.argtypes = [ct.c_int]*2+[ct.c_void_p]*3
    start = clock()
    assert lib.build223(1)==84723248
    setup = clock()-start
    with (root/'runs.jsonl').open('x') as fh:
        for seed in range(22601,22604):
            run(seed,fh)
    meta = dict(cpu=m.cpu_model_name(),python=sys.version,numpy=np.__version__,
                setup_ns=setup,cpu_s=time.process_time(),
                peak_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    (root/'meta.json').write_text(json.dumps(meta,indent=2))
