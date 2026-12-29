"""Exact version-space elimination for the noiseless R673 grammar."""
import json
from pathlib import Path
import sys
from statistics import median
from time import perf_counter_ns as now
import numpy as np
from r673 import train, build, validate
from r665 import save


def compile_index():
    rules = tuple(m for m in range(1024) if m.bit_count()==5)
    table = tuple(sum(1<<j for j,m in enumerate(rules) if (m&x).bit_count()>=3)
                  for x in range(1024))
    return rules,table


def select(index,ids,y):
    rules,table = index
    remaining = (1<<len(rules))-1
    for i,label in zip(ids,y,strict=True):
        remaining &= table[i] if label else ~table[i]
    if not remaining:
        raise ValueError('inconsistent observations')
    return rules[(remaining & -remaining).bit_length()-1]


def run(seed, compiler=compile_index, offset=200):
    raw = json.loads(Path(f'results/r673/{seed}.json').read_text())
    head,cost = train(np.random.default_rng(np.random.SeedSequence(seed).spawn(4)[0]))
    start = now()
    index = compiler()
    compile_ns = now()-start
    size = sys.getsizeof(index)+sum(sys.getsizeof(a)+sum(map(sys.getsizeof,a)) for a in index)
    rng = np.random.default_rng(seed+offset)
    rows = []
    for row in raw['rows']:
        ids,y = np.array(row['ids']),np.array(row['labels'])
        times = {name:[] for name in ['index','full','learned16']}
        for _ in range(3):
            for name in rng.permutation(list(times)):
                start = now()
                if name=='index':
                    p = select(index,ids,y)
                else:
                    p,_ = build(name,ids,y,5,head,None)
                validate(p,5)
                times[name].append(now()-start)
                assert p==row['arms']['full' if name=='index' else name]['pick']
        rows.append(times)
    med = {k:median(median(r[k]) for r in rows) for k in rows[0]}
    offline = dict(index=compile_ns,learned16=sum(cost),full=0)
    amortized = {str(n):{k:med[k]+offline[k]/n for k in med} for n in [1,100,10000]}
    return dict(seed=seed,rows=rows,bytes=size,offline_ns=offline,med_ns=med,amortized_ns=amortized)


if __name__=='__main__':
    for seed in range(67301,67306):
        save(Path(sys.argv[1])/f'{seed}.json',run(seed))
