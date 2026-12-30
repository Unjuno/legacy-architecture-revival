"""Exact predictive utility of a noisy answer on unlabeled probe words."""
import json
from pathlib import Path
import random
import sys
import time

import numpy as np
from r245 import predictions
from r253 import clock, compile_prefix, count, library, m, scan, update
from r254 import ask


def scores(query,probe,loss):
    # Signed votes. Aggregate each loss stratum before exact weighting.
    levels = sorted(set(loss))
    weights = [19**int(levels[-1]-v) for v in levels]
    dtype = object if weights[0]*len(loss)*10*probe.shape[1]>=2**63 else np.int64
    cross = np.zeros((query.shape[1],probe.shape[1]),dtype=dtype)
    prior = np.zeros(probe.shape[1],dtype=dtype)
    margin = np.zeros(query.shape[1],dtype=dtype)
    for v,w in zip(levels,weights):
        mask = loss==v
        q,p = query[mask],probe[mask]
        cross += (q.T@p).astype(dtype)*w
        prior += p.sum(0).astype(dtype)*w
        margin += q.sum(0).astype(dtype)*w
    gain = np.maximum(9*abs(cross)-10*abs(prior),0).sum(1)
    return gain,abs(margin)


def acquire(key,pool,length,answer):
    tables = pool[:,1:]
    bits = np.array(random.Random(key+930000000).choices([0,1],k=64*70),np.uint8).reshape(64,70)
    probe = 2*predictions(tables,bits[:,:length]).astype(np.int32)-1
    states = np.zeros((len(pool),511),np.uint8)
    for j in range(1,511):
        states[:,j] = tables[np.arange(len(pool)),2*states[:,(j-1)//2]+(j-1)%2]
    query = 2*((tables[:,10,None]>>states)&1).astype(np.int32)-1
    loss = pool[:,0].astype(int)
    trace,log = [],[]
    for j in range(4):
        gain,margin = scores(query,probe,loss)
        q = max(range(511),key=lambda i:(gain[i],-margin[i]))
        y = answer(q,j)
        trace.append([q,y])
        log.append([int(gain[q]),int(margin[q]),int((gain==gain[q]).sum())])
        loss += (query[:,q]>0)!=y
    return trace,log


def task(lib,t,ref):
    key = t['key']
    pool = scan(lib,t['trace'])
    loss = update(pool,t['B']['trace']+t['A']['trace'])
    pool[:,0] = loss
    pool = pool[loss.argsort(kind='stable')]
    rec = dict(key=key)
    rng = random.Random(key)
    flips = [int(rng.random()<.05) for _ in range(52)][48:]

    def answer(q,j):
        return m.accepts(*t['gold'],m.WORDS[q])^flips[j]

    for name in random.Random(key).sample(['balance','short','long'],3):
        start = clock()
        if name=='balance':
            trace,log = ask(pool[:256],answer),[]
        else:
            trace,log = acquire(key,pool[:256],70 if name=='long' else 8,answer)
        elapsed = clock()-start
        arm = rec[name] = compile_prefix(key,pool,trace)
        arm.update(trace=trace,scores=log,ask_ns=elapsed)
    target = bytes(t['gold'][0]+[t['gold'][1]])
    for name in ('balance','short','long'):
        a = rec[name]
        table = bytes.fromhex(a['table'])
        a.update(hits=count(table,target,70),exact=table==target,
                 included=any(bytes(pool[i,1:])==target for i in a['ids']))
    assert rec['balance']['trace']==ref['trace']
    for field in ('bank','table','hits','ids','loss'):
        assert rec['balance'][field]==ref['1024'][field]
    return rec


if __name__=='__main__':
    root = Path(sys.argv[1])
    root.mkdir()
    lib = library(sys.argv[2])
    tasks = {t['key']:t for t in map(json.loads,open('results/r249/tasks/runs.jsonl'))}
    with open('results/r254/runs.jsonl') as source, (root/'runs.jsonl').open('x') as out:
        for ref in map(json.loads,source):
            print(json.dumps(task(lib,tasks[ref['key']],ref['256'])),file=out,flush=True)
            assert time.process_time()<360
    (root/'meta.json').write_text(json.dumps(dict(cpu=m.cpu_model_name(),python=sys.version,
        numpy=np.__version__,cpu_s=time.process_time()),indent=2))
