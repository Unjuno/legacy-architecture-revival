"""Run with R129 shared library and new output directory."""
from collections import Counter
import json
import random
import resource
import sys
from pathlib import Path
import numpy as np
from r129 import b, bounded, clock

m = b.m


def agreement(left, right):
    paths = {(0,0):1}
    for _ in range(64):
        nxt = Counter()
        for (i,j), n in paths.items():
            for a in range(2):
                nxt[left[0][2*i+a],right[0][2*j+a]] += n
        paths = nxt
    assert sum(paths.values()) == 2**64
    return sum(n for (i,j),n in paths.items()
               if ((left[1]>>i) ^ (right[1]>>j)) & 1 == 0)


if __name__ == '__main__':
    out = Path(sys.argv[2])
    out.mkdir()
    start = clock()
    cat = m.build_catalog()
    _,_,b.ref.table,b.positive,b.full = m.outcome_table(cat)
    b.shortlist = bounded
    pool = set(range(len(cat)))
    for path in [Path('results/r122/tasks.jsonl'),*Path('results/r123').glob('*.jsonl'),
                 *Path('results/r124').glob('*.jsonl')]:
        pool.difference_update(json.loads(line)['target'] for line in path.read_text().splitlines())
    for s in range(12301,12304):
        pool.difference_update(json.loads(Path(f'results/r123/{s}.fit').read_text())[0])
        pool.difference_update(x[0] for x in json.loads(Path(f'results/r128/{s+500}-128.json').read_text())['rows'])
    print('setup_ns',clock()-start,m.cpu_model_name(),sys.version,np.__version__)
    arms = ['eight','hybrid','teacher']
    for seed in range(13001,13004):
        labels = json.loads(Path(f'results/r123/{seed-700}.fit').read_text())[1]
        prior = np.bincount(labels,minlength=511)+1
        with (out/f'{seed}.jsonl').open('x') as f:
            for i,idx in enumerate(random.Random(seed).sample(sorted(pool),256)):
                key = seed*1000+i
                rng = random.Random(key+500000000)
                words = [''.join(rng.choices('ab',k=64)) for _ in range(64)]
                row = dict(target=idx,key=key)
                for arm in arms[i%3:]+arms[:i%3]:
                    t = clock()
                    noise = random.Random(key+900000000)
                    def answer(q):
                        return m.accepts(*cat[idx][:2],m.WORDS[q]) ^ int(noise.random()<.05)
                    chosen,trace = b.packed(key,answer,128 if arm=='teacher' else 8,
                                            prior if arm=='hybrid' else None)
                    model = cat[chosen][:2]
                    built = clock()
                    outputs = [m.accepts(*model,w) for w in words]
                    done = clock()
                    row[arm] = dict(chosen=chosen,trace=trace,build_ns=built-t,run_ns=done-built,
                                    outputs=outputs,agree=agreement(cat[idx],model),
                                    exact=m.equivalent(cat[idx][:2],model))
                print(json.dumps(row),file=f)
                assert b.time.process_time()<180
    print('cpu_s',b.time.process_time(),'rss_kib',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
