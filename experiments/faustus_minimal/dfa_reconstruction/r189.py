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
seen.update(tuple(r['gold'][0]) for r in map(json.loads,open('results/r183/tasks.jsonl')))
seen.update(tuple(r['gold'][0]) for r in map(json.loads,open('results/r187/tasks.jsonl')))
seen.update(tuple(r['gold'][0]) for r in map(json.loads,open('results/r188/tasks.jsonl')))
rows = []
start = time.perf_counter_ns()
with (out/'tasks.jsonl').open('x') as fh:
    for seed in range(18901,18904):
        targets = five_targets(seed, seen)
        for i in range(128):
            gold = next(targets)
            key = seed*1000+i
            rng = random.Random(key)
            words = panel+random.Random(key+1000000).sample(sorted(set(range(511))-set(panel)),32)
            flips = [int(rng.random()<.05) for _ in range(64)]
            trace = [(q,m.accepts(*gold,m.WORDS[q])^z) for q,z in zip(words[:40],flips)]
            rows.append(dict(key=key,gold=gold,trace=trace,noise=flips))
            print(json.dumps(rows[-1]),file=fh)

clock = time.perf_counter_ns
data_ns = clock()-start
import ctypes as ct
import hashlib

rss = lambda: resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
lib = ct.CDLL(sys.argv[2])
lib.setup.restype = ct.c_longlong
lib.prepare.restype = ct.c_size_t
lib.decode185.argtypes = [ct.c_int]+[ct.c_void_p]*3
meta = dict(data_ns=data_ns,cpu=m.cpu_model_name(),numpy=np.__version__,python=sys.version)
start = clock()
languages = lib.setup()
assert languages==3705306
meta.update(setup_ns=clock()-start,setup_peak_KiB=rss())
start = clock()
size = lib.prepare()
meta.update(prepare_ns=clock()-start,index_bytes=size,prepare_peak_KiB=rss())
lib.build_panel.argtypes = [ct.c_void_p]
lib.build_panel.restype = ct.c_size_t
panel = np.array(json.load(open('results/r152/panels.json'))['panel'],np.int32)
assert panel.shape==(24,)
start = clock()
allocated = lib.build_panel(panel.ctypes.data)
assert allocated>0
meta.update(panel_ns=clock()-start,panel_bytes=allocated,panel_peak_KiB=rss())
callback = ct.CFUNCTYPE(ct.c_int,ct.c_int,ct.c_int)
lib.extend189.argtypes = [ct.c_void_p,callback]+[ct.c_void_p]*3


def compile_tie(pool,key):
    loss = pool[:,0].astype(int)
    idx = loss.argsort(kind='stable')[:16]
    idx = idx[loss[idx]<=loss[idx[0]]+12]
    weights = 19**(loss[idx[-1]]-loss[idx])
    tables = pool[idx,1:]
    bits = np.array(random.Random(key+400000000).choices([0,1],k=256*71)).reshape(256,71)
    states = np.zeros((len(idx),256),int)
    for bit in bits.T:
        states = tables[np.arange(len(idx))[:,None],2*states+bit]
    votes = (tables[:,10,None]>>states)&1
    margin = weights@(2*votes.astype(np.int64)-1)
    labels = np.where(margin==0,votes[0],margin>0)
    mismatch = (votes!=labels).sum(1)
    return int(idx[mismatch.argmin()]),mismatch.tolist()


with (out/'runs.jsonl').open('x') as fh:
    for r in rows:
        start = clock()
        trace = np.array(r['trace'],np.int32)
        pool = np.empty((1024,12),np.uint8)
        stats = np.empty(6,np.int32)
        assert trace.shape==(40,2)
        count = lib.decode185(2,trace.ctypes.data,pool.ctypes.data,stats.ctypes.data)
        assert count==1024
        rec = dict(key=r['key'],scan_ns=clock()-start,digest=hashlib.sha256(pool.tobytes()).hexdigest())
        for n in (48,56,64):
            if len(r["noise"])<n: raise ValueError("short noise vector")
            def answer(q,j):
                try:
                    return m.accepts(*r["gold"],m.WORDS[q])^r["noise"][n-8+j]
                except Exception:
                    return -1
            start = clock()
            extra = np.empty((8,2),np.int32)
            work = np.empty(3,np.int32)
            updated = np.empty(1024,np.uint8)
            k = lib.extend189(pool.ctypes.data,callback(answer),extra.ctypes.data,
                              work.ctypes.data,updated.ctypes.data)
            if not 0<=k<1024: raise ValueError("native acquisition failed",k)
            pool[:,0] = updated
            model = pool[k,1:].tobytes()
            elapsed = clock()-start
            start = clock()
            ties = int((updated==updated[k]).sum())
            gate_ns = clock()-start
            log = dict(trace=extra.tolist(),selected=k,model=list(model),ties=ties,
                       extend_ns=elapsed,gate_ns=gate_ns)
            if n<64 and ties>1:
                start = clock()
                winner,errors = compile_tie(pool,r['key'])
                log.update(compiled=winner,mismatch=errors,compile_ns=clock()-start)
            rec[n] = log
        print(json.dumps(rec),file=fh)
        assert time.process_time()<360
meta['peak_KiB'] = rss()
(out/'meta.json').write_text(json.dumps(meta,indent=2))
