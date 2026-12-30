"""Drive isolated processes. Only the experiment controller sees gold labels."""
import gzip
import json
import os
from pathlib import Path
import platform
import random
import subprocess
import sys
import time
import numpy as np


def payload(mode,seed,rows):
    out = bytearray()
    if mode=='C':
        out.extend(np.asarray(rows[0]['L']['trace'][:24],np.int32)[:,0].tobytes())
    if mode=='M':
        with np.load(f'results/r355/S{seed}.npz') as f:
            for v in f.values():
                assert v.dtype==np.float32
                out.extend(v.tobytes())
    for r in rows:
        key = r['key']
        if mode in 'CM':
            trace = r['L']['trace']
            out.extend(np.asarray(trace,np.int32).tobytes())
            if mode=='C':
                order = list(range(511))
                random.Random(key+610000000).shuffle(order)
                for q,_ in trace[:36]:
                    order.remove(q)
                if 'fit' in r:
                    w = np.array(r['fit']['weights'],np.int32)
                out.extend(np.array(order,np.int32).tobytes())
                out.extend(w.tobytes())
                out.extend(np.rint(1e6*np.tanh(w/2000)**2).astype(np.int32).tobytes())
        else:
            t = bytes.fromhex(r['L']['model'])
            if mode=='T':
                out.extend(t)
            else:
                a = np.zeros((2,5,5),np.float32)
                for j in range(10):
                    a[j%2,j//2,t[j]] = 1
                out.extend(a.tobytes())
                out.extend(np.array([(t[10]>>k)&1 for k in range(5)],np.float32).tobytes())
        out.extend(bytes(random.Random(key+966000000).choices([0,1],k=128*70)))
    return out


def main(root,exe):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    with gzip.open('results/r365/tasks.jsonl.gz','rt') as f:
        data = list(map(json.loads,f))
    assert len(data)==384
    meta = dict(cpu=next(x.strip() for x in open('/proc/cpuinfo') if 'model name' in x),
                affinity=cpu,python=sys.version,numpy=np.__version__,os=platform.platform(),
                compiler=subprocess.getoutput('g++ -dumpfullversion'),
                revision=subprocess.getoutput('git rev-parse HEAD'),runs=[])
    with (root/'tasks.jsonl').open('x') as dst:
        for block in range(3):
            rows = data[128*block:128*(block+1)]
            results = [dict(key=r['key']) for r in rows]
            seed = 35501+block
            for mode in random.Random(seed+366).sample('CMTN',4):
                buf = payload(mode,seed,rows)
                tick = time.perf_counter_ns()
                lines = subprocess.check_output([exe,mode],input=buf,timeout=240).decode().splitlines()
                elapsed = time.perf_counter_ns()-tick
                assert len(lines)==130
                size,setup,start,ready = map(int,lines[0].split())
                meta['runs'].append(dict(mode=mode,seed=seed,bytes=size,setup_ns=setup,
                    start_kib=start,ready_kib=ready,peak_kib=int(lines[-1]),wall_ns=elapsed))
                for z,line in zip(results,lines[1:-1],strict=True):
                    parts = line.split()
                    assert len(parts)==12
                    z[mode] = dict(retrieve=int(parts[0]),acquire=int(parts[1]),build=int(parts[2]),
                                   model=None if mode=='N' else parts[3],
                                   execute=list(map(int,parts[4:11])),labels=parts[-1])
            for r,z in zip(rows,results):
                assert z['C']['model']==z['T']['model']==r['L']['model']
                assert z['C']['labels']==z['T']['labels']==z['N']['labels']
                print(json.dumps(z,separators=(',',':')),file=dst)
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
