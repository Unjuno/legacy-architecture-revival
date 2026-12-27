"""Build five-state tables with matched prefix search budgets."""
import ctypes as ct
import json, sys, time, random, resource
from pathlib import Path
import numpy as np
from scipy.special import expit
from active_policy import policy,m

clock = time.perf_counter_ns
out = Path(sys.argv[1])
out.mkdir()
beam = ct.CDLL(sys.argv[2]).beam
beam.argtypes = [ct.c_void_p]*4
beam.restype = ct.c_int
meta = dict(cpu=m.cpu_model_name(),python=sys.version,numpy=np.__version__,load_ns=[])
with (out/'runs.jsonl').open('x') as fh:
    for i,r in enumerate(map(json.loads,open('results/r180/tasks.jsonl'))):
        if i%128==0:
            start = clock()
            with np.load(f'results/r181/{18101+i//128}.npz') as weights:
                a,b,c,d = weights.values()
            meta['load_ns'].append(clock()-start)
        def answer(q,j):
            return m.accepts(*r['gold'],m.WORDS[q])^r['noise'][40+j]
        result = dict(key=r['key'])
        for arm in random.Random(r['key']).sample('GC',2):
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
            size = beam(*(v.ctypes.data for v in (trace,cost,pool,counts)))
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
