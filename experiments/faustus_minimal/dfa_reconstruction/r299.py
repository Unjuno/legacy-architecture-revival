"""Cap retained catalogue models after observing the final eight answers."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time

import numpy as np
from r250 import construct, m
from r264 import ARMS, deploy, order, predict, student


def prepare(src,key):
    a = src['data']['C']
    start = time.perf_counter_ns()
    body = np.frombuffer(bytes.fromhex(a['body']),np.uint8).reshape(-1,11)
    loss = (np.arange(len(body))>=a['n']).astype(int)
    for step in a['steps']:
        loss += [m.accepts(t[:10],t[10],m.WORDS[step['q']])!=step['y'] for t in map(bytes,body)]
    pool = np.column_stack((loss.astype(np.uint8),body))
    prep,compile_ns,bank,table,tables,levels,_ = construct(key,pool,loss,16)
    elapsed = time.perf_counter_ns()-start
    direct = bytes(tables[0])
    assert direct==bytes(body[a['replay']['C']['index']])
    assert table==student(key,bank)
    target = bytes([*src['gold'][0],src['gold'][1]])
    rows = list(map(bytes,body))
    reason = 'absent'
    if target in rows:
        gap = int(loss[rows.index(target)]-loss.min())
        reason = 'exact' if target==direct else 'tie' if not gap else 'strict'
    assert a['covered']==(reason!='absent')
    weights = [19**int(levels[-1]-v) for v in levels]
    total = sum(weights)
    assert (len(bank)==13)==(2*weights[0]>total)
    raw,_ = order(key,0,ARMS)
    labels = {k:bytearray() for k in 'jdc'}
    truth = bytearray()
    for i in range(0,len(raw),70):
        word = [x-97 for x in raw[i:i+70]]
        first = predict(direct,word)
        yes = sum(w*predict(bytes(t),word) for w,t in zip(weights,tables))
        labels['j'].append(first if 2*yes==total else int(2*yes>total))
        labels['d'].append(first)
        labels['c'].append(predict(table,word))
        truth.append(predict(target,word))
    return dict(key=key,source=src['key'],truth=truth.hex(),reason=reason,
                model=dict(j=bank.hex(),d=direct.hex(),c=table.hex()),
                labels={k:v.hex() for k,v in labels.items()},direct_exact=direct==target,
                compiled_exact=table==target,build_ns=elapsed,pack_ns=prep,
                compile_ns=compile_ns,levels=levels.tolist(),target_in_cap=target in map(bytes,tables))


def main(root):
    root.mkdir()
    with open('results/r298/tasks.jsonl') as src,(root/'inputs.jsonl').open('x') as out:
        for i,r in enumerate(map(json.loads,src)):
            print(json.dumps(prepare(r,r['key']+10100000)),file=out)
            assert time.process_time()<360
    assert i==383
    meta = dict(affinity=min(os.sched_getaffinity(0)),python=sys.version,numpy=np.__version__,
                cpu=m.cpu_model_name(),compiler=subprocess.getoutput('cc -dumpfullversion'),
                revision=subprocess.getoutput('git rev-parse HEAD'))
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    root = Path(sys.argv[1])
    if len(sys.argv)==2:
        main(root)
    else:
        deploy(root,sys.argv[2],sys.argv[3],int(sys.argv[4]),ARMS,128)
