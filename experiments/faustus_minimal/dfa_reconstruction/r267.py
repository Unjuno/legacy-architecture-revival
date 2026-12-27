"""Factor query priors and feedback, keeping downstream evidence fixed."""
import json
import os
from pathlib import Path
import random
import sys
import time
import numpy as np

from r266 import acquire, ask, task, word_votes
from r257 import m

POLICIES = ('active','equal','sim','equal_sim','batch','disagree')


def batch(votes,weights):
    left,right = np.triu_indices(len(weights),1)
    split = votes[left]!=votes[right]
    mass = np.array([weights[i]*weights[j] for i,j in zip(left,right)],dtype=object)
    plan = []
    for _ in range(4):
        q = int((mass @ split).argmax())
        plan.append(q)
        mass[split[:,q]] = 0
    return plan


def plan(key,pool,answer,policy):
    if policy in ('active','disagree'):
        return acquire(key,pool,answer,policy)
    if policy.startswith('equal'):
        pool = pool.copy()
        pool[:,0] = 0
    if policy=='equal':
        return ask(pool,answer)
    weights = [19**int(pool[:,0].max()-v) for v in pool[:,0]]
    if policy=='batch':
        qs = batch(word_votes(pool),weights)
    else:
        rng = random.Random(key+900000000)
        draw = rng.randrange(sum(weights))
        for i,w in enumerate(weights):
            draw -= w
            if draw<0:
                break
        t = pool[i,1:].tobytes()

        def simulate(q,j):
            return m.accepts(t[:10],t[10],m.WORDS[q])^int(rng.random()<.05)

        qs = [q for q,_ in ask(pool,simulate)]
    return [[q,answer(q,j)] for j,q in enumerate(qs)]


if __name__=='__main__':
    root = Path(sys.argv[1])
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    with (root/'selected.jsonl').open() as src,(root/'runs.jsonl').open('x') as out:
        for row in map(json.loads,src):
            print(json.dumps(task(row,POLICIES,plan)),file=out,flush=True)
            assert time.process_time()<360
