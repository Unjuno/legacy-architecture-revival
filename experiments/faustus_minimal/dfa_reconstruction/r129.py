"""Paired extraction replay. Pass compiled library and a fresh output directory."""
import ctypes as c
import json
from pathlib import Path
import random
import resource
import sys
import time
import numpy as np
import r127 as b

collect = c.CDLL(sys.argv[1]).collect
collect.argtypes = [c.c_char_p,c.c_size_t,c.POINTER(c.c_uint32),c.c_size_t]
collect.restype = c.c_size_t
old = b.shortlist
clock = time.perf_counter_ns


def bounded(buckets, k):
    result = []
    buf = (c.c_uint32*k)()
    for bits in buckets:
        if bits:
            raw = bits.to_bytes((bits.bit_length()+7)//8,'little')
            n = collect(raw,len(raw),buf,k-len(result))
            result.extend(buf[:n])
            if len(result)==k:
                return result
    raise ValueError('Insufficient candidates')


def timed(buckets,k):
    start = clock()
    ids = scanner(buckets,k)
    durations.append(clock()-start)
    return ids


if __name__ == '__main__':
    out = Path(sys.argv[2])
    out.mkdir()
    start = clock()
    cat = b.m.build_catalog()
    _,_,b.ref.table,b.positive,b.full = b.m.outcome_table(cat)
    b.shortlist = timed
    print('setup_ns',clock()-start,b.m.cpu_model_name(),sys.version,np.__version__)
    arms = [(32,old),(128,bounded),(128,old),(32,bounded)]
    for seed in range(12801,12804):
        data = {k:json.loads(Path(f'results/r128/{seed}-{k}.json').read_text())['rows']
                for k in (32,128)}
        with (out/f'{seed}.jsonl').open('x') as f:
            for i in range(256):
                key = seed*1000+i
                times = {}
                for rep in range(3):
                    j = (i+rep)%4
                    for k,scanner in arms[j:]+arms[:j]:
                        idx,chosen,trace,_ = data[k][i]
                        assert idx==data[32][i][0]
                        durations = []
                        t = clock()
                        rng = random.Random(key+900000000)
                        def answer(q):
                            return b.m.accepts(*cat[idx][:2],b.m.WORDS[q]) ^ int(rng.random()<.05)
                        result = b.packed(key,answer,k,None)
                        elapsed = clock()-t
                        assert result==(chosen,trace) and len(durations)==12
                        times.setdefault(f'{scanner.__name__}{k}',[]).append([elapsed,sum(durations)])
                print(json.dumps([key,times]),file=f)
                assert time.process_time()<240
    print('cpu_s',time.process_time(),'rss_kib',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
