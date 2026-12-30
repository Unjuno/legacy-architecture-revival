"""Reuse the R488 search with exact integer R490 prices."""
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
from r489 import D,edges,base,patterns,stats,I
from r485 import votes


FOUR = sys.argv[3:]==["four"]
SCALE = 5000 if FOUR or sys.argv[3:]==["fine"] else 100

def optimize(k,prices,laws,with_margin=False):
    size = 1<<(10-k)
    queries = {b:x for b,x in base.items() if len(b)<10-k}
    actions = []
    pair = np.zeros(1024,dtype=np.int64)
    for p,law in zip(prices[1:],laws):
        pair[0] += 29*p
        np.add.at(pair,edges[np.arange(11),law],p)
    penalty = prices[0]*I+pair*(D//40)
    stream = [*np.array(list(map(votes,patterns))).ravel(),
              *(patterns.index(tuple(base[bin(i)[3:]])) for i in range(1,512)),
              *np.column_stack([SCALE*I+100*penalty,penalty]).ravel()]
    proc = subprocess.run([sys.argv[2],str(k)],input=' '.join(map(str,stream)),
                          text=True,capture_output=True,check=True)
    outcomes = np.zeros((size,2,1024),dtype=np.int64)
    values = []
    for line in proc.stdout.splitlines():
        depth,i,value,*plan = map(int,line.split())
        assert depth==k and i==len(values)
        values.append(value)
        nodes = iter(plan)
        def emit(key):
            v = next(nodes)
            if len(key)<10:
                queries[key] = patterns[v]
                emit(key+'0')
                emit(key+'1')
            else:
                actions.append(v)
                if v>=0:
                    m = sum((votes(queries[key[:j]])!=int(y)).astype(int)<<j for j,y in enumerate(key))
                    np.add.at(outcomes[i,1],m,1)
                    outcomes[i,0,m[v]] += 1
                    outcomes[i,1,m[v]] -= 1
        emit(format(i,f'0{10-k}b'))
        assert not list(nodes)
    assert len(values)==size
    margin = outcomes[:,0]-99*outcomes[:,1]
    coeff = np.column_stack([outcomes[:,0]@I,margin@I]+[
        (29*margin[:,0]+margin[:,edges[np.arange(11),law]].sum(axis=1))*(D//40)
        for law in laws])
    assert (coeff@np.array([SCALE]+prices,dtype=object)).tolist()==values
    result = sum(values),dict(queries=queries,actions=actions),outcomes.sum(axis=0),coeff
    return (*result,margin) if with_margin else result

def run(root):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    start = clock()
    src = Path('results/r492' if FOUR else 'results/r490')
    size = 64 if FOUR else 128
    factor = 1 if FOUR else SCALE//100
    laws = json.loads((src/'laws.json').read_text())
    prices = [x*factor for x in json.loads((src/'winner.json').read_text())["prices"]]
    prices += [0]*(1+len(laws)-len(prices))
    assert optimize(3 if FOUR else 2,prices,laws)[0]==json.loads((src/"winner.json").read_text())["score"]*factor
    cuts,limits,log,seen = [],[],[],set()
    n = len(prices)
    best = 10**20
    for _ in range(48):
        if tuple(prices) in seen:
            break
        seen.add(tuple(prices))
        assert min(prices)>=0 and sum(prices)<=SCALE
        score,policy,outcomes,coeff = optimize(4 if FOUR else 3,prices,laws)
        assert int((coeff@np.array([SCALE]+prices,dtype=object)).sum())==score
        c,_,_,worst = stats(outcomes)
        item = dict(scale=SCALE,score=score,prices=prices,upper=score/(48*SCALE*D),worst=worst,correct=c/(48*D))
        log.append(item)
        print(len(log),item['upper'],flush=True)
        if score<best:
            best = score
            winner = dict(item,policy=policy,iteration=len(log))
        if 5*score<3*48*SCALE*D:
            break
        a = coeff/D
        cuts.append(hstack([csr_matrix(a[:,1:]),-eye(size)]))
        limits.append(-a[:,0])
        lp = linprog(np.r_[np.zeros(n),np.ones(size)],
                     A_ub=vstack(cuts+[csr_matrix(np.r_[np.ones(n),np.zeros(size)][None,:])]),
                     b_ub=np.concatenate(limits+[[1.]]),method='highs')
        assert lp.success
        prices = np.floor(lp.x[:n]*SCALE+1e-8).astype(int).tolist()
    meta = dict(ns=clock()-start,revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
                numpy=np.__version__,scipy=scipy.__version__,cpu=list(os.sched_getaffinity(0)),
                hw=subprocess.getoutput("grep -m1 'model name' /proc/cpuinfo"),
                MHz=subprocess.getoutput("grep -m1 MHz /proc/cpuinfo"))
    for name,data in dict(meta=meta,log=log,laws=laws,winner=winner).items():
        (root/f'{name}.json').write_text(json.dumps(data)+'\n')


if __name__=='__main__':
    run(Path(sys.argv[1]))
