"""Offline flip estimation followed by integer table selection."""
import gzip
import json
import os
from pathlib import Path
import random
import sys
import time
import numpy as np
import sklearn
from sklearn.neural_network import MLPClassifier
from r339 import Answer, clock, excluded, five_targets, m, other, panel, scan, setup, words

RATES = dict(U=[.05]*9,H=[.01]*7+[.09]*2)


def compile_weights(p):
    p = np.clip(p,.002,.4)
    return np.rint(1000*np.log((1-p)/p)).astype(np.int32)


def calibrate(seed,channel,root):
    start = clock()
    eye = np.eye(9)
    x = np.tile(eye,(512,1))
    flips = np.random.default_rng(seed).random((512,9))<RATES[channel]
    data = clock()-start
    t = clock()
    counts = flips.sum(0)
    freq = compile_weights((counts+1)/514)
    count_ns = clock()-t
    t = clock()
    net = MLPClassifier(hidden_layer_sizes=(12,),batch_size=128,learning_rate_init=.01,
                        max_iter=40,n_iter_no_change=50,random_state=seed)
    net.fit(x,flips.ravel())
    fit = clock()-t
    t = clock()
    learned = compile_weights(net.predict_proba(eye)[:,1])
    convert = clock()-t
    weights = dict(B=np.ones(9,np.int32),C=freq,M=learned,O=compile_weights(RATES[channel]))
    np.savez(root/f'{seed}{channel}.npz',flips=flips,*net.coefs_,*net.intercepts_)
    return weights,dict(seed=seed,counts=counts.tolist(),weights={a:w.tolist() for a,w in weights.items()},
                        data=data,fit=fit,convert=convert,count_ns=count_ns,epochs=net.n_iter_)


def errors(bank,trace):
    # Histogram of mismatches by word length for every table.
    idx = np.arange(len(bank))
    dist = np.zeros((len(bank),9),np.int32)
    for q,y in trace:
        bits = bin(q+1)[3:]
        state = np.zeros(len(bank),np.uint8)
        for bit in bits:
            state = bank[idx,1+2*state+int(bit)]
        dist[:,len(bits)] += ((bank[:,11]>>state)&1)!=y
    return dist


def supply(lib,key,gold,channel):
    start = clock()
    rng = random.Random(key)
    trace = []

    @Answer
    def reply(q):
        w = m.WORDS[q]
        y = m.accepts(*gold,w)^int(rng.random()<RATES[channel][len(w)])
        trace.append([q,y])
        return y

    qs = panel+random.Random(key+1000000).sample(other,16)[:12]
    for q in qs:
        reply(q)
    bank = scan(lib,trace)
    order = list(range(511))
    random.Random(key+610000000).shuffle(order)
    for q in qs:
        order.remove(q)
    order = np.array(order,np.int32)
    sizes = np.empty(12,np.int32)
    j = lib.acquire336(1024,bank.ctypes.data,order.ctypes.data,len(order),12,reply,sizes.ctypes.data)
    assert 0<=j<1024 and len(trace)==48
    acquired = clock()
    return bank,j,trace,acquired-start


def trial(lib,key,gold,channel,weights):
    test = words(key,900000000)
    truth = bytes(m.accepts(*gold,w) for w in test)
    bank,j,trace,supply_ns = supply(lib,key,gold,channel)
    acquired = clock()
    dist = errors(bank,trace)
    prep = clock()-acquired
    row = dict(trace=trace,pool=bank.tobytes().hex(),supply=supply_ns,prep=prep)
    for a in random.Random(key+348).sample('DBCMO',5):
        tick = clock()
        k = j if a=='D' else int((dist@weights[a]).argmin())
        raw = bytes(bank[k,1:])
        assert len(raw)==11 and max(raw[:10])<5 and 0<raw[10]<31
        model = raw[:10],raw[10]
        built = clock()
        labels = bytes(m.accepts(*model,w) for w in test)
        end = clock()
        row[a] = dict(model=raw.hex(),labels=labels.hex(),build=built-tick,execute=end-built,
                      correct=sum(x==y for x,y in zip(labels,truth)),exact=bool(m.equivalent(model,gold)))
    assert row['D']['model']==row['B']['model']
    return row


def main(root, so):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0, {cpu})
    seen = excluded(True)
    with open('results/r340/tasks.jsonl') as f:
        seen.update(tuple(r['gold'][0]) for r in map(json.loads, f))
    with gzip.open('results/r341/tasks.jsonl.gz','rt') as f:
        seen.update(tuple(r['gold'][0]) for r in map(json.loads, f))
    with gzip.open("results/r342/tasks.jsonl.gz","rt") as f:
        seen.update(tuple(r["gold"][0]) for r in map(json.loads, f))
    with gzip.open("results/r343/tasks.jsonl.gz","rt") as f:
        seen.update(tuple(r["gold"][0]) for r in map(json.loads, f))
    with gzip.open("results/r346/tasks.jsonl.gz","rt") as f:
        seen.update(tuple(r["gold"][0]) for r in map(json.loads, f))
    with gzip.open("results/r347/tasks.jsonl.gz","rt") as f:
        seen.update(tuple(r["gold"][0]) for r in map(json.loads, f))
    meta, lib = setup(so, cpu, True)
    meta.update(excluded=len(seen),sklearn=sklearn.__version__,fits=[])
    with gzip.open(root/'tasks.jsonl.gz','xt',compresslevel=1) as dst:
        for seed in range(34801,34804):
            fits = {c:calibrate(seed+10,c,root) for c in 'UH'}
            meta['fits'].append({c:v[1] for c,v in fits.items()})
            stream = five_targets(seed,seen)
            for i in range(512):
                key = seed*10000+i
                gold = next(stream)
                row = dict(key=key,gold=gold)
                for c in random.Random(key).sample('UH',2):
                    row[c] = trial(lib,key,gold,c,fits[c][0])
                print(json.dumps(row,separators=(',',':')),file=dst)
                assert time.process_time()<240
    meta['cpu_s'] = time.process_time()
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
