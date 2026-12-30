"""Summarize raw acquisition and extraction times and cross-check native ordering."""
import ctypes as c
import json
import random
import sys
from pathlib import Path
import numpy as np

collect = c.CDLL(sys.argv[1]).collect
collect.argtypes = [c.c_char_p,c.c_size_t,c.POINTER(c.c_uint32),c.c_size_t]
collect.restype = c.c_size_t
rng = random.Random(129)
checks = 0
for length in (0,1,2,7,8,9,63,64,65,56014):
    for bits in (0,(1<<length)-1,rng.getrandbits(length),1<<length):
        raw = bits.to_bytes((bits.bit_length()+7)//8,'little')
        ref = np.flatnonzero(np.unpackbits(np.frombuffer(raw,np.uint8),bitorder='little'))
        for k in (0,1,7,32,128):
            buf = (c.c_uint32*(k+1))()
            buf[k] = 999999
            n = collect(raw,len(raw),buf,k)
            assert n==min(k,len(ref)) and buf[:n]==ref[:k].tolist() and buf[k]==999999
            checks += 1
report = dict(checks=checks)
bounds = []
for seed in range(12801,12804):
    rows = list(map(json.loads,open(Path(sys.argv[2])/f'{seed}.jsonl')))
    assert [x[0] for x in rows]==list(range(seed*1000,seed*1000+256))
    block = report[seed] = {}
    times = {}
    for name in ('shortlist32','shortlist128','bounded32','bounded128'):
        raw = np.array([r[name] for _,r in rows])
        assert raw.shape==(256,3,2) and raw.min()>0 and np.all(raw[:,:,0]>raw[:,:,1])
        total,extract = np.median(raw,axis=1).T
        times[name] = total
        block[name] = [np.median(total)/1e6,np.median(extract)/1e6,np.median(extract/total)]
    ix = np.random.default_rng(seed).integers(256,size=(10000,256))
    for a,b in [('shortlist128','bounded128'),('shortlist32','bounded32'),
                ('bounded128','bounded32'),('shortlist128','shortlist32')]:
        ratio = times[a]/times[b]
        ci = np.quantile(np.median(ratio[ix],axis=1),[.025,.975])
        block[a+'/'+b] = [np.median(ratio),*ci]
        if b=='bounded128':
            bounds.append(ci)
report['decision'] = 'PASS' if min(x[0] for x in bounds)>=2 else (
    'FAIL' if min(x[1] for x in bounds)<2 else 'UNCERTAIN')
print(json.dumps(report,indent=2))
