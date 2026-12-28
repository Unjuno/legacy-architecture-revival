"""Bank-conditioned single-pass table generation and assisted selection."""
import ctypes as ct
import gzip
import json
import os
from pathlib import Path
import random
import subprocess
import sys
from time import perf_counter_ns as clock
import numpy as np
import sklearn
from scipy.special import expit
from sklearn.neural_network import MLPClassifier
from r381 import words,m


def read(n,folder=None):
    folder = Path(f'results/r{n}') if folder is None else folder
    with gzip.open(folder/'tasks.jsonl.gz') as src:
        for r in map(json.loads,src):
            z = next(t for t in r['runs'] if t['arm']==('H' if n==395 else 'B'))
            yield (r['key'],bytes(r['gold'][0]+[r['gold'][1]]),
                   np.frombuffer(bytes.fromhex(r['pool']),np.uint8).reshape(1024,12),
                   np.array(z['trace'],np.int32),np.array(r['w'],np.int32),z['model'])


def slots(t):
    return np.column_stack((np.eye(5)[t[:,:10]].reshape(-1,50),
                            (t[:,10,None]>>np.arange(5))&1))


def features(data,raw=False):
    bank,trace,w = data[2:5]
    loss = np.empty(1024,np.int32)
    lib.losses(*(a.ctypes.data for a in (bank,trace,w,loss)))
    t = bank[:,1:]
    if raw:
        return bytes(t[loss.argmin()])
    mass = np.exp((loss.min()-loss)/1000.)
    design = slots(t)
    return (mass/mass.sum())@design,design


def decode(p):
    edges = []
    seen = 1
    for j,row in enumerate(p[:50].reshape(10,5)):
        need = min(5,max((j+1)//2+1,j-4))
        edge = seen if seen<need else int(row[:seen+1].argmax())
        edges.append(edge)
        seen += int(edge==seen)
    assert seen==5
    return bytes(edges+[sum(1<<i for i,v in enumerate(p[50:]) if v>=.5)])


def build(data,arm,net):
    if arm=='C':
        return features(data,True)
    x,design = features(data)
    if arm=='Q':
        return decode(x)
    w,v,b,c = net
    logits = np.maximum(x@w+b,0)@v+c
    if arm=='D':
        return decode(expit(logits))
    score = np.r_[-np.logaddexp(0.,-logits[:50]),logits[50:]]
    return bytes(data[2][(design@score).argmax(),1:])


def main(root):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    meta = dict(cpu=m.cpu_model_name(),affinity=cpu,python=sys.version,sklearn=sklearn.__version__,
                numpy=np.__version__,revision=subprocess.getoutput('git rev-parse HEAD'),fits=[])
    tick = clock()
    train = [r for n in (385,388,389,390,392) for r in read(n)]
    meta['read_ns'] = clock()-tick
    test = list(read(395))
    assert len(train)==1920 and len(test)==384
    assert len({t[1][:10] for t in train+test})==2304
    tick = clock()
    X = np.stack([features(t)[0] for t in train])
    Y = slots(np.frombuffer(b''.join(t[1] for t in train),np.uint8).reshape(-1,11)).astype(int)
    meta['prep_ns'] = clock()-tick
    with gzip.open(root/'tasks.jsonl.gz','xt') as out:
        for seed in (39601,39602,39603):
            tick = clock()
            model = MLPClassifier((64,),random_state=seed,max_iter=40,batch_size=64,tol=0,
                                  n_iter_no_change=41).fit(X,Y)
            net = (*model.coefs_,*model.intercepts_)
            meta['fits'].append(dict(seed=seed,fit_ns=clock()-tick,loss=model.loss_curve_,
                                     bytes=sum(a.nbytes for a in net)))
            np.savez(root/f'{seed}.npz',*net)
            rng = random.Random(seed)
            for data in test:
                test_words = words(data[0],981000000)
                row = dict(seed=seed,key=data[0],runs=[])
                for rep in range(3):
                    for a in rng.sample('CQAD',4):
                        start = clock()
                        t = build(data,a,net)
                        assert len(t)==11 and max(t[:10])<5 and t[10]<32
                        built = clock()
                        labels = bytes(m.accepts(t[:10],t[10],x) for x in test_words)
                        end = clock()
                        row['runs'].append(dict(arm=a,rep=rep,model=t.hex(),labels=labels.hex(),
                                                build_ns=built-start,execute_ns=end-built))
                print(json.dumps(row,separators=(',',':')),file=out)
            (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    lib = ct.CDLL(sys.argv[2])
    lib.losses.argtypes = [ct.c_void_p]*4
    lib.losses.restype = None
    main(Path(sys.argv[1]))
