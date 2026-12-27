"""Generate independent tasks, pass only initial transcripts to search."""
import sys, json, random, subprocess, resource, time
from pathlib import Path
import numpy as np
import r110_family_generalization as m

out = Path(sys.argv[1])
out.mkdir()
seen = {tuple(r['gold'][0]) for p in Path('results/r176').glob('1760?.jsonl')
        for r in map(json.loads,p.open()) if r['target'] is None}
panel = json.load(open('results/r152/panels.json'))['panel']
def five_targets(seed):
    rng = random.Random(seed)
    while True:
        raw = rng.choices(range(5),k=10)
        mask = rng.randrange(1,31)
        order = [0]
        for i in order:
            for v in raw[2*i:2*i+2]:
                if v not in order:
                    order.append(v)
        if len(order)!=5:
            continue
        t = tuple(order.index(raw[2*i+s]) for i in order for s in (0,1))
        a = sum(((mask>>v)&1)<<i for i,v in enumerate(order))
        labels = [(a>>i)&1 for i in range(5)]
        for _ in range(4):
            pairs = [(labels[i],labels[t[2*i]],labels[t[2*i+1]]) for i in range(5)]
            labels = [pairs.index(x) for x in pairs]
        if len(set(labels))==5 and t not in seen:
            seen.add(t)
            yield t,a


data = []
start = time.perf_counter_ns()
with (out/'tasks.jsonl').open('x') as fh:
    for seed in range(17801,17804):
        targets = five_targets(seed)
        for i in range(128):
            gold = next(targets)
            key = seed*1000+i
            rng = random.Random(key)
            words = panel+random.Random(key+1000000).sample(sorted(set(range(511))-set(panel)),32)
            flips = [int(rng.random()<.05) for _ in words]
            trace = [(q,m.accepts(*gold,m.WORDS[q])^z) for q,z in zip(words[:48],flips)]
            data.extend(f'{q} {y}\n' for q,y in trace)
            print(json.dumps(dict(key=key,gold=gold,trace=trace,extra=words[48:],noise=flips[48:])),file=fh)
print('generation_ns',time.perf_counter_ns()-start)
start = time.perf_counter_ns()
raw = subprocess.check_output([sys.argv[2]],input=''.join(data),text=True)
print('decode_ns',time.perf_counter_ns()-start,'rss_KiB',resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
(out/'search.txt').write_text(raw)
print(sys.version,np.__version__,m.cpu_model_name())
