"""Paired edge heads trained with true or blank prefixes."""
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import time
import numpy as np
import sklearn
from sklearn.neural_network import MLPClassifier
from five_targets import five_targets
from r326 import supply, encode, clock, m, expit, predictions, words


def fit(x,y,seed):
    start = clock()
    net = MLPClassifier((32,),batch_size=128,max_iter=10,tol=0,
                        random_state=seed).fit(x,y)
    return (*net.coefs_,*net.intercepts_),clock()-start,net.loss_curve_


def training(seed,seen,root):
    start = clock()
    stream = five_targets(seed,seen)
    graphs = [next(stream) for _ in range(4096)]
    x = np.zeros((4096,561),np.float32)
    for i,g in enumerate(graphs):
        x[i,:511] = encode(supply(None,seed*10000+i,g,False)[0])
    edges = np.array([g[0] for g in graphs])
    masks = np.array([g[1] for g in graphs])
    y = np.eye(5,dtype=np.uint8)[edges]
    bits = (masks[:,None]>>np.arange(5))&1
    info = dict(data=clock()-start,heads={})
    np.savez_compressed(root/f'{seed}.npz',x=x[:,:511],edges=edges,masks=masks)
    models = {}
    for a in ['M']+random.Random(seed).sample('IP',2):
        z = x.copy()
        models[a] = []
        for j in range(1 if a=='M' else 10):
            w,elapsed,loss = fit(z,bits if a=='M' else y[:,j],seed*100+j)
            info['heads'][a+str(j)] = dict(ns=elapsed,loss=loss)
            models[a].append(w)
            if a=='P':
                z[:,511+5*j:516+5*j] = y[:,j]
    return models,info


def forward(x,head):
    w,v,b,c = head
    return expit(np.maximum(x@w+b,0)@v+c)


def decode(trace,heads,condition,teacher=None):
    x = np.zeros(561,np.float32)
    x[:511] = encode(trace)
    mask = sum(1<<i for i,p in enumerate(forward(x,heads['M'][0])) if p>=.5)
    seen = 1
    edges = []
    for j,head in enumerate(heads[condition]):
        p = forward(x,head)
        need = min(5,max((j+1)//2+1,5-(9-j)))
        pred = seen if seen<need else int(p[:seen+1].argmax())
        edges.append(pred)
        value = pred if teacher is None else teacher[j]
        if condition=='P':
            x[511+5*j+value] = 1
        seen += int(value==seen)
    assert seen==5
    return bytes(edges+[mask])


def task(r,heads):
    key,gold = r['key'],r['gold']
    trace,_,cost = supply(None,key,gold,False)
    assert trace[:36]==r['A']['trace'][:36]
    test = words(key,900000000)
    truth = bytes(m.accepts(*gold,x) for x in test)
    row = dict(key=key,gold=gold,trace=trace,supply=cost)
    bank = np.frombuffer(bytes.fromhex(r['A']['bank']),np.uint8).reshape(-1,12)
    q,y = np.array(trace[36:]).T
    loss = bank[:,0]+(predictions(bank[:,1:])[:,q]!=y).sum(1)
    baseline = bytes(bank[loss.argmin(),1:])
    for a in random.Random(key).sample('IPC',3):
        tick = clock()
        raw = baseline if a=='C' else decode(trace,heads,a)
        assert len(raw)==11 and max(raw[:10])<5 and raw[10]<32
        model = raw[:10],raw[10]
        built = clock()
        labels = bytes(m.accepts(*model,x) for x in test)
        row[a] = dict(build=built-tick if a!='C' else None,execute=clock()-built,
                      model=raw.hex(),labels=labels.hex(),exact=bool(m.equivalent(model,gold)),
                      correct=sum(x==y for x,y in zip(labels,truth)))
    row['O'] = list(decode(trace,heads,'P',gold[0])[:10])
    return row


def main(root):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    meta = dict(cpu=m.cpu_model_name(),affinity=cpu,python=sys.version,numpy=np.__version__,
                sklearn=sklearn.__version__,revision=subprocess.getoutput('git rev-parse HEAD'),fits=[])
    with open('results/r324/tasks.jsonl') as f:
        rows = list(map(json.loads,f))
    seen = {tuple(r['gold'][0]) for r in rows}
    assert len(seen)==1536
    with (root/'tasks.jsonl').open('x') as dst:
        for j in range(3):
            heads,info = training(32701+j,seen,root)
            meta['fits'].append(info)
            for r in rows[512*j+64:512*(j+1)]:
                print(json.dumps(task(r,heads)),file=dst,flush=True)
                assert time.process_time()<300
    meta['cpu_s'] = time.process_time()
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]))
