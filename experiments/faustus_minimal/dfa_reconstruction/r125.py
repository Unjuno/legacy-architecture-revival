"""Packed exact replay of R124 eight."""
import itertools
import json
import random
import resource
import time
from pathlib import Path
import numpy as np
import r124 as ref

m = ref.m


def packed(key, answer):
    buckets = [full]
    initial = random.Random(key).sample(range(511),12)
    trace = []
    for j in range(24):
        if j < 12:
            q = initial[j]
        else:
            stream = itertools.chain.from_iterable(map(m.candidate_indices,buckets))
            ids = list(itertools.islice(stream,8))
            options = np.flatnonzero(ref.table[ids[0]] ^ ref.table[ids[1]])
            votes = ref.table[ids].sum(axis=0,dtype=np.int32)
            q = int(options[abs(2*votes[options]-8).argmin()])
        y = answer(q)
        trace.append([q,y])
        agree = positive[q] if y else full ^ positive[q]
        carry = 0
        for i,bits in enumerate(buckets):
            same = bits & agree
            buckets[i] = same | carry
            carry = bits ^ same
        buckets.append(carry)
    return next(m.candidate_indices(next(filter(bool,buckets)))),trace


start = time.perf_counter()
cat = m.build_catalog()
_,_,ref.table,positive,full = m.outcome_table(cat)
ref.columns = ref.table.T.copy()
print('setup',time.perf_counter()-start)
with open('results/r125.jsonl','x') as out:
    for seed in range(12401,12404):
        ratios = []
        for i,line in enumerate(Path(f'results/r124/{seed}.jsonl').read_text().splitlines()):
            row = json.loads(line)
            key = row['key']
            times = [0,0]
            for use in (i%2,1-i%2):
                t = time.perf_counter_ns()
                rng = random.Random(key+900000000)
                def answer(q):
                    return m.accepts(*cat[row['target']][:2],m.WORDS[q]) ^ int(rng.random()<.05)
                chosen, trace = packed(key,answer) if use else ref.construct('eight',key,answer,None)
                times[use] = time.perf_counter_ns()-t
                assert chosen==row['eight'][0] and trace==row['eight'][2]
            print(json.dumps([seed,key,*times]),file=out)
            ratios.append(times[0]/times[1])
            assert time.process_time()<180
        assert len(ratios)==256
        draws = np.random.default_rng(seed).choice(ratios,(10000,256))
        print(seed,np.median(ratios),np.quantile(np.median(draws,axis=1),[.025,.975]))
print(time.process_time(),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
