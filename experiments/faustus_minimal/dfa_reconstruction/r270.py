"""Break residual ties with one additional observation."""
import json
import os
from pathlib import Path
import random
import sys
import time

import numpy as np
from r254 import word_votes
from r269 import finish


def probe(key,pool,loss,trace,answer,*,uniform=False):
    top = loss==loss.min()
    if top.sum()<2:
        return
    votes = word_votes(pool)
    yes = votes[top].sum(axis=0)
    options = np.flatnonzero((yes>0)&(yes<top.sum())).tolist()
    assert options
    if uniform:
        q = random.Random(key+800000000).choice(options)
    else:
        # Python integers avoid overflow for 19**16 and larger.
        weights = [19**int(loss.max()-v) for v in loss]
        total = sum(weights)
        positive = np.array(weights,dtype=object) @ votes
        q = min(options,key=lambda i:abs(total-2*positive[i]))
    y = answer(q,4)
    trace.append([q,y])
    loss += votes[:,q]!=y


def random_split(*args):
    probe(*args,uniform=True)


if __name__=='__main__':
    root = Path(sys.argv[1])
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    arms = [('active',False,None),('direct',True,None),('target',True,probe),
            ('random',True,random_split),('matched',False,probe)]
    with (root/'selected.jsonl').open() as src,(root/'runs.jsonl').open('x') as out:
        for i,r in enumerate(map(json.loads,src)):
            rec = dict(key=r['key'],common_ns=r['short']['total_ns'])
            j = i%len(arms)
            for name,direct,extra in arms[j:]+arms[:j]:
                rec[name] = finish(r,direct,extra)
            assert all(rec[name]['trace'][:4]==rec['active']['trace'] for name,_,_ in arms)
            for field in ('trace','loss'):
                assert rec['active'][field]==rec['direct'][field]
                assert rec['target'][field]==rec['matched'][field]
            print(json.dumps(rec),file=out,flush=True)
            assert time.process_time()<360
