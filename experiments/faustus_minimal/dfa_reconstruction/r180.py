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
seen.update(tuple(r['gold'][0]) for r in map(json.loads,open('results/r179/tasks.jsonl')))
rows = []
start = time.perf_counter_ns()
with (out/'tasks.jsonl').open('x') as fh:
    for seed in range(18001,18004):
        targets = five_targets(seed, seen)
        for i in range(128):
            gold = next(targets)
            key = seed*1000+i
            rng = random.Random(key)
            words = panel+random.Random(key+1000000).sample(sorted(set(range(511))-set(panel)),32)
            flips = [int(rng.random()<.05) for _ in words]
            trace = [(q,m.accepts(*gold,m.WORDS[q])^z) for q,z in zip(words[:40],flips)]
            rows.append(dict(key=key,gold=gold,trace=trace,noise=flips))
            print(json.dumps(rows[-1]),file=fh)

from active_policy import policy
clock = time.perf_counter_ns
meta = dict(generation_ns=clock()-start,python=sys.version,numpy=np.__version__,cpu=m.cpu_model_name())


def scan(mode, traces, calls):
    begin = clock()
    data = ''.join(f'{q} {y}\n' for trace in traces for q,y in trace)
    raw = subprocess.check_output([sys.argv[2],mode],input=data,text=True)
    width = 1024 if mode=='wide' else 256
    lists = [np.fromstring(line,sep=' ',dtype=int)[1:].reshape(width,12)
             for line in raw.splitlines()[1:]]
    elapsed = clock()-begin
    assert len(lists)==len(rows)
    logs,models = [],[]
    for r,body,trace in zip(rows,lists,traces):
        def answer(q,j):
            return m.accepts(*r['gold'],m.WORDS[q])^r['noise'][len(trace)+j]
        log = policy(body,'active',None,answer,calls)
        logs.append(log)
        models.append(bytes(body[log['selected'],1:].astype(np.uint8)))
    return raw,elapsed,logs,b''.join(models)


for arm in 'BWR':
    begin = clock()
    traces = [r['trace'] for r in rows]
    raw,elapsed,logs,models = scan('wide' if arm=='W' else '40',traces,8 if arm=='R' else 16)
    scans = [elapsed]
    if arm=='R':
        first = raw,logs
        traces = [tr+log['trace'] for tr,log in zip(traces,logs)]
        raw,elapsed,logs,models = scan('48',traces,8)
        scans.append(elapsed)
    meta[arm] = dict(build_ns=clock()-begin,scan_ns=scans,
                     child_highwater_KiB=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
    if arm=='R':
        prev = (out/'B.txt').read_text().splitlines()[1:]
        assert [l.split(' ',1)[1] for l in prev]==[l.split(' ',1)[1] for l in first[0].splitlines()[1:]]
        (out/'prefix.json').write_text(json.dumps(first[1]))
    (out/f'{arm}.txt').write_text(raw)
    (out/f'{arm}.json').write_text(json.dumps(logs))
    (out/f'{arm}.bin').write_bytes(models)
    print(arm,meta[arm],flush=True)
(out/'meta.json').write_text(json.dumps(meta,indent=2))
