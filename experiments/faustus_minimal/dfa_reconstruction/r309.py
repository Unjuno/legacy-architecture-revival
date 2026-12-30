"""Local transition repair using only the observed transcript."""
import itertools
import json
import os
from pathlib import Path
import subprocess
import sys
import time

import numpy as np
from r181 import draw
from r298 import m, words


def neighbors(t):
    rows = [t]
    for j,x in enumerate(t):
        for y in range(5):
            if y!=x:
                rows.append(t[:j]+bytes([y])+t[j+1:])
    return np.frombuffer(b''.join(rows),np.uint8).reshape(41,10)


def solve(start,trace):
    q,y = np.array(trace).T
    idx = np.arange(41)[:,None]
    t = start
    path = []
    for step in range(8):
        tables = neighbors(t)
        h = np.zeros((41,48),np.uint8)
        for j in range(8):
            bits = np.array([int(m.WORDS[i][j]=='b') if j<len(m.WORDS[i]) else -1 for i in q])
            h = np.where(bits<0,h,tables[idx,2*h+bits])
        balance = (h[:,:,None]==np.arange(5)).transpose(0,2,1) @ (2*y-1)
        masks = (balance>0) @ (1<<np.arange(5))
        loss = y.sum()-np.maximum(balance,0).sum(1)
        best = int(loss.argmin())
        if step==0:
            initial = start+bytes([masks[0]])
            first = loss.tolist()
        t = bytes(tables[best])
        path.append(dict(move=best,loss=int(loss[best]),model=(t+bytes([masks[best]])).hex()))
    return dict(initial=initial.hex(),first=first,path=path)


def evaluate(result,gold,test,truth):
    edges,mask = gold
    variants = []
    for perm in itertools.permutations(range(1,5)):
        p = (0,)+perm
        variants.append([p[edges[2*p.index(i)+j]] for i in range(5) for j in range(2)])
    initial = bytes.fromhex(result['initial'])
    dist = (neighbors(initial[:10])[:,None,:]!=np.array(variants)).sum(2).min(1)
    result['distance'] = dist.tolist()
    result['canonical'] = sum(x!=y for x,y in zip(initial,edges))
    for name,raw in [('before',initial),('after',bytes.fromhex(result['path'][-1]['model']))]:
        model = raw[:10],raw[-1]
        labels = bytes(m.accepts(*model,w) for w in test)
        result[name] = dict(correct=sum(x==y for x,y in zip(labels,truth)),labels=labels.hex(),
                            exact=bool(m.equivalent(model,gold)))


def main(root):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    with open('results/r300/tasks.jsonl') as f, open('results/r308/tasks.jsonl') as g, (root/'tasks.jsonl').open('x') as out:
        for i,(s,r) in enumerate(zip(map(json.loads,f),map(json.loads,g),strict=True)):
            if i%128==0:
                path = Path(f'results/r307/{30001+i//128}P.jsonl')
                group = list(map(json.loads,path.read_text().splitlines()))
            src = group[i%128]
            key = r['key']
            assert key==s['key']==src['key']
            trace = s['trace']+[[step['q'],step['y']] for step in src['steps']]
            rng = np.random.default_rng(key+309000000)
            starts = dict(G=bytes.fromhex(r['P']['D']['model'])[:10],
                          B=bytes(draw(np.ones(55),rng.random((1,15)))[0,:10]))
            results = {a:solve(t,trace) for a,t in starts.items()}
            test = words(key,900000000)
            truth = bytes(m.accepts(*s['gold'],w) for w in test)
            for result in results.values():
                evaluate(result,s['gold'],test,truth)
            print(json.dumps(dict(key=key,**results)),file=out)
            assert time.process_time()<180
    meta = dict(cpu=m.cpu_model_name(),affinity=cpu,python=sys.version,numpy=np.__version__,
                revision=subprocess.getoutput('git rev-parse HEAD'),cpu_s=time.process_time())
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]))
