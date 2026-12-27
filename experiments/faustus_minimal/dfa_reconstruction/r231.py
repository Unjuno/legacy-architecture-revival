"""Factor initial list membership and tie priority within R230."""
import json
from pathlib import Path
import random
import resource
import sys
import time

import ctypes as ct
import numpy as np
from r230 import callback, m, prepare, scan, serve, setup, source

clock = time.perf_counter_ns


def order(pool,priority,extra):
    score = pool[:,0].astype(int)
    if priority=='O':
        for q,y in extra:
            h = np.zeros(len(pool),int)
            for bit in bin(q+1)[3:]:
                h = pool[np.arange(len(pool)),1+2*h+int(bit)]
            score -= ((pool[:,11]>>h)&1)!=y
    # Catalogue order is lexicographic on the ten destinations then the mask.
    idx = np.lexsort((*pool[:,11:0:-1].T,score))
    return pool[idx]


def run(lib,pool,priority,extra,answer,words):
    start = clock()
    body = order(pool,priority,extra)
    sorted_at = clock()
    trace = np.empty((8,2),np.int32)
    stats = np.zeros(3,np.int32)
    loss = np.empty(1024,np.uint8)
    k = lib.extend189(body.ctypes.data,callback(answer),trace.ctypes.data,
                      stats.ctypes.data,loss.ctypes.data)
    assert 0<=k<1024
    pred = serve(body[k,1:],words)
    end = clock()
    return dict(model=body[k,1:].tolist(),k=k,trace=trace.tolist(),
                order_ns=sorted_at-start,suffix_ns=end-sorted_at),pred


def study(root,path):
    root.mkdir()
    start = clock()
    lib = setup(path)
    setup_ns = clock()-start
    refs = map(json.loads,open('results/r230/runs.jsonl'))
    with (root/'runs.jsonl').open('x') as fh:
        for r,ref in zip(map(json.loads,source.open()),refs,strict=True):
            key,gold = r['key'],r['gold']
            assert key==ref['key']
            rng = random.Random(key)
            flips = [int(rng.random()<.05) for _ in range(56)]
            rng = random.Random(key+400000000)
            words = [''.join(rng.choices('ab',k=68)) for _ in range(100)]
            truth = [m.accepts(*gold,w) for w in words]

            def answer(q,j):
                return m.accepts(*gold,m.WORDS[q])^flips[48+j]

            extra = r['A']['extra']
            prefix = r['trace']+extra
            start = clock()
            original = scan(lib,r['trace'])
            scanned = clock()
            old = prepare(lib,'O',original,prefix)
            updated = clock()
            new = prepare(lib,'N',original,prefix)
            end = clock()
            shared = len(set(map(bytes,old[:,1:])) & set(map(bytes,new[:,1:])))
            rec = dict(key=key,shared=shared,initial_ns=scanned-start,
                       update_ns=updated-scanned,refresh_ns=end-updated)
            for a in random.Random(key).sample(['OO','ON','NO','NN'],4):
                log,pred = run(lib,old if a[0]=='O' else new,a[1],extra,answer,words)
                model = log['model']
                log.update(exact=m.equivalent((model[:10],model[10]),gold),
                           correct=sum(x==y for x,y in zip(pred,truth)))
                if a[0]==a[1]:
                    assert log['trace']==ref[a[0]]
                    assert all(log[k]==v for k,v in ref[a].items())
                rec[a] = log
            print(json.dumps(rec),file=fh)
            assert time.process_time()<360
    meta = dict(cpu=m.cpu_model_name(),setup_ns=setup_ns,python=sys.version,numpy=np.__version__,
                peak_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,cpu_s=time.process_time())
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    study(Path(sys.argv[1]),sys.argv[2])
