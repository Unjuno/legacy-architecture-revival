"""Four beam policies on identical noisy observations."""
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import time
import numpy as np
import sklearn
from r328 import refit, source, encode, forward, words, m

clock = time.perf_counter_ns


def endpoints(t,qs,y):
    # State 5 absorbs paths requiring an unspecified transition.
    table = np.full((len(t),12),5,np.uint8)
    table[:,:t.shape[1]] = t
    idx = np.arange(len(t))[:,None]
    h = np.zeros((len(t),len(y)),np.uint8)
    for bits in qs:
        h = np.where(bits<0,h,table[idx,2*h+bits])
    return h


def score(t,qs,y):
    h = endpoints(t,qs,y)
    balance = (h[:,:,None]==np.arange(5)).transpose(0,2,1)@(2*y-1)
    loss = ((h<5)@y)-np.maximum(balance,0).sum(1)
    return loss,(balance>0)@(1<<np.arange(5))


def beam(key,trace,heads,arm,partial=score,width=32):
    learned = arm in 'LH'
    rng = np.random.default_rng(key+329000000)
    q,y = np.array(trace).T
    bits = np.array([[int(m.WORDS[i][j]=='b') if j<len(m.WORDS[i]) else -1
                      for i in q] for j in range(8)])
    t = np.empty((1,0),np.uint8)
    history = []
    counts = []
    if learned:
        x = np.pad(encode(trace),(0,50))[None,:]
        prior = np.zeros(1)
    for j in range(10):
        seen = t.max(1)+1 if j else np.ones(1,int)
        need = min(5,max((j+1)//2+1,5-(9-j)))
        k = np.arange(5)
        legal = (k<=seen[:,None])&((seen[:,None]>=need)|(k==seen[:,None]))
        parent,v = np.where(legal)
        if learned:
            p = np.maximum(forward(x,heads[j]),1e-7)*legal
            rank = prior[parent]-np.log(p[parent,v]/p.sum(1)[parent])
        else:
            rank = rng.random(len(v))
        candidates = np.column_stack((t[parent],v)).astype(np.uint8)
        counts.append(len(v))
        if arm in 'CH' or j==9:
            loss,mask = (score if j==9 else partial)(candidates,bits,y)
            order = np.lexsort((rank,loss))[:width]
        else:
            order = np.argsort(rank,kind='stable')[:width]
        t = candidates[order]
        history.append(t)
        if learned:
            prior = rank[order]
            x = x[parent[order]]
            x[np.arange(len(x)),511+5*j+v[order]] = 1
    return bytes(t[0])+bytes([mask[order[0]]]),history,counts


def task(r,heads,policies):
    key = r['key']
    test = words(key,900000000)
    truth = bytes(m.accepts(*r['gold'],w) for w in test)
    row = dict(key=key)
    for a in random.Random(key).sample(list(policies),4):
        arm,partial = policies[a]
        start = clock()
        raw,hist,counts = beam(key,r['trace'],heads if arm in 'LH' else None,arm,partial)
        assert len(raw)==11 and max(raw[:10])<5 and raw[-1]<32
        model = raw[:10],raw[-1]
        built = clock()
        labels = bytes(m.accepts(*model,w) for w in test)
        elapsed = clock()-built
        row[a] = dict(build=built-start,execute=elapsed,counts=counts,
                      history=[t.tobytes().hex() for t in hist],model=raw.hex(),
                      labels=labels.hex(),correct=sum(x==y for x,y in zip(labels,truth)),
                      exact=bool(m.equivalent(model,r['gold'])))
    return row


def main(root,offset=0,policies=None):
    if policies is None:
        policies = {a:(a,score) for a in 'RLCH'}
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    meta = dict(cpu=m.cpu_model_name(),affinity=cpu,python=sys.version,numpy=np.__version__,
                sklearn=sklearn.__version__,revision=subprocess.getoutput('git rev-parse HEAD'),fits=[])
    with (source/'tasks.jsonl').open() as f,(root/'tasks.jsonl').open('x') as dst:
        for i,r in enumerate(map(json.loads,f)):
            if not offset<=i%448<offset+128:
                continue
            if i%448==offset:
                heads,records = refit(32701+i//448)
                meta['fits'].append(records)
            print(json.dumps(task(r,heads,policies)),file=dst,flush=True)
            assert time.process_time()<300
    meta['cpu_s'] = time.process_time()
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]))
