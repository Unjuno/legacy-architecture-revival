"""Condition on archived R369 lengths and replay the reply channel."""
from r368 import solve, clock, m, random, encode, forward, words
import gzip
import json
import os
from pathlib import Path
import sys
import subprocess
import numpy as np


def substitute(r, net):
    tick = clock()
    order = list(range(511))
    random.Random(r['key']+610000000).shuffle(order)
    trace = []
    rng = random.Random(r['key'])
    for j,(source,_) in enumerate(r['A']['trace']):
        length = len(m.WORDS[source])
        q = source
        if j >= 36:
            options = [k for k in order if len(m.WORDS[k])==length]
            if net is None:
                q = options[0]
            else:
                p = forward(encode(trace),net).astype(float)
                q = options[int(np.argmax((p*(1-p))[options]))]
        order.remove(q)
        y = m.accepts(*r['gold'],m.WORDS[q])
        trace.append([q,y^int(rng.random()<(.09 if length>6 else .01))])
    return dict(trace=trace,supply=clock()-tick)


def main(out,exe):
    out.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    meta = dict(cpu=cpu,revision=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),runs=[])
    with gzip.open('results/r369/tasks.jsonl.gz','rt') as f:
        data = list(map(json.loads,f))
    with gzip.open(out/'tasks.jsonl.gz','xt') as dst:
        for i in range(3):
            rows = data[i*128:i*128+128]
            with np.load(f'results/r339/{33901+i}.npz') as f:
                net = tuple(f.values())
            for r in rows:
                for a in random.Random(r['key']).sample('RM',2):
                    r[a] = substitute(r,net if a=='M' else None)
            for a in random.Random(370+i).sample('RM',2):
                solve(exe,rows,a,meta)
            for r in rows:
                test = words(r['key'],969000000)
                truth = bytes(m.accepts(*r['gold'],x) for x in test)
                for a in 'RM':
                    z = r[a]
                    raw = bytes.fromhex(z['model'])
                    model = raw[:10],raw[10]
                    tick = clock()
                    labels = bytes(m.accepts(*model,x) for x in test)
                    z.update(execute=clock()-tick,labels=labels.hex(),exact=bool(m.equivalent(model,r['gold'])),
                             correct=sum(x==y for x,y in zip(labels,truth)))
                print(json.dumps({k:r[k] for k in ('gold','key','w','A','R','M')}),file=dst)
    (out/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
