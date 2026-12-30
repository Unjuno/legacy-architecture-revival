"""Independent stable sorting and dense replay of valid-table selection."""
import gzip
import json
import random
from pathlib import Path
import sys
import numpy as np
from scipy.special import expit
from test_r350 import votes
from test_r376 import audit


def loss(y,trace):
    ids,answers = np.array(trace).T
    return np.count_nonzero(y[ids]!=answers[:,None],axis=0)


def choose(y,trace,net):
    err = loss(y,trace)
    # Input columns are in byte order, so stable ties keep that order.
    score = np.zeros(len(err))
    if net is not None:
        ids,answers = np.array(trace).T
        x = np.zeros(511,np.float32)
        x[ids] = 2*answers-1
        w,v,b,c = net
        p = expit(np.maximum(x@w+b,0)@v+c).astype(float)
        p[ids] = .5
        score = (np.where(y,p[:,None],1-p[:,None])).sum(axis=0)
    return sorted(range(len(err)),key=lambda i:(err[i],-score[i]))[:64]


def verify(root):
    length = [(q+1).bit_length()-1 for q in range(511)]
    with gzip.open(root/'tasks.jsonl.gz','rt') as f:
        for i,r in enumerate(map(json.loads,f)):
            if i%128==0:
                with np.load(f'results/r327_retry/{32701+i//128}.npz') as src:
                    train = np.column_stack([src['edges'],src['masks']]).astype(np.uint8)
                train = np.array(sorted(train,key=bytes))
                signatures = np.hstack([votes(chunk) for chunk in np.split(train,4)])
                with np.load(f'results/r339/{33901+i//128}.npz') as src:
                    net = tuple(src.values())
            pool = np.frombuffer(bytes.fromhex(r['pool']),np.uint8).reshape(1024,12)
            bank = np.array(sorted(pool[:,1:],key=bytes))
            catalog = votes(bank)
            train_ids = np.argsort(loss(signatures,r['M']['trace'][:36]),kind='stable')[:1024]
            factors = np.rint(1e6*np.tanh(np.array(r['w'])/2000)**2).astype(int)[length]
            t,b = r['gold']
            result = dict(key=r['key'])
            for a in 'CTL':
                y = signatures[:,train_ids] if a=='T' else catalog
                tables = train[train_ids] if a=='T' else bank
                trace = r[a]['trace']
                order = list(range(511))
                random.Random(r['key']+610000000).shuffle(order)
                for q,_ in trace[:36]:
                    order.remove(q)
                result[a] = []
                for n in (36,42):
                    ids = choose(y,trace[:n],net if a=='L' else None)
                    err = loss(y,trace[:n])
                    assert len(set(ids))==64
                    record = dict(ids=ids,hit=bool((tables[ids]==t+[b]).all(1).any()),
                                  best=int(err.min()),cut=int(err[ids[-1]]))
                    if a=='L':
                        plain = choose(y,trace[:n],None)
                        record['replaced'] = len(set(ids)-set(plain))
                        assert np.array_equal(err[ids],err[plain])
                    result[a].append(record)
                    z = y[:,ids]
                    groups = [np.arange(64)]
                    for q,_ in trace[n:n+6]:
                        scores = np.zeros(511,int)
                        for g in groups:
                            yes = z[:,g].sum(1,dtype=int)
                            scores += yes*(len(g)-yes)*factors
                        if not scores[order].any():
                            yes = z.sum(1,dtype=int)
                            scores = yes*(64-yes)*factors
                        assert q==max(order,key=scores.__getitem__),(i,a,n,q)
                        order.remove(q)
                        groups = [h for g in groups for bit in (0,1)
                                  if len(h:=g[z[q,g]==bit])>1]
            yield result


if __name__=='__main__':
    root = Path(sys.argv[1])
    audit(root,sys.argv[2],379)
    rows = list(verify(root))
    path = root/'selected.jsonl.gz'
    if path.exists():
        with gzip.open(path,'rt') as f:
            assert list(map(json.loads,f))==rows
    else:
        with gzip.open(path,'xt') as f:
            for r in rows:
                print(json.dumps(r,separators=(',',':')),file=f)
    print('Verified 2304 candidate sets and corresponding question choices')
