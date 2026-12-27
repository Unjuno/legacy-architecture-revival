import ctypes as c
import itertools
import json
import random
import sys
import time
from pathlib import Path
import numpy as np
import r110_family_generalization as m

clock = time.perf_counter_ns
out = Path(sys.argv[1])
out.mkdir()
lib = c.CDLL(sys.argv[2])
functions = dict(D=lib.indexed,N=lib.recurrent,S=lib.sparse)
for f in functions.values():
    f.argtypes = [c.c_void_p,c.c_char_p,c.c_uint,c.c_void_p]
    f.restype = None
cat = m.build_catalog()


def compile_model(arm,t,a):
    if arm=='D':
        return np.array([*t,a],np.uint8)
    if arm=='S':
        data = np.zeros(19,np.uint8)
        for j,h in enumerate(t):
            data[2*(1<<(j//2))+j%2] = 1<<h
        data[18] = a
        return data
    data = np.zeros(36,np.float32)
    for j,h in enumerate(t):
        data[16*(j%2)+4*(j//2)+h] = 1
    data[32:] = [(a>>i)&1 for i in range(4)]
    assert data.ctypes.data%16==0
    return data


for seed in range(17101,17104):
    source = Path(f'results/r170/{seed-100}.jsonl')
    with (out/f'{seed}.jsonl').open('x') as fh:
        for i,line in enumerate(source.read_text().splitlines()):
            r = json.loads(line)
            idx = r['F']['chosen']
            t,a = cat[idx][:2]
            key = seed*1000+i
            rng = random.Random(key)
            old = random.Random(r['key']+500000000)
            seen = {''.join(old.choices('ab',k=64)) for _ in range(64)}
            row = dict(key=key,target=r['target'],chosen=idx,models={},compile_ns={},batches={})
            models = {}
            for arm in rng.sample('DNS',3):
                start = clock()
                model = compile_model(arm,t,a)
                row['compile_ns'][arm] = clock()-start
                models[arm] = model
                row['models'][arm] = model.tolist()
            for n in rng.sample([16,64,256],3):
                words = []
                while len(words)<64:
                    w = ''.join(rng.choices('ab',k=n))
                    if w not in seen:
                        seen.add(w)
                        words.append(w)
                raw = ''.join(words).encode('ascii')
                orders = list(itertools.permutations('DNS'))
                rng.shuffle(orders)
                order = ''.join(map(''.join,orders))
                buf = (c.c_uint8*64)()
                ref = bytes(m.accepts(t,a,w) for w in words)
                samples = []
                for arm in order:
                    f = functions[arm]
                    ptr = models[arm].ctypes.data
                    start = clock()
                    f(ptr,raw,n,buf)
                    samples.append(clock()-start)
                    assert bytes(buf)==ref
                row['batches'][n] = dict(order=order,ns=samples,outputs=list(ref))
            print(json.dumps(row),file=fh)
            assert time.process_time()<300
