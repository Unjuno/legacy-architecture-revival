"""Diagnose visited neighborhoods without changing R310 paths."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time

import numpy as np
import scipy
from r310 import equivalents, m, neighbors

ARMS = ('GI','GA','GW','BI','BA','BW')


def diagnose(start,record,variants,mask_error,loss):
    parents = start
    rounds = []
    for moves in record['path']:
        tables = np.array([list(t) for t in parents])
        distances = (tables[:,None,:]!=variants).sum(2).min(1)
        rounds.append(distances.tolist())
        pool = np.vstack([neighbors(t) for t in parents])
        parents = [bytes(pool[k]) for k in moves]
    distance = min(map(min,rounds))
    assert record['covered']==(distance<=1 and not mask_error)
    if distance>1:
        reason = 'absent'
    elif mask_error:
        reason = mask_error
    else:
        assert record['loss']<=loss
        if record['exact']:
            assert record['loss']==loss
            reason = 'exact'
        else:
            reason = 'selection_tie' if record['loss']==loss else 'selection_lower'
    return dict(rounds=rounds,distance=distance,reason=reason)


def main(root):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    with open('results/r300/tasks.jsonl') as f, open('results/r309/tasks.jsonl') as g, open('results/r310/tasks.jsonl') as h, (root/'tasks.jsonl').open('x') as dst:
        for i,(r,old,row) in enumerate(zip(map(json.loads,f),map(json.loads,g),map(json.loads,h),strict=True)):
            if i%128==0:
                source = list(map(json.loads,Path(f'results/r307/{30001+i//128}P.jsonl').read_text().splitlines()))
            src = source[i%128]
            key = r['key']
            assert key==row['key']==old['key']==src['key']
            trace = r['trace']+[[s['q'],s['y']] for s in src['steps']]
            edges,mask = r['gold']
            variants = np.array([list(t[:10]) for t in equivalents(edges,mask)])
            assert variants.shape==(24,10)
            balances = [0]*5
            for q,y in trace:
                state = 0
                for ch in m.WORDS[q]:
                    state = edges[2*state+(ch=='b')]
                balances[state] += 2*y-1
            loss = sum(m.accepts(edges,mask,m.WORDS[q])!=y for q,y in trace)
            wrong = [b for j,b in enumerate(balances) if (b>0)!=((mask>>j)&1)]
            error = 'mask_strict' if any(wrong) else 'mask_tie' if wrong else None
            result = dict(key=key,balances=balances,gold_loss=loss)
            for arm in ARMS:
                starts = [bytes.fromhex(old[arm[0]]['initial'])[:10]]+list(map(bytes.fromhex,row['extra']))
                result[arm] = diagnose(starts,row[arm],variants,error,loss)
            print(json.dumps(result),file=dst)
            assert time.process_time()<180
    meta = dict(cpu=m.cpu_model_name(),affinity=cpu,python=sys.version,numpy=np.__version__,
                scipy=scipy.__version__,revision=subprocess.getoutput('git rev-parse HEAD'),cpu_s=time.process_time())
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]))
