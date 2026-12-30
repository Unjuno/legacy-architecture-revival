"""Balanced replay against independently checked R242 scores."""
import ctypes as ct
import itertools
import json
from pathlib import Path
import random
import resource
import subprocess
import sys
import time

import numpy as np
from r242_analysis import score

clock = time.perf_counter_ns
n = 128*70
high = bytes(i>>7 for i in range(256))


def probes(key, bulk):
    rng = random.Random(key+800000000)
    if not bulk:
        return bytes(rng.choices([0,1], k=n))
    # CPython random() takes two MT words. Its top bit decides a binary choice.
    return rng.getrandbits(64*n).to_bytes(8*n,'little')[3::8].translate(high)


def measure(method, data, quota, native):
    prep = kernel = 0
    output = (ct.c_uint64*2)()
    scores = []
    start = clock()
    for key, bank in data:
        if method=='numpy':
            scores.append(score(key, bank))
        else:
            t = clock()
            raw = bytes.fromhex(bank)
            bits = probes(key, method=='bulk')
            u = clock()
            if native(raw,len(raw),bits,len(bits),output):
                raise ValueError(key)
            scores.append(output[0]/output[1])
            kernel += clock()-u
            prep += u-t
    selected = np.argsort(-np.array(scores),kind='stable').argsort()<quota
    return dict(method=method,ns=clock()-start,prep_ns=prep,kernel_ns=kernel), scores, selected


def main(root, lib):
    native = ct.CDLL(lib).minority
    native.argtypes = [ct.c_char_p,ct.c_size_t]*2+[ct.POINTER(ct.c_uint64)]
    base = Path('results/r242')
    rows = list(map(json.loads,(base/'runs.jsonl').open()))
    refs = list(map(json.loads,(base/'allocations.jsonl').open()))
    assert len(rows)==len(refs)==768
    data = [(r['key'],r['B']['bank']) for r in rows]
    for (key,_), ref in zip(data,refs):
        assert key==ref['key'] and probes(key,True)==probes(key,False)
    raw = bytes.fromhex(data[0][1])
    bits = bytes(n)
    for bank,b in [(raw[:-1],bits),(raw,bits[:-1]),(raw,b'\2'+bits[1:]),
                   (b'\0'+raw[1:],bits),(raw[:2]+b'\5'+raw[3:],bits),
                   (raw[:12]+b' '+raw[13:],bits),(raw[:13]+bytes(8)+raw[21:],bits)]:
        assert native(bank,len(bank),b,len(b),(ct.c_uint64*2)())!=0
    rng = random.Random(24301)
    root.mkdir()
    with (root/'runs.jsonl').open('x') as f:
        for i in range(0,768,256):
            s = slice(i,i+256)
            quota = sum(r['gate'] for r in rows[s])
            orders = list(itertools.permutations(('numpy','choices','bulk')))
            rng.shuffle(orders)
            for j,order in enumerate([orders[0]]+orders):
                for method in order:
                    rec,scores,selected = measure(method,data[s],quota,native)
                    assert scores==[r['score'] for r in refs[s]]
                    assert selected.tolist()==[r['selected'] for r in refs[s]]
                    print(json.dumps(dict(rec,seed=data[i][0]//1000,round=j)),file=f,flush=True)
                    assert time.process_time()<300
    cpu = next(x.strip() for x in open('/proc/cpuinfo') if x.startswith('model name'))
    meta = dict(cpu=cpu,python=sys.version,numpy=np.__version__,cpu_s=time.process_time(),
                peak_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                compiler=subprocess.check_output(['cc','--version'],text=True).splitlines()[0])
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
