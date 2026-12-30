"""Fixed membership active versus uniform acquisition from saved R250 banks."""
import ctypes as ct
import json
from pathlib import Path
import random
import sys
import time

import numpy as np
from r245 import predictions
from r247 import costs
from r248 import pack
from r251 import clock, measure, scalar

sys.path.insert(0,'scripts')
from r251_exact import count

words = [bytes(97+int(c) for c in bin(i+1)[3:]) for i in range(511)]


def extend(key,bank,policy,answer):
    start = clock()
    tables = [bank[i:i+11] for i in range(10,len(bank),19)]
    w = [int.from_bytes(bank[i+11:i+19],'little') for i in range(10,len(bank),19)]
    assert len(tables)==16 and sum(w)==int.from_bytes(bank[2:10],'little')
    trace = []
    if policy=='active':
        masks = [[scalar(t,q) for t in tables] for q in words]
    rng = random.Random(key+920000000)
    for j in range(0 if policy=='stop' else 4):
        if policy=='active':
            total = sum(w)
            yes = [sum(v for v,b in zip(w,bits) if b) for bits in masks]
            q = max(range(511),key=lambda i:min(yes[i],total-yes[i]))
        else:
            q = rng.randrange(511)
        y = answer(q,j)
        trace.append([q,y])
        w = [v*(19 if scalar(t,words[q])==y else 1) for v,t in zip(w,tables)]
    order = [i for i in sorted(range(16),key=lambda i:-w[i]) if w[i]*19**12>=max(w)]
    w = np.array([w[i]//w[order[-1]] for i in order],np.int64)
    a = np.array([list(tables[i]) for i in order],np.uint8)
    teacher = pack(a,w)
    mid = clock()
    k = 0
    if len(teacher)>13:
        probes = random.Random(key+400000000).choices([0,1],k=256*70)
        votes = predictions(a,np.array(probes,np.uint8).reshape(256,70))
        k = int(costs(votes,w)[1].argmin())
    table = a[k].tobytes()
    end = clock()
    return dict(key=key,model=dict(j=teacher.hex(),w=table.hex(),d=a[0].tobytes().hex()),
                trace=trace,update_ns=mid-start,w_ns=end-mid)


def main(root,path):
    root.mkdir()
    fn = ct.CDLL(path).vote188
    fn.argtypes = [ct.c_int,ct.c_char_p,ct.c_char_p,ct.c_void_p]
    refs = {r['key']:r for r in map(json.loads,open('results/r251/runs.jsonl'))}
    with open('results/r250/inputs.jsonl') as f, open('results/r249/tasks/runs.jsonl') as g, (root/'runs.jsonl').open('x') as out:
        for r,t in zip(map(json.loads,f),map(json.loads,g),strict=True):
            key = r['key']
            assert key==t['key']
            bank = bytes.fromhex(r['model']['j'])
            if len(bank)==13:
                continue
            assert t['gate']
            rng = random.Random(key)
            noise = [int(rng.random()<.05) for _ in range(52)][48:]
            gold = t['gold'][0]+[t['gold'][1]]

            def answer(q,j):
                return scalar(gold,words[q])^noise[j]

            rec = dict(key=key)
            for name in random.Random(key).sample(['stop','uniform','active'],3):
                arm = extend(key,bank,name,answer)
                test = measure(fn,arm,t['gold'])
                assert test['truth']==refs[key]['truth']
                if name=='stop':
                    assert test['labels']==refs[key]['labels']
                arm.update(test)
                arm['hits'] = count(bytes.fromhex(arm['model']['w']),gold,70)
                rec[name] = arm
            print(json.dumps(rec),file=out,flush=True)
            assert time.process_time()<360


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
