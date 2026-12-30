"""Matched language execution. Input tables come from the R232 D arm."""
import ctypes as ct
import json
from pathlib import Path
import random
import subprocess
import sys
import time

import numpy as np

arms = 'DMSKB'
clock = time.perf_counter_ns


def encode(row):
    start = clock()
    table = np.array(row,np.uint8)
    assert table.shape==(11,) and max(row[:10])<5 and row[10]<32
    loaded = clock()
    sparse = np.r_[table[:10:2],table[1:10:2],table[10:]]
    packed = clock()
    dense = np.zeros(55,np.float32)
    dense[:50].reshape(10,5)[np.arange(10),sparse[:10]] = 1
    dense[50:] = (row[10]>>np.arange(5))&1
    end = clock()
    return dict(D=table,M=dense,S=sparse,K=sparse,B=table),[loaded-start,packed-loaded,end-packed]


def kernel(path):
    fn = ct.CDLL(path).execute235
    fn.argtypes = [ct.c_int,ct.c_void_p,ct.c_char_p,ct.c_uint,ct.c_void_p]
    return fn


def study(root,lib,peak):
    root.mkdir()
    fn = kernel(lib)
    buf = (ct.c_uint8*64)()
    rows = list(map(json.loads,open('results/r232/acquired.jsonl')))
    assert len(rows)==768
    with (root/'runs.jsonl').open('x') as fh:
        for block,seed in enumerate(range(23201,23204)):
            payload = {a:bytearray() for a in arms}
            inputs,expected = bytearray(),bytearray()
            refs = list(map(json.loads,open(f'results/r234/{seed}.jsonl')))
            assert len(refs)==256
            for i,ref in enumerate(refs):
                row = rows[block*256+i]
                key = seed*1000+i
                assert key==row['key']==ref['key']
                raw = bytes(random.Random(key+500000000).choices(b'ab',k=64*70))
                inputs.extend(raw)
                truth = bytes(ref['outputs']['D'])
                expected.extend(truth)
                models,cost = encode(row['model'])
                for a in arms:
                    payload[a].extend(models[a].tobytes())
                order = random.Random(key).sample(arms,5)
                samples = []
                for j in range(5):
                    for a in order[j:]+order[:j]:
                        code,ptr = ord(a),models[a].ctypes.data
                        start = clock()
                        for _ in range(16):
                            if fn(code,ptr,raw,70,buf):
                                raise ValueError(a)
                        samples.append([a,clock()-start])
                        assert bytes(buf)==truth
                print(json.dumps(dict(key=key,conversion_ns=cost,samples=samples,
                                      labels=truth.hex())),file=fh)
                assert time.process_time()<360
            peaks = []
            for j in range(3):
                for a in arms[j:]+arms[:j]:
                    p = subprocess.run([peak,a],input=payload[a]+inputs,capture_output=True,check=True)
                    assert p.stdout==expected
                    peaks.append([a,int(p.stderr)])
            (root/f'{seed}.peak').write_text(json.dumps(peaks))
    cpu = next(x.strip() for x in open('/proc/cpuinfo') if x.startswith('model name'))
    meta = dict(cpu=cpu,python=sys.version,numpy=np.__version__,cpu_s=time.process_time())
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    study(Path(sys.argv[1]),sys.argv[2],sys.argv[3])
