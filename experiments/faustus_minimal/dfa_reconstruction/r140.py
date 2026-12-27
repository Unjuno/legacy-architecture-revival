"""Four-query verification from a frozen noisy prefix."""
import json
import random
import sys
import time
from pathlib import Path
import numpy as np
import r110_family_generalization as m


def verify(key, scores, answer, greedy):
    start = time.perf_counter_ns()
    loss = scores.copy()
    top = loss.argmin()
    rank2 = np.partition(loss,1)[1]
    rivals = np.flatnonzero(loss==rank2)
    diff = table[rivals]^table[top]
    total = diff.sum(axis=0,dtype=np.int64)
    options = np.flatnonzero(total).tolist()
    n = min(4,len(options))
    left = np.ones(len(rivals),bool)
    if greedy:
        qs = []
        for _ in range(n):
            score = diff[left].sum(axis=0,dtype=np.int64)*(len(rivals)+1)+total
            score[qs] = -1
            q = int(score.argmax())
            left &= diff[:,q]==0
            qs.append(q)
    else:
        qs = random.Random(key+700000000).sample(options,n)
        left = ~diff[:,qs].any(axis=1)
    trace = []
    for q in qs:
        y = answer(q)
        trace.append([q,y])
        loss += cols[q]^y
    chosen = int(loss.argmin())
    return dict(trace=trace,chosen=chosen,ns=time.perf_counter_ns()-start,
                missed=int(left.sum()))


def replay(row,i):
    key = row['key']
    target = row['target']
    loss = np.zeros(len(cat),np.uint8)
    for j,(q,y) in enumerate(row['48']['trace'][:44],1):
        loss += cols[q]^y
        if j>=24:
            a,b = np.partition(loss,1)[:2]
            if b-a>=gap:
                break
    result = dict(key=key,target=target)
    if b-a<gap:
        return result
    result.update(prefix=j,leader=int(loss.argmin()),rivals=int(np.count_nonzero(loss==b)))
    for greedy in (bool(i%2),not bool(i%2)):
        noise = random.Random(key+900000000)
        for _ in range(j):
            noise.random()
        def answer(q):
            return m.accepts(*cat[target][:2],m.WORDS[q]) ^ int(noise.random()<.05)
        result['greedy' if greedy else 'random'] = verify(key,loss,answer,greedy)
    return result


gap = 2 if sys.argv[2:]==["--r141"] else 4
out = Path(sys.argv[1])
out.mkdir()
cat = m.build_catalog()
table = m.outcome_table(cat)[2]
cols = table.T.copy()
for seed in (13901,13902,13903,13803):
    path = Path(f'results/r{seed//100}/{seed}.jsonl')
    with (out/path.name).open('x') as f:
        for i,row in enumerate(map(json.loads,path.read_text().splitlines())):
            if seed!=13803 or i==501:
                print(json.dumps(replay(row,i)),file=f)
                assert time.process_time()<300
