"""Optimize the last comparison under fixed R481 prefixes."""
import itertools as it
import json
import os
from pathlib import Path
import subprocess
import sys
from time import perf_counter_ns as now

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.faustus_minimal.priority_policy import ORDERS,compile_policy

patterns = list(it.product((-1,0,1),repeat=3))[:13]
prices = list(it.product((0,1,2,4),(1,2,4,8)))


def votes(x):
    return np.array([int(tuple(x[k]*s for k,s in zip(p,d))>(0,0,0)) for p,d in ORDERS])


def weights(base):
    prefix = []
    for i in range(512):
        b = format(i,'09b')
        prefix.append(sum(votes(base['queries'][b[:j]])!=int(b[j]) for j in range(9)))
    mismatch = np.array(prefix)[:,None,None,:]+(
        np.array(list(map(votes,patterns)))[None,:,None,:]!=np.arange(2)[None,None,:,None])
    return 19**(10-mismatch),np.where(mismatch==0,145,(mismatch<=2).astype(int))


def export(base,indices,actions):
    questions = dict(base['queries'])
    for i,j in enumerate(indices):
        questions[format(i,'09b')] = patterns[j]
    result = dict(queries=questions,actions=actions.ravel().tolist())
    compile_policy(result,depth=10)
    return result


def solve(base):
    iid,pair = weights(base)
    yield 'ignore',export(base,np.zeros(512,int),np.repeat(base['actions'],2))
    indices = np.zeros(512,int)
    actions = np.full((512,2),-1)
    for i,a in enumerate(base['actions']):
        if a<0:
            continue
        options = []
        for j,x in enumerate(patterns):
            y = votes(x)[a]
            assert iid[i,j,y,a]==19**10
            options.append((pair[i,j,y].sum(),iid[i,j,y].sum(),j,y))
        _,_,j,y = min(options)
        indices[i] = j
        actions[i,y] = a
    yield 'confirm',export(base,indices,actions)
    for l,m in prices:
        score = ((1+100*l)*iid-99*l*iid.sum(axis=-1,keepdims=True)
                 +m*(20**10//4000)*(100*pair-99*pair.sum(axis=-1,keepdims=True)))
        best = score.max(axis=-1)
        q = np.maximum(0,best).sum(axis=-1).argmax(axis=-1)
        selected = score[np.arange(len(q)),q]
        a = np.where(selected.max(axis=-1)>0,selected.argmax(axis=-1),-1)
        yield f'l{l}m{m}',export(base,q,a)


if __name__=='__main__':
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    root = Path(sys.argv[1])
    root.mkdir()
    base = json.loads(Path('results/r481/policy.json').read_text())
    start = now()
    tables = dict(solve(base))
    elapsed = now()-start
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
                numpy=np.__version__,build_ns=elapsed,cpu=list(os.sched_getaffinity(0)),
                hw=subprocess.getoutput("grep -m1 'model name' /proc/cpuinfo"),
                MHz=subprocess.getoutput("grep -m1 MHz /proc/cpuinfo"))
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    for k,p in tables.items():
        (root/f'{k}.json').write_text(json.dumps(p)+'\n')
