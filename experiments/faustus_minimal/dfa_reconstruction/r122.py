"""Exact acquisition to uniqueness. Output path must be fresh."""
import json
import random
import resource
import sys
import time
from pathlib import Path

import numpy as np
from r120_adaptive_membership_replication import m


def acquire(policy, seed, answer):
    start = time.perf_counter_ns()
    rng = random.Random(seed)
    pool = list(range(511))
    bits = full
    trace = []
    while len(trace) < 12 or bits & (bits - 1):
        if len(trace) < 12 or policy == 'random':
            i = rng.randrange(len(pool))
            q = pool[i]
            pool[i] = pool[-1]
            pool.pop()
        elif policy == 'pair':
            ids = m.candidate_indices(bits)
            q = int(np.argmax(table[next(ids)] != table[next(ids)]))
        else:
            ids = list(m.candidate_indices(bits))
            counts = table[ids].sum(axis=0, dtype=np.int32)
            q = int(np.minimum(counts, len(ids)-counts).argmax())
        y = answer(q)
        trace.append([q, y])
        bits &= pos[q] if y else full ^ pos[q]
        assert bits and len(trace) <= 511
    chosen = next(m.candidate_indices(bits))
    structure = catalog[chosen][:2]
    elapsed = (time.perf_counter_ns()-start)/1000
    return structure, dict(us=elapsed, trace=trace, chosen=chosen)


start = time.perf_counter()
catalog = m.build_catalog()
_, _, table, pos, full = m.outcome_table(catalog)
setup = time.perf_counter()-start
exclude = set()
for pattern in ('r119_*attempt002', 'r120_*attempt001'):
    path, = Path('results').glob(pattern+'/tasks.json')
    exclude.update(x['catalog_index'] for x in json.loads(path.read_text())['tasks'])
pool_ids = sorted(set(range(len(catalog))) - exclude)
arms = ['random', 'balanced', 'pair']
with open(sys.argv[1], 'x') as out:
    for seed in (12201, 12202, 12203):
        for j, idx in enumerate(random.Random(seed).sample(pool_ids, 512)):
            truth = catalog[idx][:2]
            row = dict(seed=seed, target=idx)
            for arm in arms[j%3:] + arms[:j%3]:
                structure, row[arm] = acquire(
                    arm, seed*1000+j, lambda q: m.accepts(*truth, m.WORDS[q]))
                assert m.equivalent(structure, truth)
            print(json.dumps(row), file=out)
            assert time.process_time() < 300
print(json.dumps(dict(setup_s=setup, cpu_s=time.process_time(),
                      rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                      cpu=m.cpu_model_name(), python=sys.version, numpy=np.__version__)))
