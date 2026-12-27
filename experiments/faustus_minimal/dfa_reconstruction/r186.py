"""Matched in-process construction, native active selection."""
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


previous = json.load(open('results/r183/wide.json'))['logs']
with (out/'runs.jsonl').open('x') as fh:
    for r,ref in zip(map(json.loads,open('results/r183/tasks.jsonl')),previous,strict=True):
        def answer(q,j):
            return m.accepts(*r['gold'],m.WORDS[q])^r['noise'][40+j]
        rec = dict(key=r['key'])
        for arm in random.Random(r['key']).sample('PFL',3):
            start = clock()
            trace = np.array(r['trace'],np.int32)
            assert trace.shape==(40,2)
            pool = np.empty((1024,12),np.uint8)
            stats = np.empty(6,np.int32)
            n = lib.decode185(2,trace.ctypes.data,pool.ctypes.data,stats.ctypes.data)
            assert n==1024
            ready = clock()
            log = (policy(pool.astype(int),'active',None,answer,16) if arm=='P'
                   else native(pool,arm,answer))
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
