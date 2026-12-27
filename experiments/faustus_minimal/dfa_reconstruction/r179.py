"""Generate independent tasks, pass only initial transcripts to search."""
import sys, json, random, subprocess, resource, time
from pathlib import Path
import numpy as np
from five_targets import five_targets
import r110_family_generalization as m

out = Path(sys.argv[1])
out.mkdir()
seen = {tuple(r['gold'][0]) for p in Path('results/r176').glob('1760?.jsonl')
        for r in map(json.loads,p.open()) if r['target'] is None}
panel = json.load(open('results/r152/panels.json'))['panel']
seen.update(tuple(r['gold'][0]) for r in map(json.loads,open('results/r178/tasks.jsonl')))
data = {40:[],48:[]}
start = time.perf_counter_ns()
with (out/'tasks.jsonl').open('x') as fh:
    for seed in range(17901,17904):
        targets = five_targets(seed, seen)
        for i in range(128):
            gold = next(targets)
            key = seed*1000+i
            rng = random.Random(key)
            words = panel+random.Random(key+1000000).sample(sorted(set(range(511))-set(panel)),32)
            flips = [int(rng.random()<.05) for _ in words]
            trace = [(q,m.accepts(*gold,m.WORDS[q])^z) for q,z in zip(words[:48],flips)]
            for n in data:
                data[n].extend(f'{q} {y}\n' for q,y in trace[:n])
            print(json.dumps(dict(key=key,gold=gold,trace=trace,noise=flips)),file=fh)
print('generation_ns',time.perf_counter_ns()-start)
for n in data:
    start = time.perf_counter_ns()
    raw = subprocess.check_output([sys.argv[2],str(n)],input=''.join(data[n]),text=True)
    print(n,'decode_ns',time.perf_counter_ns()-start,'rss_highwater_KiB',resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
    (out/f'search{n}.txt').write_text(raw)
print(sys.version,np.__version__,m.cpu_model_name())
