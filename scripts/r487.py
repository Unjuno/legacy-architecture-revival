"""Bound adaptive last-query value against explicit pair laws."""
import json
import os
from pathlib import Path
import subprocess
import sys
from time import perf_counter_ns as now
from fractions import Fraction
import numpy as np
from r485 import votes,patterns,export

root = Path(sys.argv[1])
root.mkdir()
os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
base = json.loads(Path('results/r481/policy.json').read_text())
perm = json.loads(Path('results/r486/summary.json').read_text())['permutation']
start = now()
prefix = []
for i in range(512):
    b = format(i,'09b')
    prefix.append(sum((votes(base['queries'][b[:j]])!=int(b[j])).astype(int)<<j for j in range(9)))
last = np.array(list(map(votes,patterns)))[None,:,None,:]!=np.arange(2)[None,None,:,None]
masks = np.array(prefix)[:,None,None,:]+512*last
iid = np.array([19**(10-i.bit_count()) for i in range(1024)])[masks]
uniform = np.array([145 if not i else int(i.bit_count()<=2) for i in range(1024)])
attack = np.zeros(1024,dtype=np.int64)
attack[0] = 29
for i,j in enumerate(perm):
    attack[((1<<i)|(1<<j))&1023] += 1
results = []
den = 20**10
best = 48*den
for name,weights in [('attack',10*attack),('mixture',5*attack+uniform)]:
    assert weights.sum()==400
    law = weights[masks]
    pair = (100*law-99*law.sum(axis=-1,keepdims=True))*(den//40000)
    for l in range(7):
        first = (1+100*l)*iid-99*l*iid.sum(axis=-1,keepdims=True)
        for m in (1,2,5,10,20,40):
            score = first+m*pair
            values = np.maximum(score.max(axis=-1),0).sum(axis=-1)
            q = values.argmax(axis=-1)
            value = int(values.max(axis=-1).sum())
            results.append(dict(law=name,l=l,m=m,value=value,upper=float(Fraction(value,48*den))))
            if value<best:
                best = value
                spec = results[-1]
                chosen = score[np.arange(512),q]
                policy = export(base,q,np.where(chosen.max(axis=-1)>0,chosen.argmax(axis=-1),-1))
meta = dict(ns=now()-start,revision=subprocess.getoutput('git rev-parse HEAD'),
            python=sys.version,numpy=np.__version__,cpu=list(os.sched_getaffinity(0)),
            hw=subprocess.getoutput("grep -m1 'model name' /proc/cpuinfo"),
            MHz=subprocess.getoutput("grep -m1 MHz /proc/cpuinfo"))
print(spec)
for k,v in dict(meta=meta,grid=results,policy=policy,best=spec).items():
    (root/f'{k}.json').write_text(json.dumps(v,indent=2)+'\n')
