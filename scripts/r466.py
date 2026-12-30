"""R466 ordered threshold decisions. Rates in %, costs in probe equivalents."""
import json
import os
from pathlib import Path
import subprocess
import sys
from time import perf_counter_ns as clock

import numpy as np
import sklearn
from sklearn.tree import DecisionTreeClassifier

N = 4096
WIDTH = np.arange(1,17)


def survival(x, sort):
    a,b = x[:,:2].T/100
    swap = (a<b) & sort
    p = np.where(swap,b,a)
    q = np.where(swap,a,b)
    j = np.arange(80)
    u = np.minimum(j,np.where(swap,16,64)[:,None])
    v = j-u
    zero = (1-p[:,None])**u*(1-q[:,None])**v
    one = zero*(u*(p/(1-p))[:,None]+v*(q/(1-q))[:,None])
    zero[:,79] = 0
    return zero+one


def cost(s,w,d):
    j = np.arange(0,80,d)
    return (s[:,::d]*(np.minimum(d,80-j)+w[:,None])).sum(axis=1)


def choose(x,sort,options=None):
    s = survival(x,sort)
    w = x[:,2]/10
    if options is None:
        scores = np.column_stack([cost(s,w,d) for d in WIDTH])
        return scores.argmin(axis=1)+1
    scores = np.empty(options.shape)
    for d in WIDTH:
        ix,slot = np.where(options==d)
        scores[ix,slot] = cost(s[ix],w[ix],d)
    return options[np.arange(len(x)),scores.argmin(axis=1)]


def execute(tape,swap,width):
    assert width.dtype.kind in 'iu' and np.all((width>=1)&(width<=16))
    pos = np.zeros(len(tape),int)
    n = pos.copy()
    rounds = pos.copy()
    active = np.arange(len(tape))
    while len(active):
        take = np.minimum(width[active],80-n[active])
        i,k = np.where(np.arange(16)<take[:,None])
        row = active[i]
        col = (n[row]+k+64*swap[row])%80
        pos += np.bincount(row[tape[row,col]!=0],minlength=len(tape))
        n[active] += take
        rounds[active] += 1
        active = active[(pos[active]<2)&(n[active]-pos[active]<79)]
    return n,rounds,pos>=2


def fit(train,seed):
    labels = choose(train,True)
    return DecisionTreeClassifier(max_depth=8,random_state=seed).fit(train,labels)


def run(path):
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    path.mkdir()
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
                numpy=np.__version__,sklearn=sklearn.__version__,cpu=list(os.sched_getaffinity(0)),
                hw=subprocess.getoutput("grep -m1 'model name' /proc/cpuinfo"),
                MHz=subprocess.getoutput("grep -m1 MHz /proc/cpuinfo"))
    (path/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    log = (path/'runs.jsonl').open('x')
    for seed in range(46601,46625):
        rng = np.random.default_rng(seed)
        train = np.random.default_rng(seed+1000).uniform(1,[35,35,30],(N,3))
        builds = []
        for _ in range(3):
            start = clock()
            model = fit(train,seed)
            builds.append(clock()-start)
        for dist,high in [('uniform',35),('rare',3)]:
            x = rng.uniform(1,[high,35,30],(N,3))
            assert not np.isin(x[:,0],train[:,0]).any()
            tape = rng.random((N,80))<np.where(np.arange(80)<64,x[:,0,None],x[:,1,None])/100
            truth = tape.sum(axis=1)>=2
            w = x[:,2]/10
            widths = {}
            record = dict(seed=seed,dist=dist,fit_ns=builds,nodes=model.tree_.node_count)
            for rep in range(3):
                for arm in rng.permutation(list('OSFDHR')):
                    start = clock()
                    swap = (x[:,0]<x[:,1]) & (arm!='O')
                    if arm in 'OS':
                        d = choose(x,arm=='S')
                    elif arm=='F':
                        d = np.full(N,4)
                    elif arm=='D':
                        d = model.predict(x)
                    else:
                        if arm=='H':
                            rank = np.argsort(-model.predict_proba(x),kind='stable')[:,:4]
                            options = model.classes_[rank]
                        else:
                            options = np.random.default_rng(seed+2000).permuted(
                                np.broadcast_to(WIDTH,(N,16)),axis=1)[:,:4]
                        assert options.shape==(N,4)
                        d = choose(x,True,options)
                    n,r,y = execute(tape,swap,d)
                    assert np.array_equal(y,truth)
                    ns = clock()-start
                    assert np.array_equal(widths.setdefault(arm,d),d)
                    item = record.setdefault(arm,dict(ns=[],work=float((n+w*r).sum())))
                    item['ns'].append(ns)
            for sort in (False,True):
                s = survival(x,sort)
                if sort:
                    record['floor'] = float(s[:,:79].sum()+w.sum())
                scores = np.column_stack([cost(s,w,d) for d in WIDTH])
                for arm,d in widths.items():
                    if (arm!='O')==sort:
                        record[arm]['expected'] = float(scores[np.arange(N),d-1].sum())
            np.savez_compressed(path/f'{seed}-{dist}.npz',**widths)
            print(json.dumps(record),file=log,flush=True)
    log.close()


if __name__=='__main__':
    run(Path(sys.argv[1]))
