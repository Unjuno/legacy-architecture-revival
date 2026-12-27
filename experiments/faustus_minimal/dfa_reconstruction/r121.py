"""Paired R120 acquisition replay. Run from repository root."""
import json, time, resource, sys
from pathlib import Path
import numpy as np
from r120_adaptive_membership_replication import active_choice, m


def acquire(initial, answer, fast):
    bits = full
    asked = set()
    queries = []
    for step in range(24):
        if step < 12:
            q = initial[step]
        elif fast:
            ids = list(m.candidate_indices(bits))
            votes = table[ids].sum(axis=0, dtype=np.int32)
            scores = np.minimum(votes, len(ids) - votes)
            q = int(scores.argmax())
            if scores[q] == 0:
                q = next(i for i in range(511) if i not in asked)
        else:
            q = active_choice(bits, [i for i in range(511) if i not in asked], positives)
        queries.append(q)
        asked.add(q)
        bits &= positives[q] if answer(q) else full ^ positives[q]
    return queries, catalog[next(m.candidate_indices(bits))][:2]


start = time.process_time()
catalog = m.build_catalog()
_, _, table, positives, full = m.outcome_table(catalog)
setup = time.process_time() - start
rows = json.loads(Path(sys.argv[1]).read_text())
records = []
for i, row in enumerate(rows[:8] + rows):
    truth = catalog[row['catalog_index']][:2]
    trace = row['query_ids']['active']
    ref = row['policies']['active']['24']['chosen_catalog_index']
    def oracle(q):
        return m.accepts(*truth, m.WORDS[q])
    times = [0, 0]
    for fast in (i % 2, 1 - i % 2):
        t = time.perf_counter_ns()
        queries, structure = acquire(trace['initial'], oracle, fast)
        times[fast] = time.perf_counter_ns() - t
        assert queries == trace['initial'] + trace['extra'][:12]
        assert structure == catalog[ref][:2]
    if i >= 8:
        records.append([row['task_id'], *times])
assert len(records) == 1536
stats = []
for block in np.array([x[1:] for x in records]).reshape(3, 512, 2):
    ratios = block[:, 0] / block[:, 1]
    draws = np.random.default_rng(121).choice(ratios, (10000, 512))
    stats.append(dict(median_ns=np.median(block, axis=0).tolist(),
                      ratio=np.median(ratios),
                      ci=np.quantile(np.median(draws, axis=1), [.025, .975]).tolist()))
print(stats)
with open(sys.argv[2], 'x') as f:
    json.dump(dict(setup_cpu_s=setup, cpu_s=time.process_time()-start,
                   rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                   blocks=stats, task_reference_fast_ns=records), f)
