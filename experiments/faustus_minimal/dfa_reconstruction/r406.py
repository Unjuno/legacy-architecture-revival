"""Choose the last slot without observing any final-batch reply."""
import ctypes as ct
import json
import os
from pathlib import Path
import random
import subprocess
import sys
from time import perf_counter_ns as clock
import numpy as np
import r403
from r402 import answer, load


def screen(bank, observed, w):
    t = bank.reshape(1024,12)[:,1:]
    states = np.zeros((511,1024),np.uint8)
    idx = np.arange(1024)
    for i in range(255):
        states[2*i+1] = t[idx,2*states[i]]
        states[2*i+2] = t[idx,2*states[i]+1]
    votes = (t[:,10]>>states)&1
    loss = sum(w[(q+1).bit_length()-1]*(votes[q]!=y) for q,y in observed)
    return votes,loss


def select(votes,loss,planned,key,arm,width):
    if arm=='B':
        return planned[-1]
    keep = loss<=loss.min()+(0 if arm=='M' else width)
    v = votes[:,keep]
    group = np.zeros(v.shape[1],np.int32)
    if arm!='U':
        for q in planned[42:47]:
            group = 2*group+v[q]
    score = np.zeros(511,np.int64)
    for g in np.unique(group):
        block = v[:,group==g]
        yes = block.sum(axis=1,dtype=np.int64)
        score += yes*(block.shape[1]-yes)
    score *= np.where(np.arange(511)<127,98,82)**2
    score[planned[:47]] = -1
    if score.max()==0:
        return planned[-1]
    if arm=='R':
        return random.Random(key+405000000).choice(np.flatnonzero(score>=0).tolist())
    return int(score.argmax())


def trial(row):
    key = row['key']
    trace = next(z['trace'] for z in row['runs'] if z['arm']=='H')
    w = np.array(row['w'],np.int32)
    bank = np.frombuffer(bytes.fromhex(row['pool']),np.uint8)
    start = clock()
    votes,losses = screen(bank,trace[:42],w)
    ns = clock()-start
    planned = [q for q,_ in trace]
    data = dict(key=key,losses=losses.tolist(),screen_ns=ns)
    for arm in random.Random(key).sample('BTUMR',5):
        start = clock()
        q = select(votes,losses,planned,key,arm,w.max())
        data[arm] = dict(q=q,choice_ns=clock()-start)
    gold = bytes(row['gold'][0]+[row['gold'][1]])
    rng = random.Random(key)
    u = [rng.random() for _ in range(48)][-1]
    for arm in random.Random(key+1).sample('BTUMR',5):
        z = data[arm]
        y = answer(gold,z['q'],u)
        models,loss,elapsed = r403.solve(trace[:47]+[[z['q'],y]],w,bank)
        z.update(y=y,model=models[0].hex(),loss=loss,solve_ns=elapsed)
    return data


if __name__=='__main__':
    root = Path(sys.argv[1])
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    r403.lib = ct.CDLL(sys.argv[2])
    r403.lib.solve403.argtypes = [ct.c_int]+[ct.c_void_p]*4+[ct.c_int,ct.c_void_p]
    meta = dict(cpu=subprocess.getoutput("grep -m1 'model name' /proc/cpuinfo"),
                affinity=cpu,python=sys.version,numpy=np.__version__,
                gcc=subprocess.getoutput('g++ -dumpfullversion'),
                revision=subprocess.getoutput('git rev-parse HEAD'))
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    with (root/'tasks.jsonl').open('x') as out:
        for row in load(404):
            print(json.dumps(trial(row)),file=out)
