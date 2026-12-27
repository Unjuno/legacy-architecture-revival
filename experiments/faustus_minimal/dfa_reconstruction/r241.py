"""Freeze loss-only rankings before counterfactual acquisition."""
import ctypes as ct
import json
from pathlib import Path
import random
import resource
import sys

import numpy as np
import sklearn
from sklearn.ensemble import ExtraTreesRegressor
from r240 import callback, clock, evaluate, library, m, query, scan


def read(run):
    with open(f'results/{run}/runs.jsonl') as f:
        return list(map(json.loads,f))


def features(errors):
    x = np.array(errors)
    assert x.shape == (768,16)
    gap = x-x[:, :1]
    return np.column_stack([x,gap,*[(gap<=i).sum(1) for i in range(3)]])


def rank(train,errors):
    start = clock()
    model = ExtraTreesRegressor(n_estimators=128,min_samples_leaf=16,random_state=24100,n_jobs=1)
    model.fit(features([r['B']['errors'] for r in train]),[r['A']['C']-r['B']['C'] for r in train])
    trained = clock()
    x = features(errors)
    scores = model.predict(x)
    predicted = clock()
    simple = 1-1/(19.**(-x[:,16:32])).sum(1)
    return scores,simple,dict(fit_ns=trained-start,predict_ns=predicted-trained,simple_ns=clock()-predicted)


def study(root,path):
    rows = read('r240')
    train = read('r239')
    assert not {r['key'] for r in train}.intersection(r['key'] for r in rows)
    scores,simple,meta = rank(train,[r['B']['errors'] for r in rows])
    root.mkdir()
    with (root/'allocations.jsonl').open('x') as f:
        for i in range(0,768,256):
            block = rows[i:i+256]
            n = sum(r['gate'] for r in block)
            ranks = [(-s[i:i+256]).argsort(kind='stable').argsort() for s in (scores,simple)]
            for j,r in enumerate(block):
                print(json.dumps(dict(key=r['key'],learned=scores[i+j],simple=simple[i+j],
                                      selected=[bool(v[j]<n) for v in ranks])),file=f)
    lib = library(str(path/'lib.so'))
    lib.extend240.argtypes = [ct.c_int,ct.c_void_p,callback]+[ct.c_void_p]*3
    vote = ct.CDLL(str(path/'vote.so')).vote188
    vote.argtypes = [ct.c_int,ct.c_char_p,ct.c_char_p,ct.c_void_p]
    with (root/'runs.jsonl').open('x') as f:
        for r in rows:
            key,gold = r['key'],r['gold']
            pool = scan(lib,r['trace'])
            rng = random.Random(key)
            noise = [int(rng.random()<.05) for _ in range(48)]

            def answer(q,j):
                return m.accepts(*gold,m.WORDS[q])^noise[40+j]

            loss,b = query(lib,'B',key,pool,answer)
            assert b['trace']==r['B']['trace']
            pool[:,0] = loss
            updated,log = query(lib,'A',key,pool,lambda q,j:answer(q,j+4))
            raw = bytes(random.Random(key+500000000).choices(b'ab',k=4480))
            truth = np.array([m.accepts(*gold,raw[j:j+70].decode()) for j in range(0,4480,70)])
            evaluate(key,pool,updated,log,vote,raw,truth,gold)
            if r['gate']:
                for field,v in log.items():
                    if field!='samples' and not field.endswith('_ns'):
                        assert v==r['A'][field]
            print(json.dumps(dict(key=key,A=log)),file=f)
            assert resource.getrusage(resource.RUSAGE_SELF).ru_utime<360
    meta.update(cpu=m.cpu_model_name(),python=sys.version,numpy=np.__version__,sklearn=sklearn.__version__,
                peak_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    study(Path(sys.argv[1]),Path(sys.argv[2]).resolve())
