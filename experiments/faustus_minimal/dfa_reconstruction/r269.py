"""Run the direct route without constructing a teacher or sampling probes."""
import json
import os
from pathlib import Path
import random
import sys
import time

import numpy as np
from r266 import ask, clock, construct, count, m, update
from r268 import after


def finish(r,direct,extra=None):
    key = r['key']
    start = clock()
    pool = np.frombuffer(bytes.fromhex(r['short']['final']),np.uint8).reshape(16,12)
    rng = random.Random(key+600000000)

    def answer(q,j):
        return m.accepts(*r['gold'],m.WORDS[q])^int(rng.random()<.05)

    trace = ask(pool,answer)
    asked = clock()
    loss = update(pool,trace)
    if extra is not None:
        extra(key,pool,loss,trace,answer)
    scored = clock()
    if direct:
        table = pool[loss.argmin(),1:].tobytes()
        bank = b''
        prep = comp = 0
    else:
        prep,comp,bank,table,_,_,_ = construct(key,pool,loss,16)
    assert len(table)==11 and max(table[:10])<5 and 0<table[10]<31
    assert any(row[1:].tobytes()==table for row in pool)
    end = clock()
    target = bytes((*r['gold'][0],r['gold'][1]))
    return dict(trace=trace,loss=loss.tolist(),table=table.hex(),bank=bank.hex(),
                ask_ns=asked-start,score_ns=scored-asked,pack_ns=prep,compile_ns=comp,
                total_ns=end-start,hits=count(table,target,70),exact=table==target)


if __name__=='__main__':
    from r264 import prepare
    root = Path(sys.argv[1])
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    with (root/'selected.jsonl').open() as src,(root/'runs.jsonl').open('x') as out:
        for i,r in enumerate(map(json.loads,src)):
            rec = dict(key=r['key'],common_ns=r['short']['total_ns'])
            for direct in (bool(i%2),not i%2):
                rec['direct' if direct else 'active'] = finish(r,direct)
            for field in ('trace','loss'):
                assert rec['direct'][field]==rec['active'][field]
            held = prepare(after(r,rec))
            assert held['model']['d']==rec['direct']['table']
            rec['held'] = dict(truth=held['truth'],labels=held['labels'])
            print(json.dumps(rec),file=out,flush=True)
            assert time.process_time()<360
