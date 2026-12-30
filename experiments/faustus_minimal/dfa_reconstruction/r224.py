"""Round-trip the R223 index and launch independent cold jobs."""
import ctypes as ct
import hashlib
import json
import os
from pathlib import Path
import random
import resource
import subprocess
import sys
import time

clock = time.perf_counter_ns
root,so,cache = Path(sys.argv[1]),sys.argv[2],Path(sys.argv[3])
lib = ct.CDLL(so)
lib.records224.restype = lib.endpoints224.restype = ct.c_void_p
lib.unpack224.restype = lib.build223.restype = ct.c_size_t


def buffers(arm,writing):
    yield (ct.c_ubyte*(14*160675)).from_address(lib.records224(writing))
    if arm=='F':
        yield (ct.c_ubyte*(628*256*511)).from_address(lib.endpoints224())


def header(arm):
    return b'DFA224v1'+arm.encode()


def create():
    start = clock()
    assert lib.build223(1)==84723248
    manifest = dict(build_ns=clock()-start)
    for a in 'CF':
        start = clock()
        digest = hashlib.sha256()
        with (cache/a).open('xb') as f:
            f.write(header(a))
            for data in buffers(a,True):
                digest.update(data)
                assert f.write(data)==len(data)
            f.flush()
            os.fsync(f.fileno())
            size = f.tell()
        manifest[a] = dict(bytes=size,sha256=digest.hexdigest(),write_ns=clock()-start)
    with (root/'manifest.json').open('x') as f:
        json.dump(manifest,f,indent=2)


def load(a):
    manifest = json.loads((root/'manifest.json').read_text())[a]
    digest = hashlib.sha256()
    with (cache/a).open('rb') as f:
        if os.fstat(f.fileno()).st_size!=manifest['bytes'] or f.read(9)!=header(a):
            raise ValueError('size or version')
        for data in buffers(a,False):
            if f.readinto(data)!=len(data):
                raise ValueError('truncated')
            digest.update(data)
        if f.read(1) or digest.hexdigest()!=manifest['sha256']:
            raise ValueError('payload mismatch')
    return lib.unpack224(a=='F')


if len(sys.argv)==4:
    root.mkdir()
    cache.mkdir()
    subprocess.run([sys.executable,*sys.argv,'create'],check=True)
    with (root/'sequence.jsonl').open('x') as f:
        for seed in range(22201,22204):
            rng = random.Random(seed)
            for rep in range(3):
                for arm in rng.sample('DCF',3):
                    print(json.dumps([seed,rep,arm]),file=f,flush=True)
                    subprocess.run([sys.executable,*sys.argv,str(seed),str(rep),arm],check=True)
    sys.exit()
if sys.argv[4]=='create':
    create()
    sys.exit()
if sys.argv[4]=='audit':
    lib.setup.restype = ct.c_longlong
    assert load(sys.argv[5])==84723248
    assert lib.setup()==3705306 and lib.audit223()==160675
    print('verified',sys.argv[5])
    sys.exit()

import numpy as np
seed,rep,arm = int(sys.argv[4]),int(sys.argv[5]),sys.argv[6]
lib.decode222.argtypes = [ct.c_void_p]*3
start = clock()
size = lib.build223(1) if arm=='D' else load(arm)
elapsed = clock()-start
assert size==84723248
meta = dict(seed=seed,rep=rep,arm=arm,setup_ns=elapsed,index_bytes=size,
            setup_peak_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
old = Path('results/r222')
times = []
for task,ref in zip(map(json.loads,(old/'tasks.jsonl').open()),
                    map(json.loads,(old/'runs.jsonl').open()),strict=True):
    if task['key']//1000!=seed:
        continue
    assert task['key']==ref['key']==seed*1000+len(times)
    trace = np.array(task['trace'],np.int32)
    assert trace.shape==(40,2)
    start = clock()
    out = np.empty((1024,12),np.uint8)
    stats = np.zeros(6,np.int32)
    args = trace.ctypes.data,out.ctypes.data,stats.ctypes.data
    n = lib.decode222(*args)
    assert n==1024
    raw = out.tobytes()
    times.append(clock()-start)
    assert hashlib.sha256(raw).hexdigest()==ref['digest']
assert len(times)==128 and time.process_time()<360
meta.update(scan_ns=times,peak_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
with (root/f'{seed}-{rep}-{arm}.json').open('x') as out:
    json.dump(meta,out)
