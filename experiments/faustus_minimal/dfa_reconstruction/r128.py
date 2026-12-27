"""Run each R128 cell in an isolated interpreter."""
import json
import subprocess
import sys
from pathlib import Path

out = Path(sys.argv[1])
if len(sys.argv) == 2:
    out.mkdir()
    sizes = [16,32,64,128]
    for i in range(3):
        for k in sizes[i:]+sizes[:i]:
            subprocess.run([sys.executable,__file__,str(out),str(12801+i),str(k)],check=True)
    sys.exit()

import random
import resource
import time
import r127 as backend

seed,k = map(int,sys.argv[2:])
start = time.perf_counter()
m = backend.m
cat = m.build_catalog()
_,_,backend.ref.table,backend.positive,backend.full = m.outcome_table(cat)
pool = set(range(len(cat)))
for path in [Path('results/r122/tasks.jsonl'),*Path('results/r123').glob('*.jsonl'),
             *Path('results/r124').glob('*.jsonl')]:
    pool.difference_update(json.loads(line)['target'] for line in path.read_text().splitlines())
for s in range(12301,12304):
    pool.difference_update(json.loads(Path(f'results/r123/{s}.fit').read_text())[0])
targets = random.Random(seed).sample(sorted(pool),256)
data = dict(seed=seed,k=k,setup_s=time.perf_counter()-start,cpu=m.cpu_model_name(),
            python=sys.version,numpy=backend.np.__version__,rows=[])
for step in range(-8,256):
    i = abs(step)
    key = seed*1000+i
    idx = targets[i]
    ns = []
    for repeat in range(3):
        t = time.perf_counter_ns()
        rng = random.Random(key+900000000)
        def answer(q):
            return m.accepts(*cat[idx][:2],m.WORDS[q]) ^ int(rng.random()<.05)
        result = backend.packed(key,answer,k,None)
        ns.append(time.perf_counter_ns()-t)
        if repeat:
            assert result==previous
        previous = result
    if step >= 0:
        data['rows'].append([idx,*result,ns])
    assert time.process_time()<120
data.update(cpu_s=time.process_time(),rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
with (out/f'{seed}-{k}.json').open('x') as f:
    json.dump(data,f)
