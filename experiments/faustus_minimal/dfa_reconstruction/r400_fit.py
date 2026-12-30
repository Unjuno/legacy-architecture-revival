"""Fixed checkpoint refits. Do not inspect evaluation logs until training ends."""
import ctypes as ct
import gzip
import json
import os
from pathlib import Path
import subprocess
import sys
from time import perf_counter_ns as clock
import numpy as np
from sklearn.neural_network import MLPClassifier
import sklearn
from r398 import Encoder,base


def main(root):
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    meta = dict(affinity=cpu,sklearn=sklearn.__version__,fits=[],
                revision=subprocess.getoutput('git rev-parse HEAD'))
    train = [r for n in (385,388,389,390,392) for r in base.read(n)]
    enc = Encoder()
    enc.fit(train,meta)
    tick = clock()
    X = {a:np.stack([enc(train,i,a) for i in range(len(train))]) for a in 'ME'}
    Y = base.slots(np.frombuffer(b''.join(t[1] for t in train),np.uint8).reshape(-1,11)).astype(int)
    meta['train_prep_ns'] = clock()-tick
    for seed in range(39701,39704):
        for a in 'ME':
            prefix = []
            for epoch in (10,40,100):
                name = f'{seed}{a}-{epoch}'
                tick = clock()
                model = MLPClassifier((64,),random_state=seed,max_iter=epoch,
                    batch_size=64,tol=0,n_iter_no_change=101).fit(X[a],Y)
                elapsed = clock()-tick
                assert model.loss_curve_[:len(prefix)]==prefix and model.n_iter_==epoch
                prefix = model.loss_curve_
                net = (*model.coefs_,*model.intercepts_)
                if epoch==40:
                    with np.load(f'results/r398/{seed}{a}.npz') as old:
                        assert all(np.array_equal(x,y) for x,y in zip(net,old.values(),strict=True))
                with (root/f'{name}.npz').open('xb') as f:
                    np.savez_compressed(f,*net)
                meta['fits'].append(dict(name=name,arm=a,seed=seed,epoch=epoch,fit_ns=elapsed,loss=prefix))
    with gzip.open(root/'tasks.jsonl.gz') as src:
        test = []
        for row in map(json.loads,src):
            ref = next(z for z in row['runs'] if z['arm']=='H')
            test.append((row['key'],bytes(row['gold'][0]+[row['gold'][1]]),
                np.frombuffer(bytes.fromhex(row['pool']),np.uint8).reshape(1024,12),
                np.array(ref['trace'],np.int32),np.array(row['w'],np.int32)))
    assert len(train)==1920 and len(test)==384 and len({t[1][:10] for t in train+test})==2304
    tick = clock()
    Z = {a:np.stack([enc(test,i,a) for i in range(len(test))]) for a in 'ME'}
    meta['test_prep_ns'] = clock()-tick
    with gzip.open(root/'predictions.jsonl.gz','xt') as out:
        for fit in meta['fits']:
            name,a = fit['name'],fit['arm']
            with np.load(root/f'{name}.npz') as src:
                w,v,b,c = src.values()
            for split,data,features in [('train',train,X),('test',test,Z)]:
                tick = clock()
                probabilities = base.expit(np.maximum(features[a]@w+b,0)@v+c)
                tables = [base.decode(p).hex() for p in probabilities]
                fit[split+'_decode_ns'] = clock()-tick
                for t,table in zip(data,tables,strict=True):
                    print(json.dumps([name,split,t[0],table]),file=out)
    with (root/'fits.json').open('x') as f:
        print(json.dumps(meta,indent=2),file=f)


if __name__=='__main__':
    base.lib = ct.CDLL(sys.argv[2])
    base.lib.losses.argtypes = [ct.c_void_p]*4
    base.lib.losses.restype = None
    main(Path(sys.argv[1]))
