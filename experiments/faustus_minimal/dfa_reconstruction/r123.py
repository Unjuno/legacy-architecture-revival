"""Noisy DFA acquisition. Invoke from repository root."""
import json
import random
import resource
import sys
import time
from pathlib import Path
import numpy as np
import r110_family_generalization as m


def proposal(loss, mode, rng, counts):
    k = 128 if mode == 'teacher' else 2
    cutoff = np.partition(loss, k-1)[k-1]
    ids = np.concatenate([np.flatnonzero(loss == i) for i in range(int(cutoff)+1)])[:k]
    options = np.flatnonzero(table[ids[0]] != table[ids[1]])
    if mode == 'teacher':
        votes = table[ids].sum(axis=0, dtype=np.int32)
        return int(options[np.abs(2*votes[options]-k).argmin()])
    if mode == 'learned':
        return int(options[counts[options].argmax()])
    if mode == 'uniform':
        return int(rng.choice(options))
    assert mode == 'first'
    return int(options[0])


def acquire(answer, key, mode, counts=None):
    rng = random.Random(key)
    initial = rng.sample(range(511), 12)
    loss = np.zeros(len(table), dtype=np.uint8)
    trace = []
    for step in range(12 if mode == 'fit' else 24):
        q = initial[step] if step < 12 else proposal(loss, mode, rng, counts)
        y = answer(q, step)
        trace.append([q, y])
        loss += columns[q] != y
    if mode == 'fit':
        return proposal(loss, 'teacher', rng, None)
    return trace, int(loss.argmin())


def oracle(idx, key, noise):
    rng = random.Random(-key-900000000)
    return lambda q, step: m.accepts(*cat[idx][:2], m.WORDS[q]) ^ int(rng.random() < noise)


out = Path(sys.argv[1])
out.mkdir()
start = time.perf_counter()
cat = m.build_catalog()
table = m.outcome_table(cat)[2]
columns = table.T.copy()
excluded = {json.loads(x)['target'] for x in open('results/r122/tasks.jsonl')}
pool = sorted(set(range(len(cat))) - excluded)
print('setup_s', time.perf_counter()-start, m.cpu_model_name(), np.__version__, sys.version)
arms = ['first', 'uniform', 'learned', 'teacher']
for seed in (12301, 12302, 12303):
    sample = random.Random(seed).sample(pool, 2304)
    start = time.perf_counter()
    labels = [acquire(oracle(idx, seed*10000+j, .05), seed*10000+j, 'fit')
              for j, idx in enumerate(sample[:2048])]
    counts = np.bincount(labels, minlength=511)+1
    print(seed, 'fit_s', time.perf_counter()-start, 'count_bytes', counts.nbytes)
    (out/f'{seed}.fit').write_text(json.dumps([sample[:2048], labels]))
    with (out/f'{seed}.jsonl').open('x') as f:
        for j, idx in enumerate(sample[2048:], 2048):
            key = seed*10000+j
            for noise in (0, .05):
                row = dict(target=idx, key=key, noise=noise)
                for arm in arms[j%4:]+arms[:j%4]:
                    start = time.perf_counter_ns()
                    trace, chosen = acquire(oracle(idx,key,noise),key,arm,counts)
                    elapsed = time.perf_counter_ns()-start
                    assert m.equivalent(cat[idx][:2],cat[chosen][:2]) == (idx == chosen)
                    row[arm] = [chosen, elapsed, trace]
                print(json.dumps(row), file=f)
            assert time.process_time() < 300
print('cpu_s', time.process_time(), 'rss_kib', resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
