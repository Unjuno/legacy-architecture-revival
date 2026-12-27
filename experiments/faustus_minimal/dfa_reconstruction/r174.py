import ctypes as c
import json
import random
import sys
import time
from pathlib import Path
import numpy as np
from r173 import fit, m

out = Path(sys.argv[1])
out.mkdir()
lib = c.CDLL(sys.argv[2])
for f in (lib.indexed,lib.learned):
    f.argtypes = [c.c_void_p,c.c_char_p,c.c_uint,c.c_void_p]
    f.restype = None
cat = m.build_catalog()
clock = time.perf_counter_ns
for seed in range(17401,17404):
    rows = list(map(json.loads,Path(f'results/r170/{seed-400}.jsonl').read_text().splitlines()))
    old = list(map(json.loads,Path(f'results/r173/{seed-100}.jsonl').read_text().splitlines()))
    fits,losses,elapsed = [],[],[]
    for j in range(5):
        t = clock()
        w,loss = fit(rows,seed-100+1000*(j%4),960 if j==4 else 240)
        elapsed.append(clock()-t)
        assert np.isfinite(w).all()
        if j==0:
            assert np.array_equal(w,[r['weights'] for r in old])
        fits.append(w)
        losses.append(loss)
        assert time.process_time()<300
    t = clock()
    best = np.argmin(losses[:4],axis=0)
    select_ns = clock()-t
    with (out/f'{seed}.jsonl').open('x') as fh:
        for i,r in enumerate(rows):
            key = seed*1000+i
            rng = random.Random(key)
            raw = ''.join(rng.choices('ab',k=66*64)).encode()
            w = fits[best[i]][i]
            t,a = cat[r['F']['chosen']][:2]
            start = clock()
            d = np.array([*t,a],np.uint8)
            d_ns = clock()-start
            start = clock()
            trans = w[:32].reshape(2,4,4).argmax(-1).T.ravel()
            hard = np.array([*trans,sum(1<<j for j in range(4) if w[32+j]>=.5)],np.uint8)
            h_ns = clock()-start
            models = dict(D=d,H=hard,A=fits[0][i],S=w,L=fits[4][i])
            order = rng.sample('DHASL',5)
            buf = (c.c_uint8*64)()
            samples,outputs = [],{}
            for j in range(5):
                for arm in order[j:]+order[:j]:
                    f = lib.indexed if arm in 'DH' else lib.learned
                    ptr = models[arm].ctypes.data
                    assert arm in 'DH' or ptr%16==0
                    start = clock()
                    for _ in range(16):
                        f(ptr,raw,66,buf)
                    samples.append([arm,clock()-start])
                    assert outputs.setdefault(arm,list(buf))==list(buf)
            print(json.dumps(dict(key=key,target=r['target'],chosen=r['F']['chosen'],
                  weights=[x[i].tolist() for x in fits],best=int(best[i]),hard=hard.tolist(),
                  mse=[x[i] for x in losses],batch_fit_ns=elapsed,select_ns=select_ns,
                  d_ns=d_ns,h_ns=h_ns,samples=samples,outputs=outputs)),file=fh)
            assert time.process_time()<300
