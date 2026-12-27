"""Reconstruct calibration from sufficient statistics, then check each path."""
import gzip
import json
import math
from multiprocessing import Pool
from pathlib import Path
import sys
import numpy as np
from test_r350 import verify

rates = dict(H=[.01]*7+[.09]*2,V=[.09]*7+[.01]*2,U=[.05]*9)


def compile_p(prob):
    clipped = [min(.4,max(.002,p)) for p in prob]
    return [round(1000*math.log((1-p)/p)) for p in clipped]


def check_fit(fit,key,c,n):
    flips = np.random.default_rng(key+352000000).random((n,9))<rates[c]
    counts = flips.sum(0).tolist()
    assert counts==fit['counts']
    assert compile_p([(v+1)/(n+2) for v in counts])==fit['weights']

    def p(train,k):
        def rate(x):
            return (1+np.count_nonzero(x))/(2+x.size)
        return [rate(train[:,:k])]*k+[rate(train[:,k:])]*(9-k)

    def loss(train,test,k):
        prob = p(train,k)
        return round(math.fsum(v*(1-u)**2+(len(test)-v)*u**2
                               for u,v in zip(prob,test.sum(0))),12)

    def best(train):
        return min(range(1,9),key=lambda k:loss(train,train,k))

    train,test = flips[:n//2],flips[n//2:]
    k,cut = best(flips),best(train)
    assert k==fit['k'] and cut==fit['cut']
    assert compile_p(p(flips,k))==fit['pooled']
    losses = [loss(train,test,j) for j in (0,cut)]
    assert np.allclose(losses,fit['losses'],rtol=0,atol=2e-12)
    assert (losses[1]<losses[0])==fit['use']


def check(args):
    i,line,fits = args
    row = json.loads(line)
    key = (35201+i//256)*10000+i%256
    assert len(row)==6
    for c in rates:
        for n in (16,64):
            name = c+str(n)
            fit = fits[name]
            if i%16==0:
                check_fit(fit,key,c,n)
            r = row[name]
            assert r['key']==key and r['gold']==row['H64']['gold']
            assert r['pool']==row[c+'64']['pool']
            assert r['L']['trace']==row[c+'64']['L']['trace']
            verify(r,dict(C=fit['weights'],P=fit['pooled']),'LCP',rates[c])
    return tuple(row['H64']['gold'][0])


if __name__=='__main__':
    root = Path(sys.argv[1])
    fits = json.loads((root/'meta.json').read_text())['fits']
    assert len(fits)==48
    with gzip.open('results/r351/tasks.jsonl.gz','rt') as f:
        seen = {tuple(r['H']['gold'][0]) for r in map(json.loads,f)}
    with gzip.open(root/'tasks.jsonl.gz','rt') as f,Pool(3) as workers:
        tasks = ((i,line,fits[i//16]) for i,line in enumerate(f))
        for i,t in enumerate(workers.imap(check,tasks)):
            assert t not in seen
            seen.add(t)
    assert i==767
    print('Verified 288 calibrations, 13824 policies and products, 1769472 predictions')
