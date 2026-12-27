"""Adjacent loss-tier replay. Test data only enter after selection."""
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import time
import numpy as np
from r296 import clock, m, predictions, words


def extract(raw,trace):
    start = clock()
    pool = np.frombuffer(bytes.fromhex(raw),np.uint8).reshape(1024,11)[:1020]
    delta = np.zeros((len(pool),5),np.int16)
    idx = np.arange(len(pool))
    for q,y in trace:
        h = np.zeros(len(pool),np.uint8)
        for ch in m.WORDS[q]:
            h = pool[idx,2*h+(ch=='b')]
        delta[idx,h] += 1-2*y
    masks = (np.arange(1,31)[:,None]>>np.arange(5))&1
    cost = delta@masks.T
    cost -= cost.min()
    tiers = []
    for k in (0,1):
        i,j = np.where(cost==k)
        table = pool[i].copy()
        table[:,10] = j+1
        tiers.append(table)
    body = np.vstack(tiers)
    return body,len(tiers[0]),clock()-start


def query(body,n,trace,key,mode,answer,fixed):
    start = clock()
    if mode=='D':
        body = body[:n]
    loss = (np.arange(len(body))>=n).astype(int)
    votes = predictions(body)
    available = sorted(set(range(511))-{q for q,_ in trace})
    random.Random(key+610000000).shuffle(available)
    setup = clock()-start
    steps = []
    for j in range(8):
        start = clock()
        if mode=='F':
            q = fixed[j]['q']
        else:
            gap = loss-loss.min()
            weight = (gap==0).astype(int)
            if mode=='W':
                weight = 19*weight+(gap==1)
            margin = abs(2*(weight@votes)-weight.sum())
            q = available.pop(int(margin[available].argmin()))
        asked = clock()
        y = answer(q,j)
        replied = clock()
        loss += votes[:,q]!=y
        idx = int(loss.argmin())
        t = bytes(body[idx])
        assert max(t[:10])<5 and 0<t[10]<31
        steps.append(dict(q=q,y=y,index=idx,ask=asked-start,oracle=replied-asked,
                          update=clock()-replied))
    return dict(setup=setup,steps=steps)


def task(src,old):
    key = src['key']
    assert key==old['key']
    rng = random.Random(key+620000000)
    flips = [int(rng.random()<.05) for _ in range(8)]

    def answer(q,j):
        return m.accepts(*src['gold'],m.WORDS[q])^flips[j]

    rec = dict(key=key)
    for a in rng.sample('EL',2):
        body,n,elapsed = extract(src['data'][a]['pool'],src['trace'])
        assert body[:n].tobytes().hex()==old[a]['ties']
        arm = dict(n=n,pool=body.tobytes().hex(),extract=elapsed)
        for mode in ['D']+rng.sample('FMW',3):
            arm[mode] = query(body,n,src['trace'],key,mode,answer,
                              arm['D']['steps'] if mode=='F' else None)
        rec[a] = arm
    test = words(key,900000000)
    truth = bytes.fromhex(old['truth'])
    for a in 'EL':
        pool = bytes.fromhex(rec[a]['pool'])
        for mode in 'DFMW':
            for j in (0,3,7):
                item = rec[a][mode]['steps'][j]
                k = item['index']*11
                model = pool[k:k+10],pool[k+10]
                pred = bytes(m.accepts(*model,x) for x in test)
                item.update(exact=bool(m.equivalent(model,src['gold'])),
                            correct=sum(x==y for x,y in zip(pred,truth)),labels=pred.hex())
    return rec
def main(root):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    with open('results/r294/tasks.jsonl') as a,open('results/r295/tasks.jsonl') as b, \
            (root/'tasks.jsonl').open('x') as dst:
        for i,(src,row) in enumerate(zip(map(json.loads,a),map(json.loads,b),strict=True)):
            print(json.dumps(task(src,row)),file=dst)
            assert time.process_time()<360
        assert i==383
    meta = dict(cpu=m.cpu_model_name(),affinity=cpu,python=sys.version,numpy=np.__version__,
                revision=subprocess.getoutput('git rev-parse HEAD'),cpu_s=time.process_time())
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]))
