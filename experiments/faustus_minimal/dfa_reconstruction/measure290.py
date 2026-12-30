"""Paired packed and direct streams with identical per-call output layout."""
import ctypes as ct
import json
import os
import random
from pathlib import Path
import subprocess
import sys
import time
from r287 import ARMS, bench


def measure(root,path,run):
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    if run==0:
        root.mkdir()
        meta = dict(cpu=subprocess.getoutput("grep -m1 'model name' /proc/cpuinfo"),
                    affinity=cpu,python=sys.version,compiler=subprocess.getoutput('cc -dumpfullversion'),
                    revision=subprocess.getoutput('git rev-parse HEAD'))
        (root/'meta.json').write_text(json.dumps(meta,indent=2))
    lib = ct.PyDLL(path)
    one,many = lib.vote188,lib.stream289
    one.argtypes = many.argtypes = [ct.c_int,ct.c_char_p,ct.c_char_p,ct.c_void_p]
    direct = lib.direct290
    direct.argtypes = [ct.c_int,ct.c_char_p,ct.py_object,ct.c_void_p]
    buf = (ct.c_uint8*1024)()
    ptrs = [ct.byref(buf,64*i) for i in range(16)]
    clock = time.perf_counter_ns
    with open('results/r287/inputs.jsonl') as src,(root/f'run{run}.jsonl').open('x') as out:
        for i,r in enumerate(map(json.loads,src)):
            raw,seq = bench.order(r['key'],run,ARMS)
            rng = random.Random(r['key']+900000000)
            raw = rng.randbytes(71680).translate(b'ab'*128)
            words = [raw[n:n+70] for n in range(0,len(raw),70)]
            batches = [raw[n:n+4480] for n in range(0,len(raw),4480)]
            assert len(set(batches))==16
            refs = {}
            for a in ARMS[:-1]:
                model = bytes.fromhex(r['model'][bench.source[a]])
                for batch,ptr in zip(batches,ptrs,strict=True):
                    if one(ord(bench.route[a]),model,batch,ptr):
                        raise ValueError(a)
                refs[a] = bytes(buf)
            assert refs['G']==refs['J'] and refs['g']==refs['j']
            samples = []
            for j in range(7):
                for k in seq[j:]+seq[:j]:
                    a = 'w' if k=='z' else k
                    arm = ord(bench.route[a])
                    source = bench.source[a]
                    model = bytes.fromhex(r['model'][source])
                    expected = refs[a]
                    for mode in ('PC' if (i+j+run)%2==0 else 'CP'):
                        ct.memset(buf,255,1024)
                        tick = time.thread_time_ns()
                        start = clock()
                        if (many(arm,model,b''.join(words),ptrs[0]) if mode=='P'
                                else direct(arm,model,words,ptrs[0])):
                            raise ValueError(k)
                        elapsed = clock()-start
                        cpu_ns = time.thread_time_ns()-tick
                        assert bytes(buf)==expected
                        samples.append([mode+k,elapsed,cpu_ns])
            print(json.dumps(dict(key=r['key'],samples=samples)),file=out)
            assert time.process_time()<360
        assert i==2303


if __name__=='__main__':
    measure(Path(sys.argv[1]),sys.argv[2],int(sys.argv[3]))
