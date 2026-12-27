"""Cross fixed histories at each edge. Only blank runs a new trajectory."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import numpy as np
import sklearn
from r327 import encode, fit, forward, m, words

source = Path('results/r327_retry')


def refit(seed):
    with np.load(source/f'{seed}.npz') as f:
        x = np.pad(f['x'],((0,0),(0,50)))
        y = np.eye(5,dtype=np.uint8)[f['edges']]
    heads,records = [],[]
    for j in range(10):
        head,elapsed,loss = fit(x,y[:,j],seed*100+j)
        heads.append(head)
        records.append(dict(ns=elapsed,loss=loss))
        x[:,511+5*j:516+5*j] = y[:,j]
    return heads,records


def choose(p,prefix):
    j = len(prefix)
    seen = len({0,*prefix})
    need = min(5,max((j+1)//2+1,5-(9-j)))
    return seen if seen<need else int(np.argmax(p[:seen+1]))


def blank(trace,heads,mask):
    x = np.pad(encode(trace),(0,50))
    scores = [forward(x,h).tolist() for h in heads]
    edges = []
    for p in scores:
        edges.append(choose(p,edges))
    return scores,bytes(edges+[mask])


def task(r,heads):
    key = r['key']
    generated = bytes.fromhex(r['P']['model'])
    scores,t = blank(r['trace'],heads,generated[10])
    model = t[:10],t[10]
    labels = bytes(m.accepts(*model,w) for w in words(key,900000000))
    gold = r['gold']
    out = dict(key=key,blank=t.hex(),scores=scores,labels=labels.hex(),
               exact=bool(m.equivalent(model,gold)))
    history = dict(G=list(generated[:10]),T=gold[0])
    for a,edges in history.items():
        x = np.pad(encode(r['trace']),(0,50))
        probs = []
        for j,h in enumerate(heads):
            probs.append(forward(x,h).tolist())
            x[511+5*j+edges[j]] = 1
        out[a] = probs
        for b,prefix in history.items():
            out[a+b] = [choose(p,prefix[:j]) for j,p in enumerate(probs)]
    assert out['GG']==history['G'] and out['TT']==r['O']
    return out


def main(root):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    meta = dict(cpu=m.cpu_model_name(),affinity=cpu,python=sys.version,numpy=np.__version__,
                sklearn=sklearn.__version__,revision=subprocess.getoutput('git rev-parse HEAD'),fits=[])
    with (source/'tasks.jsonl').open() as f,(root/'tasks.jsonl').open('x') as dst:
        for i,r in enumerate(map(json.loads,f)):
            if i%448==0:
                heads,records = refit(32701+i//448)
                meta['fits'].append(records)
            print(json.dumps(task(r,heads)),file=dst)
            assert time.process_time()<180
    assert i==1343
    meta['cpu_s'] = time.process_time()
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]))
