"""Secondary standalone check using only exported tables and synthetic input."""
import ctypes as c
import json, random, sys, time
from pathlib import Path

root = Path(sys.argv[1])
f = c.CDLL(sys.argv[2]).classify5
f.argtypes = [c.c_char_p,c.c_char_p,c.c_uint,c.POINTER(c.c_uint8)]
f.restype = c.c_int
buf = (c.c_uint8*64)()
assert f(bytes([5])+bytes(10),b'a'*64,1,buf)==-1
assert f(bytes(10)+bytes([32]),b'a'*64,1,buf)==-1
assert f(bytes(11),b'c'*64,1,buf)==-2
models = {k:(root/f'{k}.bin').read_bytes() for k in 'BWR'}
assert all(len(x)==4224 for x in models.values())
with (root/'deployment.jsonl').open('x') as fh:
    for i in range(384):
        rng = random.Random(180000000+i)
        raw = bytes(rng.choices(b'ab',k=68*64))
        order = rng.sample('BWR',3)
        rec = dict(index=i,order=order)
        for k in order:
            t = models[k][11*i:11*i+11]
            start = time.perf_counter_ns()
            for _ in range(32):
                if f(t,raw,68,buf)!=0:
                    raise ValueError(k)
            rec[k] = time.perf_counter_ns()-start
            for j in range(64):
                state = 0
                for x in raw[68*j:68*j+68]:
                    state = t[2*state+(x==98)]
                assert buf[j]==(t[-1]>>state)&1
        print(json.dumps(rec),file=fh)
