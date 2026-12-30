"""Paired Python and C repetition with identical per-call output layout."""
import ctypes as ct
import json
import os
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
    lib = ct.CDLL(path)
    one,many = lib.vote188,lib.repeat288
    one.argtypes = many.argtypes = [ct.c_int,ct.c_char_p,ct.c_char_p,ct.c_void_p]
    buf = (ct.c_uint8*1024)()
    ptrs = [ct.byref(buf,64*i) for i in range(16)]
    clock = time.perf_counter_ns
    with open('results/r287/inputs.jsonl') as src,(root/f'run{run}.jsonl').open('x') as out:
        for i,r in enumerate(map(json.loads,src)):
            raw,seq = bench.order(r['key'],run,ARMS)
            samples = []
            for j in range(7):
                for k in seq[j:]+seq[:j]:
                    a = 'w' if k=='z' else k
                    arm = ord(bench.route[a])
                    source = bench.source[a]
                    model = bytes.fromhex(r['model'][source])
                    expected = bytes.fromhex(r['labels'][source])*16
                    for mode in ('PC' if (i+j+run)%2==0 else 'CP'):
                        ct.memset(buf,255,1024)
                        if mode=='P':
                            start = clock()
                            for ptr in ptrs:
                                if one(arm,model,raw,ptr):
                                    raise ValueError(k)
                            elapsed = clock()-start
                        else:
                            start = clock()
                            if many(arm,model,raw,ptrs[0]):
                                raise ValueError(k)
                            elapsed = clock()-start
                        assert bytes(buf)==expected
                        samples.append([mode+k,elapsed])
            print(json.dumps(dict(key=r['key'],samples=samples)),file=out)
            assert time.process_time()<360
        assert i==2303


if __name__=='__main__':
    measure(Path(sys.argv[1]),sys.argv[2],int(sys.argv[3]))
