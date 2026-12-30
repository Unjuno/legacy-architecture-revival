"""Matched in-process construction, fixed panel mask ablation."""
import ctypes as ct
import hashlib, json, random, resource, sys, time
from pathlib import Path
import numpy as np
from active_policy import m, policy

clock = time.perf_counter_ns
rss = lambda: resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
out = Path(sys.argv[1])
out.mkdir()
lib = ct.CDLL(sys.argv[2])
lib.setup.restype = ct.c_longlong
lib.prepare.restype = ct.c_size_t
lib.decode185.argtypes = [ct.c_int]+[ct.c_void_p]*3
meta = dict(cpu=m.cpu_model_name(),numpy=np.__version__,python=sys.version)
start = clock()
assert lib.setup()==3705306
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
previous = json.load(open('results/r183/wide.json'))['logs']
with (out/'runs.jsonl').open('x') as fh:
    for r,ref in zip(map(json.loads,open('results/r183/tasks.jsonl')),previous,strict=True):
        def answer(q,j):
            return m.accepts(*r['gold'],m.WORDS[q])^r['noise'][40+j]
        rec = dict(key=r['key'])
        for arm in random.Random(r['key']).sample('PMZ',3):
            start = clock()
            trace = np.array(r['trace'],np.int32)
            assert trace.shape==(40,2)
            pool = np.empty((1024,12),np.uint8)
            stats = np.empty(6,np.int32)
            n = lib.decode185('PMZ'.index(arm),trace.ctypes.data,pool.ctypes.data,stats.ctypes.data)
            assert n==1024
            ranked = pool.astype(int)
            ready = clock()
            log = policy(ranked,'active',None,answer,16)
            model = pool[log['selected'],1:].tobytes()
            log.update(total_ns=clock()-start,scan_ns=ready-start,model=list(model),
                       stats=stats.tolist(),digest=hashlib.sha256(pool.tobytes()).hexdigest())
            rec[arm] = log
            assert all(log[k]==ref[k] for k in ('digest','model','selected'))
            assert list(map(list,log['trace']))==ref['trace']
        print(json.dumps(rec),file=fh)
        assert time.process_time()<360
meta.update(peak_KiB=rss())
(out/'meta.json').write_text(json.dumps(meta,indent=2))
