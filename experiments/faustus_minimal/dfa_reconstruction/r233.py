"""Matched teacher transfer, shared prefix generation and interleaved deployment."""
import ctypes as ct
import hashlib
import json
from pathlib import Path
import random
import resource
import subprocess
import sys
import time

import numpy as np
from r228 import callback, library, m, scan

clock = time.perf_counter_ns
budgets = (*range(40,49),56)
arms = 'DAC'
old = Path('results/r232')


def acquire(lib,r,ref):
    start = clock()
    pool = scan(lib,r['trace'])
    rng = random.Random(r['key'])
    flips = [int(rng.random()<.05) for _ in range(56)]
    assert flips[:44]==r['noise']

    def answer(q,j):
        return m.accepts(*r['gold'],m.WORDS[q])^flips[40+j]

    extra = np.empty((16,2),np.int32)
    work = np.zeros(3,np.int32)
    k = lib.select186(1,pool.ctypes.data,callback(answer),extra.ctypes.data,work.ctypes.data)
    elapsed = clock()-start
    assert hashlib.sha256(pool.tobytes()).hexdigest()==ref['digest']
    assert extra[:4].tolist()==ref['trace']
    loss = pool[:,0].astype(int)
    losses = {40:loss.copy()}
    for n,(q,y) in enumerate(extra,41):
        state = np.zeros(len(pool),int)
        for ch in m.WORDS[q]:
            state = pool[np.arange(len(pool)),1+2*state+(ch=='b')]
        loss += ((pool[:,11]>>state)&1)!=y
        if n in budgets:
            losses[n] = loss.copy()
    assert k==loss.argmin()
    return pool,losses,extra.tolist(),elapsed


def build(key,pool,loss):
    start = clock()
    ids = loss.argsort(kind='stable')[:16]
    ids = ids[loss[ids]<=loss[ids[0]]+12]
    tables = pool[ids,1:]
    weights = 19**(loss[ids[-1]]-loss[ids])
    majority = bool(2*weights[0]>weights.sum())
    bank = bytes([len(ids),majority])+b''.join(t.tobytes()+int(w).to_bytes(8,'little')
                                               for t,w in zip(tables,weights))
    bank = bank.ljust(306,b'\0')
    direct = tables[0].tobytes()
    packed = clock()
    compiled = direct
    if not majority:
        bits = np.array(random.Random(key+400000000).choices([0,1],k=256*70)).reshape(256,70)
        states = np.zeros((len(ids),256),int)
        for bit in bits.T:
            states = tables[np.arange(len(ids))[:,None],2*states+bit]
        votes = (tables[:,10,None]>>states)&1
        margin = weights@(2*votes.astype(np.int64)-1)
        labels = np.where(margin==0,votes[0],margin>0)
        compiled = tables[(votes!=labels).sum(1).argmin()].tobytes()
    end = clock()
    return dict(D=direct,A=bank,C=compiled),dict(bank_ns=packed-start,compile_ns=end-packed,
        ids=ids.tolist(),errors=loss[ids].tolist(),bank=bank.hex(),compiled=list(compiled))


def study(root,path):
    root.mkdir()
    start = clock()
    lib = library(str(path/'search.so'))
    setup = clock()-start
    vote = ct.CDLL(str(path/'bench.so')).vote188
    vote.argtypes = [ct.c_int,ct.c_char_p,ct.c_char_p,ct.c_void_p]
    tasks = list(map(json.loads,(old/'tasks.jsonl').open()))
    refs = list(map(json.loads,(old/'acquired.jsonl').open()))
    with (root/'runs.jsonl').open('x') as fh:
        for block,seed in enumerate(range(23201,23204)):
            prev = list(map(json.loads,(old/f'{seed}.jsonl').open()))
            inputs = bytearray()
            payload = {(n,a):bytearray() for n in budgets for a in arms}
            expected = {p:bytearray() for p in payload}
            for i in range(256):
                r,ref = tasks[block*256+i],refs[block*256+i]
                key = seed*1000+i
                assert key==r['key']==ref['key']==prev[i]['key']
                pool,losses,extra,ns = acquire(lib,r,ref)
                rec = dict(key=key,extra=extra,acquire_ns=ns)
                raw = bytes(random.Random(key+500000000).choices(b'ab',k=70*64))
                inputs.extend(raw)
                rng = random.Random(key)
                buf = (ct.c_uint8*64)()
                for n in rng.sample(budgets,len(budgets)):
                    models,log = build(key,pool,losses[n])
                    order = rng.sample(arms,3)
                    samples,outputs = [],{}
                    for j in range(3):
                        for a in order[j:]+order[:j]:
                            code,model = ord(a),models[a]
                            start = clock()
                            for _ in range(16):
                                if vote(code,model,raw,buf):
                                    raise ValueError(a)
                            samples.append([a,clock()-start])
                            assert outputs.setdefault(a,bytes(buf))==bytes(buf)
                    for a in arms:
                        payload[n,a].extend(models[a])
                        expected[n,a].extend(outputs[a])
                    if n==44:
                        assert log['bank']==ref['bank'] and log['compiled']==ref['compiled']
                        assert all(list(outputs[a])==prev[i]['outputs'][a] for a in arms)
                    log.update(samples=samples,outputs={a:np.packbits(list(v)).tobytes().hex()
                                                       for a,v in outputs.items()})
                    rec[n] = log
                print(json.dumps(rec),file=fh)
                assert time.process_time()<600
            peaks = []
            for j in range(3):
                for n in budgets:
                    for a in arms[j:]+arms[:j]:
                        p = subprocess.run([path/'peak',a],input=payload[n,a]+inputs,
                                           capture_output=True,check=True)
                        assert p.stdout==expected[n,a]
                        peaks.append([n,a,int(p.stderr)])
            (root/f'{seed}.peak').write_text(json.dumps(peaks))
    meta = dict(cpu=m.cpu_model_name(),numpy=np.__version__,python=sys.version,setup_ns=setup,
                peak_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,cpu_s=time.process_time())
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    study(Path(sys.argv[1]),Path(sys.argv[2]).resolve())
