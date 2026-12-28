"""Exchange local policy cuts while sharing one price vector across prefixes."""
import json
import os
from pathlib import Path
import subprocess
import sys
from time import perf_counter_ns as clock
import numpy as np
import scipy
from scipy.optimize import linprog
from scipy.sparse import csr_matrix,eye,hstack,vstack
from r489 import D,edges,histories,optimize,patterns,stats


def local(masks,policy,laws):
    hits = np.zeros((256,1024),dtype=np.int64)
    margin = np.zeros_like(hits)
    for i in range(256):
        b = format(i,'08b')
        q = patterns.index(policy['queries'][b])
        for y in range(2):
            r = patterns.index(policy['queries'][b+str(y)])
            for z in range(2):
                a = policy['actions'][4*i+2*y+z]
                if a>=0:
                    ms = masks[i,q,y,r,z]
                    hits[i,ms[a]] += 1
                    np.add.at(margin[i],ms,-99)
                    margin[i,ms[a]] += 100
    prior = np.array([19**(10-m.bit_count()) for m in range(1024)])
    return np.column_stack([hits@prior,margin@prior]+[
        (29*margin[:,0]+margin[:,edges[np.arange(11),law]].sum(axis=1))*(D//40)
        for law in laws])


def run(root):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    start = clock()
    src = Path('results/r489')
    laws = json.loads((src/'laws.json').read_text())
    prices = json.loads((src/'winner.json').read_text())['prices']
    prices += [0]*(1+len(laws)-len(prices))
    masks = histories()
    cuts,limits,log,seen = [],[],[],set()
    n = len(prices)
    best = 10**20
    for _ in range(48):
        if tuple(prices) in seen:
            break
        seen.add(tuple(prices))
        assert min(prices)>=0 and sum(prices)<=100
        score,policy,outcomes = optimize(masks,prices,laws)
        coeff = local(masks,policy,laws)
        assert int((coeff@np.array([100]+prices)).sum())==score
        c,_,_,worst = stats(outcomes)
        item = dict(score=score,prices=prices,upper=score/(4800*D),worst=worst,correct=c/(48*D))
        log.append(item)
        print(len(log),item['upper'],flush=True)
        if score<best:
            best = score
            winner = dict(item,policy=policy,iteration=len(log))
        if 5*score<3*4800*D:
            break
        a = coeff/D
        cuts.append(hstack([csr_matrix(a[:,1:]),-eye(256)]))
        limits.append(-a[:,0])
        lp = linprog(np.r_[np.zeros(n),np.ones(256)],
                     A_ub=vstack(cuts+[csr_matrix(np.r_[np.ones(n),np.zeros(256)][None,:])]),
                     b_ub=np.concatenate(limits+[[1.]]),method='highs')
        assert lp.success
        prices = np.floor(lp.x[:n]*100+1e-8).astype(int).tolist()
    meta = dict(ns=clock()-start,revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
                numpy=np.__version__,scipy=scipy.__version__,cpu=list(os.sched_getaffinity(0)),
                hw=subprocess.getoutput("grep -m1 'model name' /proc/cpuinfo"),
                MHz=subprocess.getoutput("grep -m1 MHz /proc/cpuinfo"))
    for name,data in dict(meta=meta,log=log,laws=laws,winner=winner).items():
        (root/f'{name}.json').write_text(json.dumps(data)+'\n')


if __name__=='__main__':
    run(Path(sys.argv[1]))
