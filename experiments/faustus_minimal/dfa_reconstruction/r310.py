"""Four starting points with independent or shared expansion."""
import itertools
import json
import os
from pathlib import Path
import subprocess
import sys
import time

import numpy as np
from r309 import draw, m, neighbors, words


def search(starts,mode,trace,rounds=8,restart=None,checkpoint=None):
    q,y = np.array(trace).T
    bits = np.array([[int(m.WORDS[i][j]=='b') if j<len(m.WORDS[i]) else -1
                      for i in q] for j in range(8)])
    idx = np.arange(164)[:,None]
    parents = starts
    expanded = [set() for _ in range(4)]
    models = set()
    best = 49
    path = []
    for step in range(rounds):
        if step==8 and restart is not None:
            parents = restart
            expanded = [set() for _ in range(4)]
        for lane,t in enumerate(parents):
            expanded[lane].add(t)
        tables = np.vstack([neighbors(t) for t in parents])
        h = np.zeros((164,48),np.uint8)
        for b in bits:
            h = np.where(b<0,h,tables[idx,2*h+b])
        balance = (h[:,:,None]==np.arange(5)).transpose(0,2,1) @ (2*y-1)
        masks = (balance>0) @ (1<<np.arange(5))
        losses = (y.sum()-np.maximum(balance,0).sum(1)).tolist()
        pool = list(map(bytes,tables))
        fitted = [t+bytes([mask]) for t,mask in zip(pool,masks)]
        models.update(fitted)
        k = int(np.argmin(losses))
        if losses[k]<best:
            best,model = losses[k],fitted[k]
        if mode=='W':
            seen = set.union(*expanded)
            moves = []
            for j in sorted(range(164),key=losses.__getitem__):
                if pool[j] not in seen:
                    moves.append(j)
                    seen.add(pool[j])
                    if len(moves)==4:
                        break
            assert len(moves)==4
        else:
            moves = [min((j for j in range(41*i,41*i+41)
                          if mode=='I' or pool[j] not in expanded[i]),key=losses.__getitem__)
                     for i in range(4)]
        parents = [pool[j] for j in moves]
        path.append(moves)
        if checkpoint is not None:
            checkpoint(step+1,model,best,len(models))
    return dict(path=path,model=model.hex(),loss=best,distinct=len(models)),models


def equivalents(edges,mask):
    variants = set()
    for perm in itertools.permutations(range(1,5)):
        p = (0,)+perm
        t = [p[edges[2*p.index(i)+j]] for i in range(5) for j in range(2)]
        variants.add(bytes(t+[sum(((mask>>i)&1)<<p[i] for i in range(5))]))
    return variants


def main(root):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    with open('results/r300/tasks.jsonl') as f, open('results/r309/tasks.jsonl') as g, (root/'tasks.jsonl').open('x') as dst:
        for i,(r,old) in enumerate(zip(map(json.loads,f),map(json.loads,g),strict=True)):
            if i%128==0:
                source = list(map(json.loads,Path(f'results/r307/{30001+i//128}P.jsonl').read_text().splitlines()))
            src = source[i%128]
            key = r['key']
            assert key==old['key']==src['key']
            trace = r['trace']+[[s['q'],s['y']] for s in src['steps']]
            rng = np.random.default_rng(key+310000000)
            extra = [bytes(t[:10]) for t in draw(np.ones(55),rng.random((3,15)))]
            row = dict(key=key,extra=[x.hex() for x in extra])
            test = words(key,900000000)
            gold = equivalents(*r['gold'])
            truth = bytes(m.accepts(*r['gold'],w) for w in test)
            for a in 'GB':
                starts = [bytes.fromhex(old[a]['initial'])[:10]]+extra
                for mode in 'IAW':
                    result,models = search(starts,mode,trace)
                    t = bytes.fromhex(result['model'])
                    labels = bytes(m.accepts(t[:10],t[-1],w) for w in test)
                    result.update(covered=bool(gold & models),exact=t in gold,
                                  labels=labels.hex(),correct=sum(x==y for x,y in zip(labels,truth)))
                    row[a+mode] = result
            print(json.dumps(row),file=dst)
            assert time.process_time()<300
    meta = dict(cpu=m.cpu_model_name(),affinity=cpu,python=sys.version,numpy=np.__version__,
                revision=subprocess.getoutput('git rev-parse HEAD'),cpu_s=time.process_time())
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]))
