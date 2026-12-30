"""Shared proposal pools with or without moment selection."""
import json
import os
from pathlib import Path
import random
import struct
import sys
from time import perf_counter_ns as now
import numpy as np
from scipy.stats import t
from build_r548 import leaves,decode,sample,missing,features
from r540 import match
from r548 import measure

methods = ['guided','dp','kahn']
seeds = range(54801,54804)


def build(tasks,trees,method,seed):
    rng = random.Random(seed)
    start = now()
    if method=='guided':
        with np.load(f'results/r548/{seed}.npz') as model:
            a,b,c,d = [model[k] for k in model.files]
    blobs = [bytearray(),bytearray()]
    logs = [[],[]]
    selection_ns = 0
    for task,node in zip(tasks,trees,strict=True):
        q,yes,no = node
        qs = missing(list(map(tuple,task['edges'])))
        rows = [[],[]]
        for e in leaves(task,node):
            if method=='guided':
                y = np.maximum(0,features(e)@a+c)@b+d
                orders = [o for _ in range(4) for o in decode(e,y,rng,True)]
            else:
                orders = sample(e,rng,method=='dp',28)
            unique = list(dict.fromkeys(map(tuple,orders)))
            pool = []
            for o in unique:
                assert sorted(o)==list(range(8)) and all(o.index(i)<o.index(j) for i,j in e)
                rule = bytes(2*i+(task['d'][i]>0) for i in o)
                mask = sum((o.index(i)<o.index(j))<<k for k,(i,j) in enumerate(qs))
                pool.append(rule+struct.pack('<H',mask))
            tick = now()
            chosen = match(sorted(pool),True,7)
            selection_ns += now()-tick
            for j,kept in enumerate([pool[:7],chosen]):
                rows[j].extend(kept)
                logs[j].append([len(orders),len(kept),len(set(kept)),len(pool)])
        for out,kept in zip(blobs,rows):
            out.extend(struct.pack('<HBBB',len(kept),q,no[0],yes[0]))
            out.extend(b''.join(kept))
    return blobs,logs,dict(total=now()-start,selection=selection_ns)


def summarize(root):
    gold = np.fromfile(root/'gold.bin','u1')
    rates = {}
    details = {}
    for name in ['pair7']+[m+v for m in methods for v in ('','first','moment')]:
        scores = []
        for tail in ([''] if name=='pair7' else list(map(str,seeds))):
            key = name+tail
            out = np.fromfile(root/f'{key}.bin','u1').reshape(-1,2)
            assert np.all(out[:,0]<=14)
            ok = (out[:,1]==gold).reshape(-1,8).mean(axis=1)
            scores.append(ok)
            details[key] = dict(acc=ok.mean(),live=np.mean(out[:,0]>0),bytes=(root/f'{key}.tbl').stat().st_size+5120)
        rates[name] = np.mean(scores,axis=0)
    diff = rates['guidedmoment']-rates['dpmoment']
    rad = t.ppf(.975,4095)*diff.std(ddof=1)/64
    status = 'PASS' if diff.mean()-rad>=.01 else 'FAIL' if diff.mean()+rad<.01 else 'UNCERTAIN'
    return dict(status=status,gap=[diff.mean()-rad,diff.mean(),diff.mean()+rad],
                means={k:v.mean() for k,v in rates.items()},details=details)


def main(root,exe):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    tasks = [json.loads(s)['task'] for s in Path('results/r509/runs.jsonl').read_text().splitlines()]
    trees = [json.loads(s)['tree'] for s in Path('results/r537/trees.jsonl').read_text().splitlines()]
    timings = {}
    for seed in seeds:
        for method in random.Random(seed).sample(methods,3):
            blobs,logs,timings[method+str(seed)] = build(tasks,trees,method,seed)
            for name,blob,log in zip(['first','moment'],blobs,logs):
                key = method+name+str(seed)
                (root/f'{key}.tbl').write_bytes(blob)
                (root/f'{key}.json').write_text(json.dumps(log)+'\n')
    for key in ['pair7']+[m+str(s) for m in methods for s in seeds]:
        for ext in (['tbl'] if key=='pair7' else ['tbl','json']):
            fname = key+'.'+ext
            (root/fname).write_bytes((Path('results/r548')/fname).read_bytes())
    (root/'build.json').write_text(json.dumps(timings,indent=2)+'\n')
    measure(root,exe,549)
    report = summarize(root)
    (root/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report['means'],report['gap'],report['status'])


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
