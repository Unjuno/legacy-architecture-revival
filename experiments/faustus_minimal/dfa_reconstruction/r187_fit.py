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
rows = []
start = time.perf_counter_ns()
with (out/'tasks.jsonl').open('x') as fh:
    for seed in range(18701,18704):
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

clock = time.perf_counter_ns
data_ns = clock()-start
import ctypes as ct
import hashlib
from r173 import fit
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
lib.select186.argtypes = [ct.c_int,ct.c_void_p,callback,ct.c_void_p,ct.c_void_p]

def native(pool,arm,answer):
    start = clock()
    trace = np.empty((16,2),np.int32)
    stats = np.empty(3,np.int32)
    selected = lib.select186(int(arm=='L'),pool.ctypes.data,callback(answer),
                             trace.ctypes.data,stats.ctypes.data)
    assert 0<=selected<1024
    return dict(selected=selected,trace=trace.tolist(),work=stats.tolist(),ns=clock()-start)


with (out/'acquired.jsonl').open('x') as fh:
    for r in rows:
        def answer(q,j):
            return m.accepts(*r['gold'],m.WORDS[q])^r['noise'][40+j]
        start = clock()
        trace = np.array(r['trace'],np.int32)
        pool = np.empty((1024,12),np.uint8)
        stats = np.empty(6,np.int32)
        count = lib.decode185(2,trace.ctypes.data,pool.ctypes.data,stats.ctypes.data)
        assert count==1024
        log = native(pool,'L',answer)
        model = pool[log['selected'],1:].tobytes()
        log.update(total_ns=clock()-start,model=list(model),key=r['key'],
                   digest=hashlib.sha256(pool.tobytes()).hexdigest())
        r['F'] = dict(trace=r['trace']+log['trace'])
        print(json.dumps(log),file=fh)
for block,seed in enumerate(range(18701,18704)):
    batch = [dict(F=r['F']) for r in rows[128*block:128*(block+1)]]
    weights,mses,durations = [],[],[]
    for restart in range(4):
        start = clock()
        w,loss = fit(batch,seed+1000*restart,n=5)
        durations.append(clock()-start)
        assert np.isfinite(w).all() and np.isfinite(loss).all()
        weights.append(w)
        mses.append(loss)
        assert time.process_time()<480
    start = clock()
    best = np.argmin(mses,axis=0)
    select_ns = clock()-start
    np.savez(out/f'{seed}.npz',weights=weights,mses=mses,durations=durations,
             best=best,select_ns=select_ns)
    print(seed,time.process_time(),flush=True)
meta.update(peak_KiB=rss())
(out/'meta.json').write_text(json.dumps(meta,indent=2))
