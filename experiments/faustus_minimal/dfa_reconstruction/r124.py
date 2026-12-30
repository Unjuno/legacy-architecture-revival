"""R124 paired noisy query selection."""
import json
import random
import resource
import sys
import time
from pathlib import Path
import numpy as np
import r110_family_generalization as m


def construct(mode, key, answer, prior):
    loss = np.zeros(len(table), np.uint8)
    trace = []
    initial = random.Random(key).sample(range(511), 12)
    k = {'teacher':128, 'eight':8, 'hybrid':8}.get(mode, 2)
    for step in range(24):
        if step < 12:
            q = initial[step]
        else:
            cutoff = np.partition(loss, k-1)[k-1]
            ids = np.concatenate([np.flatnonzero(loss == i)
                                  for i in range(int(cutoff)+1)])[:k]
            opts = np.flatnonzero(table[ids[0]] != table[ids[1]])
            if k > 2:
                votes = table[ids].sum(axis=0, dtype=np.int32)
                gap = abs(2*votes[opts]-k)
                opts = opts[gap == gap.min()]
            q = int(opts[0] if prior is None else opts[prior[opts].argmax()])
        y = answer(q)
        loss += columns[q] != y
        trace.append([q,y])
    return int(loss.argmin()), trace


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir()
    start = time.perf_counter()
    cat = m.build_catalog()
    table = m.outcome_table(cat)[2]
    columns = table.T.copy()
    excluded = {json.loads(x)['target'] for x in open('results/r122/tasks.jsonl')}
    for f in Path('results/r123').glob('*.fit'):
        excluded.update(json.loads(f.read_text())[0])
        excluded.update(json.loads(x)['target'] for x in f.with_suffix('.jsonl').read_text().splitlines())
    pool = sorted(set(range(len(cat))) - excluded)
    print('setup_s',time.perf_counter()-start,m.cpu_model_name(),sys.version,np.__version__)
    arms = ['first','freq','eight','hybrid','teacher']
    for seed in range(12401,12404):
        prior = np.bincount(json.loads(Path(f'results/r123/{seed-100}.fit').read_text())[1],minlength=511)+1
        with (out/f'{seed}.jsonl').open('x') as f:
            for i,idx in enumerate(random.Random(seed).sample(pool,256)):
                key = seed*1000+i
                row = dict(target=idx,key=key)
                for arm in arms[i%5:]+arms[:i%5]:
                    t = time.perf_counter_ns()
                    noise = random.Random(key+900000000)
                    def answer(q):
                        return m.accepts(*cat[idx][:2],m.WORDS[q]) ^ int(noise.random()<.05)
                    chosen,trace = construct(arm,key,answer,prior if arm in ('freq','hybrid') else None)
                    row[arm] = [chosen,time.perf_counter_ns()-t,trace]
                print(json.dumps(row),file=f)
                assert time.process_time()<300
    print('cpu_s',time.process_time(),'rss_kib',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
