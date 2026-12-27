"""Matched backend replay. Only selection changes."""
import ctypes as ct
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import time
import numpy as np
from r324 import trial, m, panel, words, clock

Answer = ct.CFUNCTYPE(ct.c_int,ct.c_int)
FIELDS = ('observe','scan','active','execute')


def native(lib,key,bank,trace,ask,acquire=None):
    available = list(range(511))
    random.Random(key+610000000).shuffle(available)
    for q,y in trace:
        available.remove(q)
    order = np.array(available,np.int32)

    @Answer
    def reply(q):
        y = ask(q)
        trace.append([q,y])
        return y

    idx = (acquire or lib.acquire325)(len(bank),bank.ctypes.data,order.ctypes.data,
                         len(order),48-len(trace),reply)
    assert 0<=idx<len(bank) and len(trace)==48
    return bytes(bank[idx,1:])


def main(root,so):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    meta = dict(cpu=m.cpu_model_name(),affinity=cpu,python=sys.version,numpy=np.__version__,
                compiler=subprocess.getoutput('g++ -dumpfullversion'),
                revision=subprocess.getoutput('git rev-parse HEAD'))
    tick = clock()
    lib = ct.CDLL(so)
    lib.build314.argtypes = [ct.c_void_p]
    lib.build314.restype = ct.c_size_t
    lib.decode323.argtypes = [ct.c_int]+[ct.c_void_p]*3
    lib.acquire325.argtypes = [ct.c_int,ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_int,Answer]
    fixed = np.array(panel,np.int32)
    assert lib.build314(fixed.ctypes.data)==24276524
    meta['setup'] = clock()-tick
    with open('results/r324/tasks.jsonl') as src,(root/'tasks.jsonl').open('x') as dst:
        for i,r in enumerate(map(json.loads,src)):
            key = r['key']
            assert key==(32401+i//512)*10000+i%512
            test = words(key,900000000)
            row = dict(key=key)
            for arm in random.Random(key+325).sample(['NA','NB','PA','PB'],4):
                a = arm[1]
                rec = trial(lib,key,r['gold'],test,a,native if arm[0]=='N' else None)
                row[arm] = {k:rec.pop(k) for k in FIELDS}
                assert rec=={k:v for k,v in r[a].items() if k not in (*FIELDS,'correct')}
            print(json.dumps(row),file=dst,flush=True)
            assert time.process_time()<300
    assert i==1535
    meta['cpu_s'] = time.process_time()
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
