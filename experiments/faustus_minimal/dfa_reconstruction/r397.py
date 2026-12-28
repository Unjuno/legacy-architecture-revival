"""Matched-capacity ablation of R396 table decoder inputs."""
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
import r396 as base

ARMS = 'RMJU'


def encode(rows,i,a):
    x = np.zeros(575)
    t = rows[i]
    x[511:520] = t[4]/5000.
    if a!='M':
        q,y = t[3].T
        x[q] = 2*y-1
    if a!='R':
        x[520:] = base.features(rows[i-1 if a=='U' else i])[0]
    return x


def main(root,*,arms=ARMS,encoder=encode,prepare=None):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    meta = dict(cpu=base.m.cpu_model_name(),affinity=cpu,python=sys.version,
                sklearn=sklearn.__version__,numpy=np.__version__,
                revision=subprocess.getoutput('git rev-parse HEAD'),fits=[],prep_ns={})
    tick = clock()
    train = [t for n in (385,388,389,390,392) for t in base.read(n)]
    test = list(base.read(395))
    meta['read_ns'] = clock()-tick
    assert len(train)==1920 and len(test)==384
    assert len({t[1][:10] for t in train+test})==2304
    Y = base.slots(np.frombuffer(b''.join(t[1] for t in train),np.uint8).reshape(-1,11)).astype(int)
    if prepare:
        prepare(train,meta)
    X = {}
    for a in arms:
        tick = clock()
        X[a] = np.stack([encoder(train,i,a) for i in range(len(train))])
        meta['prep_ns'][a] = clock()-tick
    with gzip.open(root/'tasks.jsonl.gz','xt') as out:
        for seed in range(39701,39704):
            rng = random.Random(seed)
            nets = {}
            for a in rng.sample(arms,len(arms)):
                tick = clock()
                model = MLPClassifier((64,),random_state=seed,max_iter=40,batch_size=64,tol=0,
                                      n_iter_no_change=41).fit(X[a],Y)
                nets[a] = (*model.coefs_,*model.intercepts_)
                meta['fits'].append(dict(seed=seed,arm=a,fit_ns=clock()-tick,loss=model.loss_curve_,
                                         bytes=sum(t.nbytes for t in nets[a])))
                np.savez_compressed(root/f'{seed}{a}.npz',*nets[a])
            for i,t in enumerate(test):
                words = base.words(t[0],981000000)
                row = dict(seed=seed,key=t[0],runs=[])
                for rep in range(3):
                    for a in rng.sample(arms,len(arms)):
                        start = clock()
                        x = encoder(test,i,a)
                        w,v,b,c = nets[a]
                        table = base.decode(expit(np.maximum(x@w+b,0)@v+c))
                        assert len(table)==11 and max(table[:10])<5 and table[10]<32
                        built = clock()
                        labels = bytes(base.m.accepts(table[:10],table[10],s) for s in words)
                        elapsed = clock()-built
                        row['runs'].append(dict(arm=a,rep=rep,model=table.hex(),labels=labels.hex(),
                                                build_ns=built-start,execute_ns=elapsed))
                print(json.dumps(row,separators=(',',':')),file=out)
            (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    base.lib = ct.CDLL(sys.argv[2])
    base.lib.losses.argtypes = [ct.c_void_p]*4
    base.lib.losses.restype = None
    main(Path(sys.argv[1]))
