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
seen.update(tuple(r['gold'][0]) for r in map(json.loads,open('results/r180/tasks.jsonl')))
with np.load('results/r181/train.npz') as train:
    seen.update(map(tuple,train['y'][:,:50].reshape(-1,10,5).argmax(2)))
rows = []
start = time.perf_counter_ns()
with (out/'tasks.jsonl').open('x') as fh:
    for seed in range(18301,18304):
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

import ctypes as ct
from active_policy import policy
from scipy.special import expit
clock = time.perf_counter_ns
beam = ct.CDLL(sys.argv[2]).scheduled
beam.argtypes = [ct.c_int]+[ct.c_void_p]*4
beam.restype = ct.c_int
meta = dict(generation_ns=clock()-start,cpu=m.cpu_model_name(),python=sys.version,numpy=np.__version__,load_ns=[])
with (out/'runs.jsonl').open('x') as fh:
    for i,r in enumerate(rows):
        if i%128==0:
            start = clock()
            with np.load(f'results/r181/{18101+i//128}.npz') as weights:
                a,b,c,d = weights.values()
            meta['load_ns'].append(clock()-start)
        def answer(q,j):
            return m.accepts(*r['gold'],m.WORDS[q])^r['noise'][40+j]
        result = dict(key=r['key'])
        for arm in random.Random(r['key']).sample('BSEJG',5):
            start = clock()
            trace = np.array(r['trace'],np.int32)
            assert trace.shape==(40,2)
            cost = np.zeros(50,np.int32)
            if arm=='G':
                x = np.zeros((1,511),np.float32)
                x[0,trace[:,0]] = 2*trace[:,1]-1
                p = expit(np.maximum(x@a+c,0)@b+d)[0,:50]
                cost[:] = np.rint(-1000*np.log(p.astype(float).clip(min=1e-7)))
            pred = clock()
            pool = np.empty((1024,12),np.uint8)
            counts = np.empty(10,np.int32)
            flags = (128 if arm in "SJG" else 0)+(256 if arm in "EJ" else 0)
            size = beam(flags,*(v.ctypes.data for v in (trace,cost,pool,counts)))
            assert size==1024
            ranked = pool.astype(int)
            ready = clock()
            log = policy(ranked,'active',None,answer,16)
            model = pool[log['selected'],1:].tobytes()
            elapsed = clock()-start
            log.update(total_ns=elapsed,pred_ns=pred-start,beam_ns=ready-pred,
                       counts=counts.tolist(),model=list(model))
            result[arm] = log
            log['digest'] = __import__('hashlib').sha256(pool.tobytes()).hexdigest()
        print(json.dumps(result),file=fh)
        assert time.process_time()<360
meta['rss_KiB'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
(out/'meta.json').write_text(json.dumps(meta,indent=2))
