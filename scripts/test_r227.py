"""Cross-check active traces with R186 and both winners by direct evaluation."""
import ctypes as ct
import hashlib
import json
import random
import sys
from pathlib import Path

import numpy as np

scan, active = map(ct.CDLL,sys.argv[1:3])
scan.build223.restype = ct.c_size_t
scan.decode225.argtypes = [ct.c_int]*2+[ct.c_void_p]*3
assert scan.build223(1)==84723248
callback = ct.CFUNCTYPE(ct.c_int,ct.c_int,ct.c_int)
active.select196.argtypes = [ct.c_int,ct.c_void_p,callback,ct.c_void_p,ct.c_void_p]
rows = list(map(json.loads,open(Path(sys.argv[3])/'runs.jsonl')))
assert len(rows)==384
for seed in range(22601,22604):
    for i,ref in enumerate(map(json.loads,open(f'results/r226/{seed}B.jsonl'))):
        r = rows[128*(seed-22601)+i]
        assert ref['key']==r['key']
        t = np.array(ref['trace'],np.int32)
        pool = np.empty((1024,12),np.uint8)
        work = np.zeros(6,np.int32)
        assert scan.decode225(0,0,t.ctypes.data,pool.ctypes.data,work.ctypes.data)==1024
        assert hashlib.sha256(pool.tobytes()).hexdigest()==ref['digest']
        extra = np.empty((8,2),np.int32)
        answer = callback(lambda q,j:r['A']['trace'][j][1])
        k = active.select196(1,pool.ctypes.data,answer,extra.ctypes.data,work.ctypes.data)
        assert k==r['A']['k'] and extra.tolist()==r['A']['trace']
        rng = random.Random(r['key']+2000000)
        assert [rng.randrange(511) for _ in range(8)]==[q for q,y in r['R']['trace']]
        for a in 'AR':
            loss = pool[:,0].astype(int)
            for q,y in r[a]['trace']:
                states = np.zeros(len(pool),int)
                for bit in bin(q+1)[3:]:
                    states = pool[np.arange(len(pool)),1+2*states+int(bit)]
                loss += ((pool[:,11]>>states)&1)!=y
            assert int(loss.argmin())==r[a]['k']
            assert pool[loss.argmin(),1:].tolist()==r[a]['model']
print('384 native trace comparisons and 768 winner checks passed')
