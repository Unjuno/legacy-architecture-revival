import time
import numpy as np
import r110_family_generalization as m


def policy(body,arm,words,answer,calls=8):
    start = time.perf_counter_ns()
    loss = body[:,0].copy()
    trace = []
    if arm=='active':
        states = np.zeros((len(body),511),int)
        idx = np.arange(len(body))
        for q in range(1,511):
            states[:,q] = body[idx,1+2*states[:,(q-1)//2]+(q-1)%2]
        votes = ((body[:,11,None]>>states)&1).astype(np.int16)
    for j in range(calls):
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
