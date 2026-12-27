"""Run all late policies on the same stored candidates."""
import json, sys, time, random
from pathlib import Path
import numpy as np
import r110_family_generalization as m


def policy(body,arm,words,answer):
    start = time.perf_counter_ns()
    loss = body[:,0].copy()
    trace = []
    if arm=='active':
        states = np.zeros((64,511),int)
        idx = np.arange(64)
        for q in range(1,511):
            states[:,q] = body[idx,1+2*states[:,(q-1)//2]+(q-1)%2]
        votes = ((body[:,11,None]>>states)&1).astype(np.int16)
    for j in range(8):
        if arm=='active':
            top = loss.argsort(kind='stable')[:16]
            opts = np.flatnonzero(votes[top[0]]!=votes[top[1]])
            q = int(opts[np.abs(votes[top].sum(0)[opts]-8).argmin()])
            pred = votes[:,q]
        else:
            q = words[j]
            pred = np.array([m.accepts(row[1:11],int(row[11]),m.WORDS[q]) for row in body])
        y = answer(q,j)
        loss += pred!=y
        trace.append((q,y))
    selected = int(loss.argmin())
    return dict(trace=trace,selected=selected,ns=time.perf_counter_ns()-start)


root = Path(sys.argv[1])
lines = (root/'search.txt').read_text().splitlines()
assert len(lines)==385
with (root/'decisions.jsonl').open('x') as fh:
    for r,line in zip(map(json.loads,(root/'tasks.jsonl').open()),lines[1:],strict=True):
        body = np.fromstring(line,sep=' ',dtype=int)[1:].reshape(64,12)
        def answer(q,j):
            return m.accepts(*r['gold'],m.WORDS[q])^r['noise'][j]
        choices = dict(repeat=[q for q,y in r['trace'][:8]],uniform=r['extra'],active=None)
        arms = random.Random(r['key']+2000000).sample(list(choices),3)
        print(json.dumps({a:policy(body,a,choices[a],answer) for a in arms}),file=fh)
