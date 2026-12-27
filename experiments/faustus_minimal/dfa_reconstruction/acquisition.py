"""Shared fresh five-state acquisition from R189."""
from pathlib import Path
import json, sys, random, resource, time
import numpy as np
from five_targets import five_targets
import r110_family_generalization as m


def acquire(out,library,seed0,steps,extra_exclusions,record,diagnose=None, weighted=False, novelty=False, probe_policy=None, initial_policy=None, pair_policy=None):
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
    for prior in extra_exclusions:
        path = Path(f'results/r{prior}')
        if prior in (203,204,205,206):
            for seed in range(prior*100+1,prior*100+4):
                seen.update(tuple(t) for t,_,_ in map(json.loads,(path/f'{seed}.proposals').open()))
        if prior == 208:
            path /= "frozen"
        if prior in (194,195):
            path /= 'uniform'
        seen.update(tuple(r['gold'][0]) for r in map(json.loads,(path/'tasks.jsonl').open()))
    rows = []
    start = time.perf_counter_ns()
    with (out/'tasks.jsonl').open('x') as fh:
        for seed in range(seed0,seed0+3):
            targets = five_targets(seed, seen)
            if seed0 in (20501,20601):
                from r203 import reversed_sample
                targets = reversed_sample(targets, seed, out, include_panel=True)
            for i in range(512 if seed0==21601 else 256 if seed0 in (21701,21801,21901,22101) else 320 if seed0 in (20501,20601) else 128):
                gold = next(targets)
                key = seed*1000+i
                rng = random.Random(key)
                words = panel+random.Random(key+1000000).sample(sorted(set(range(511))-set(panel)),32)
                flips = [int(rng.random()<.05) for _ in range(steps)]
                trace = [(q,m.accepts(*gold,m.WORDS[q])^z) for q,z in zip(words[:40],flips)]
                rows.append(dict(key=key,gold=gold,trace=trace,noise=flips))
                print(json.dumps(rows[-1]),file=fh)

    clock = time.perf_counter_ns
    data_ns = clock()-start
    import ctypes as ct
    import hashlib

    rss = lambda: resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    lib = ct.CDLL(library)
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
    if weighted and novelty:
        raise ValueError("choose one voting policy")
    extend = lib.extend195 if novelty else (lib.extend194 if weighted else lib.extend189)
    extend.argtypes = [ct.c_void_p,callback]+[ct.c_void_p]*(3+int(novelty))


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
            if pair_policy:
                pair_policy(rec, pool, lambda q,j=0: m.accepts(*r["gold"],m.WORDS[q])^r["noise"][40+j])
            if initial_policy:
                initial_policy(rec, pool, trace)
            initial_cutoff = int(pool[-1,0]) if diagnose else None
            for n in range(48,steps+1,8):
                if len(r["noise"])<n: raise ValueError("short noise vector")
                def answer(q,j):
                    try:
                        return m.accepts(*r["gold"],m.WORDS[q])^r["noise"][n-8+j]
                    except Exception:
                        return -1
                if probe_policy and n==56:
                    probe_policy(lib, rec, pool, extend, callback(answer))
                if seed0==20901 and n==56:
                    from r209 import branches
                    branches(lib, trace, rec, pool, extend, callback(answer))
                if seed0==20601 and n==56:
                    lib.extend206.argtypes = extend.argtypes
                    start = clock()
                    prefix = np.empty((3,2),np.int32)
                    work = np.empty(3,np.int32)
                    partial = np.empty(1024,np.uint8)
                    k = lib.extend206(pool.ctypes.data,callback(answer),prefix.ctypes.data,
                                      work.ctypes.data,partial.ctypes.data)
                    if not 0<=k<1024:
                        raise ValueError("short extension failed",k)
                    model = pool[k,1:].tobytes()
                    elapsed = clock()-start
                    rec[51] = dict(selected=k,trace=prefix.tolist(),model=list(model),extend_ns=elapsed)
                start = clock()
                if novelty and n == 48:
                    used = np.zeros(511, np.uint8)
                    used[trace[:, 0]] = 1
                extra = np.empty((8,2),np.int32)
                work = np.empty(3,np.int32)
                updated = np.empty(1024,np.uint8)
                k = extend(pool.ctypes.data,callback(answer),extra.ctypes.data,
                                  work.ctypes.data,updated.ctypes.data,
                           *((used.ctypes.data,) if novelty else ()))
                if not 0<=k<1024: raise ValueError("native acquisition failed",k)
                cutoff = int(pool[-1,0]) if diagnose else None
                pool[:,0] = updated
                model = pool[k,1:].tobytes()
                elapsed = clock()-start

                log = dict(trace=extra.tolist(),selected=k,model=list(model),extend_ns=elapsed)
                record(log,n,pool,r['key'],updated,k)
                if diagnose and seed0==20701:
                    if n==56:
                        both = np.concatenate([np.array(rec[48]["trace"],np.int32),extra])
                        diagnose(lib,trace,both,pool,initial_cutoff,log)
                elif diagnose and n==48:
                    diagnose(lib,trace,extra,pool,cutoff,log)
                rec[n] = log
            print(json.dumps(rec),file=fh)
            assert time.process_time()<360
    meta['peak_KiB'] = rss()
    (out/'meta.json').write_text(json.dumps(meta,indent=2))
