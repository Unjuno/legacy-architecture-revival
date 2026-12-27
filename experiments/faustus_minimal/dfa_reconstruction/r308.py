"""Replay frozen observation sets with independent structural interventions."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time

import numpy as np
import scipy
from r181 import draw
from r298 import encode, expit, m, words


def refit(edges,trace,tie):
    balance = [0]*5
    for q,y in trace:
        state = 0
        for ch in m.WORDS[q]:
            state = edges[2*state+(ch=='b')]
        balance[state] += 2*y-1
    return edges+bytes([sum(1<<j for j,v in enumerate(balance)
                            if v>0 or (v==0 and (tie>>j)&1))])


def decode(trace,weights,bank):
    w,v,b,c = weights
    p = expit(np.maximum(encode(trace)@w+b,0)@v+c)
    direct = bytes(draw(p,None)[0])
    def loss(t):
        return sum(m.accepts(t[:10],t[10],m.WORDS[q])!=y for q,y in trace)
    return dict(D=direct,S=min(bank,key=loss),F=refit(direct[:10],trace,direct[10]))


def replay(r,src,weights):
    key = r['key']
    bank = list(map(bytes,np.frombuffer(bytes.fromhex(r['body']),np.uint8).reshape(-1,11)))
    trace = r['trace']+[[s['q'],s['y']] for s in src['steps']]
    assert src['key']==key and len(set(q for q,y in trace))==48
    models = decode(trace,weights,bank)
    edges,mask = r['gold']
    direct = models['D']
    models.update(M=direct[:10]+bytes([mask]),T=bytes(edges)+direct[-1:],
                  U=refit(bytes(edges),trace,0))
    test = words(key,900000000)
    truth = [m.accepts(edges,mask,x) for x in test]
    out = {}
    for a,t in models.items():
        assert len(t)==11 and max(t[:10])<5 and t[10]<32
        labels = bytes(m.accepts(t[:10],t[10],x) for x in test)
        out[a] = dict(model=t.hex(),labels=labels.hex(),
                      correct=sum(x==y for x,y in zip(labels,truth)),
                      exact=bool(m.equivalent((t[:10],t[10]),r['gold'])))
    return out


def main(root):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    meta = dict(cpu=m.cpu_model_name(),affinity=cpu,python=sys.version,numpy=np.__version__,
                scipy=scipy.__version__,revision=subprocess.getoutput('git rev-parse HEAD'))
    with open('results/r300/tasks.jsonl') as f, (root/'tasks.jsonl').open('x') as dst:
        for i,r in enumerate(map(json.loads,f)):
            if i%128==0:
                block = 30001+i//128
                with np.load(f'results/r181/{block-11900}.npz') as z:
                    weights = tuple(z[f'arr_{j}'] for j in range(4))
                sources = {a:list(map(json.loads,Path(f'results/r307/{block}{a}.jsonl').read_text().splitlines()))
                           for a in 'PD'}
            data = {a:replay(r,rows[i%128],weights) for a,rows in sources.items()}
            print(json.dumps(dict(key=r['key'],**data)),file=dst)
            assert time.process_time()<180
    meta['cpu_s'] = time.process_time()
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]))
