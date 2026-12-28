"""Diagnostic shortlist interventions on archived R379 graphs."""
import gzip
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import numpy as np
from r339 import predictions,words,m
from r368 import solve,clock
from r378_policy import choose


def removals(bank,gold,key):
    t,b = gold
    same = np.flatnonzero((bank[:,:10]==t).all(1)).tolist()
    target = [i for i in same if bank[i,10]==b]
    others = [i for i in range(len(bank)) if i not in same]
    random.Random(key+380000000).shuffle(others)
    active = [i for i in range(64) if i not in target]
    picked = random.Random(key+380000001).choice(active)
    return dict(C=[],X=target,G=same,R=others[:len(target)],K=others[:len(same)],
                P=[picked] if target else [])


def acquire(r,y,excluded,factors):
    key = r['key']
    trace = r['C']['trace'][:36]
    order = list(range(511))
    random.Random(key+610000000).shuffle(order)
    rng = random.Random(key)
    for q,_ in trace:
        order.remove(q)
        rng.random()
    selected = []
    for _ in range(2):
        ids,answers = np.array(trace).T
        loss = (y[:,ids]!=answers).sum(1)
        loss[excluded] = 100
        # R379 pool is sorted by prefix loss, then bytes. Supply byte rank separately.
        idx = np.lexsort((r['byte_rank'],loss))[:64]
        assert loss[idx[-1]]<100
        selected.append(idx.tolist())
        for q in choose(y[idx],order,factors):
            word = m.WORDS[q]
            flip = rng.random()<(.09 if len(word)>6 else .01)
            trace.append([q,m.accepts(*r['gold'],word)^int(flip)])
    return dict(trace=trace,removed=excluded,selected=selected)


def main(root,exe):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    meta = dict(cpu=m.cpu_model_name(),affinity=cpu,python=sys.version,numpy=np.__version__,
                compiler=subprocess.getoutput('g++ -dumpfullversion'),
                revision=subprocess.getoutput('git rev-parse HEAD'),runs=[])
    lengths = [len(x) for x in m.WORDS]
    with gzip.open('results/r379/tasks.jsonl.gz','rt') as src, gzip.open(root/'tasks.jsonl.gz','xt') as dst:
        for block in range(3):
            rows = []
            for _ in range(128):
                r = json.loads(next(src))
                bank = np.frombuffer(bytes.fromhex(r['pool']),np.uint8).reshape(1024,12)[:,1:]
                y = predictions(bank)
                r['byte_rank'] = np.argsort(np.lexsort(bank.T[::-1]))
                factors = np.rint(1e6*np.tanh(np.array(r['w'])/2000)**2).astype(int)[lengths]
                row = {k:r[k] for k in ('key','gold','w')}
                for a,removed in removals(bank,r['gold'],r['key']).items():
                    row[a] = acquire(r,y,removed,factors)
                assert row['C']['trace']==r['C']['trace']
                row['T'] = {k:r['T'][k] for k in ('trace','model','exact','labels','correct','cost')}
                rows.append(row)
            for a in 'CXGRKP':
                solve(exe,rows,a,meta)
            for row in rows:
                test = words(row['key'],979000000)
                truth = bytes(m.accepts(*row['gold'],x) for x in test)
                for a in 'CXGRKP':
                    z = row[a]
                    raw = bytes.fromhex(z['model'])
                    model = raw[:10],raw[10]
                    labels = bytes(m.accepts(*model,x) for x in test)
                    z.update(labels=labels.hex(),correct=sum(x==y for x,y in zip(labels,truth)),
                             exact=bool(m.equivalent(model,row['gold'])))
                print(json.dumps(row,separators=(',',':')),file=dst)
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
