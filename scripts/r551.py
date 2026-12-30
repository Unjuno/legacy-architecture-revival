"""Bound the attainable winner score with one comparison on eight chains."""
from itertools import combinations
import json
import math
import os
from pathlib import Path
import random
import subprocess
import sys
import time
import numpy as np
from r550 import select

methods = ['first7','moment7','all28','all256','skip']


def draw(seed,trial,count=512):
    rng = random.Random(f'{seed}/{trial}')
    rows = np.array(rng.sample(range(24),24)).reshape(8,3)
    d = np.array(rng.choices([-1,1],k=24))
    group = np.array(rng.sample(range(1<<24),64))
    cid = rows.ravel().argsort()//3
    qs = [(a,b) for a,b in combinations(range(24),2) if cid[a]!=cid[b]]
    # Stable sorting repeated chain labels locates each successive field.
    gen = np.random.default_rng([seed,trial])
    labels = gen.permuted(np.broadcast_to(np.repeat(np.arange(8),3),(count,24)),axis=1)
    ranks = labels.argsort(axis=1,kind='stable')[:,rows.ravel().argsort()]
    return rows,d,group,qs,ranks


def decide(ids,answers,winners,skip):
    labels = winners[ids]
    total = np.bincount(labels,minlength=64)
    if skip:
        return [0,int(total.argmax()),int(total.argmax()),int(total.max())]
    # Each row is the forward winner histogram of one question.
    yes = np.zeros((64,answers.shape[1]),np.int32)
    np.add.at(yes,labels,answers[ids])
    no = total[:,None]-yes
    scores = yes.max(axis=0)+no.max(axis=0)
    k = scores.argmax()
    if scores[k]<=total.max():
        return [0,int(total.argmax()),int(total.argmax()),int(total.max())]
    return [int(k+1),int(yes[:,k].argmax()),int(no[:,k].argmax()),int(scores[k])]


def case(seed,trial):
    rows,d,group,qs,ranks = draw(seed,trial)
    assert np.all(np.diff(ranks[:,rows],axis=2)>0)
    i,j = np.array(qs).T
    answers = ranks[:,i]<ranks[:,j]
    bits = ((group[:,None]>>np.arange(24))&1)*d
    winners = (bits@(1<<(23-ranks.T))).argmax(axis=0)
    first = list(map(tuple,ranks[:28].argsort(axis=1).tolist()))
    chosen = select(sorted(set(first)),qs)
    keep = [first.index(o) for o in chosen]
    result = {}
    for name,ids in zip(methods,[list(range(7)),keep,list(range(28)),list(range(256)),list(range(256))]):
        q,a,b,hits = decide(ids,answers,winners,name=='skip')
        prediction = np.where(answers[256:,q-1],a,b) if q else a
        result[name] = [q,a,b,hits,int(np.sum(prediction==winners[256:]))]
    return dict(seed=seed,trial=trial,keep=keep,actions=result)


def interval(x,scale=1,tails=4):
    log = math.log(40*tails)
    radius = math.sqrt(2*x.var(ddof=1)*log/len(x))+scale*7*log/(3*(len(x)-1))
    return [x.mean()-radius,x.mean(),x.mean()+radius]


def report(rows):
    assert len(rows)==1024
    values = {m:np.array([r['actions'][m][4] for r in rows])/256 for m in methods}
    upper = interval(np.array([r['actions']['all256'][3] for r in rows])/256)
    lower = interval(values['all256'])
    gain = interval(values['all256']-values['moment7'],2,2)
    return dict(optimistic=upper,feasible=lower,gain=gain,
                held={m:v.mean() for m,v in values.items()},
                ask={m:np.mean([r['actions'][m][0]!=0 for r in rows]) for m in methods},
                limit='PASS' if upper[2]<.5 else 'FAIL' if lower[0]>=.5 else 'UNCERTAIN',
                sampling='PASS' if gain[0]>=.02 else 'FAIL' if gain[2]<.02 else 'UNCERTAIN')


def main(root):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    start = time.perf_counter()
    rows = []
    with (root/'runs.jsonl').open('x') as f:
        for seed in range(55101,55105):
            for trial in range(256):
                rows.append(case(seed,trial))
                print(json.dumps(rows[-1]),file=f,flush=True)
    meta = dict(seconds=time.perf_counter()-start,revision=subprocess.getoutput('git rev-parse HEAD'),
                python=sys.version,numpy=np.__version__,cpu=list(os.sched_getaffinity(0)),
                hw=subprocess.getoutput('grep -m1 "model name" /proc/cpuinfo'),
                MHz=subprocess.getoutput('grep -m1 MHz /proc/cpuinfo'))
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    result = report(rows)
    (root/'report.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)


if __name__=='__main__':
    main(Path(sys.argv[1]))
