"""Packed exact replay of R124 arms."""
import itertools


def shortlist(buckets, k):
    ids = []
    for bits in buckets:
        if not bits:
            continue
        need = k-len(ids)
        if need >= 16 and bits.bit_count() >= 16:
            raw = bits.to_bytes((bits.bit_length()+7)//8, "little")
            flags = np.unpackbits(np.frombuffer(raw, np.uint8), bitorder="little")
            ids.extend(np.flatnonzero(flags)[:need].tolist())
        else:
            ids.extend(itertools.islice(m.candidate_indices(bits), need))
        if len(ids) == k:
            return ids
    raise ValueError("incomplete catalog")

import json
import random
import resource
import time
from pathlib import Path
import numpy as np
import r124 as ref

m = ref.m


def packed(key, answer, k, prior, *, short=False, revisit=None, calls=24, stop_gap=None, probe=False, revisit_from=20, fixed=None):
    pending = None
    buckets = [full]
    initial = random.Random(key).sample(range(511),12) if fixed is None else fixed
    if short:
        initial = list(range(7)) + [q for q in initial if q >= 7][:5]
    trace = []
    for j in range(calls):
        if fixed is not None and j < len(fixed):
            q = fixed[j]
        elif pending is not None:
            q = pending[0]
        elif fixed is None and j < 12:
            q = initial[j]
        elif j >= revisit_from and revisit is not None:
            q = revisit(trace, shortlist(buckets, k))
        else:
            ids = shortlist(buckets, k)
            options = np.flatnonzero(ref.table[ids[0]] ^ ref.table[ids[1]])
            votes = ref.table[ids].sum(axis=0,dtype=np.int32)
            gap = abs(2*votes[options]-k)
            ties = options[gap == gap.min()]
            q = int(ties[0] if prior is None else ties[prior[ties].argmax()])
        y = answer(q)
        trace.append([q,y])
        agree = positive[q] if y else full ^ positive[q]
        carry = 0
        for i,bits in enumerate(buckets):
            same = bits & agree
            buckets[i] = same | carry
            carry = bits ^ same
        buckets.append(carry)
        if pending is not None:
            if y == pending[1]:
                break
            pending = None
            stop_gap = None
        if stop_gap is not None and 24 <= j+1 < calls:
            best = next(i for i,v in enumerate(buckets) if v)
            if buckets[best].bit_count()==1 and not any(buckets[best+1:best+stop_gap]):
                if not probe:
                    break
                a,b = shortlist(buckets,2)
                separator = int(np.flatnonzero(ref.table[a]^ref.table[b])[0])
                pending = (separator,int(ref.table[a,separator]))
    return next(m.candidate_indices(next(filter(bool,buckets)))),trace


import sys

if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir()
    start = time.perf_counter()
    cat = m.build_catalog()
    _,_,ref.table,positive,full = m.outcome_table(cat)
    stats = dict(setup_s=time.perf_counter()-start, cpu=m.cpu_model_name(),
                 python=sys.version, numpy=np.__version__, blocks={})
    arms = ['eight','hybrid','teacher']
    for seed in range(12401,12404):
        labels = json.loads(Path(f'results/r123/{seed-100}.fit').read_text())[1]
        counts = np.bincount(labels,minlength=511)+1
        times, hits = [], []
        with (out/f'{seed}.jsonl').open('x') as f:
            for i,line in enumerate(Path(f'results/r124/{seed}.jsonl').read_text().splitlines()):
                row = json.loads(line)
                key = row['key']
                raw = {a:[] for a in arms}
                for repeat in range(3):
                    shift = (i+repeat)%3
                    for arm in arms[shift:]+arms[:shift]:
                        t = time.perf_counter_ns()
                        rng = random.Random(key+900000000)
                        def answer(q):
                            return m.accepts(*cat[row['target']][:2],m.WORDS[q]) ^ int(rng.random()<.05)
                        chosen,trace = packed(key,answer,128 if arm=='teacher' else 8,
                                              counts if arm=='hybrid' else None)
                        raw[arm].append(time.perf_counter_ns()-t)
                        assert chosen==row[arm][0] and trace==row[arm][2]
                print(json.dumps(dict(key=key,ns=raw)),file=f)
                times.append([np.median(raw[a]) for a in arms])
                hits.append([int(row[a][0]==row['target']) for a in arms])
                assert time.process_time()<180
        assert len(times)==256
        ix = np.random.default_rng(seed).integers(256,size=(10000,256))
        block = stats['blocks'][seed] = {}
        for j,a in enumerate(arms):
            block[a] = dict(median_ms=np.median(np.array(times)[:,j])/1e6)
            if j==2:
                continue
            delta = np.array(hits)[:,j]-np.array(hits)[:,2]
            ratio = np.array(times)[:,2]/np.array(times)[:,j]
            for name,v,fn in [('accuracy',delta,np.mean),('speed',ratio,np.median)]:
                block[a][name] = [fn(v),*np.quantile(fn(v[ix],axis=1),[.025,.975])]
    stats.update(cpu_s=time.process_time(),rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    (out/'summary.json').write_text(json.dumps(stats,indent=2))
