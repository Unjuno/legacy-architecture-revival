"""Independent partition and mismatch checks, followed by paired evaluation."""
import sys, json
from pathlib import Path
import numpy as np
sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
import r110_family_generalization as m


def catalogue():
    # Generate all reachable BFS transitions in vectorized prefix order.
    t = np.zeros((1,0),np.uint8)
    for i in range(10):
        x = np.repeat(t,5,axis=0)
        y = np.tile(np.arange(5,dtype=np.uint8),len(t))
        seen = x.max(1,initial=0)+1
        t = np.column_stack((x,y))[(seen>i//2)&(y<=seen)]
    t = t[t.max(1)==4]
    masks = np.arange(1,31)
    minimal = np.empty((len(t),30),bool)
    idx = np.arange(len(t))[:,None]
    for j,a in enumerate(masks):
        labels = np.tile((a>>np.arange(5))&1,(len(t),1)).astype(np.int32)
        for _ in range(3):
            labels = (labels&1) + 2*labels[idx,t[:,::2]] + 2*int(labels.max()+1)*labels[idx,t[:,1::2]]
        minimal[:,j] = (np.diff(np.sort(labels,axis=1),axis=1)>0).all(1)
    return t,minimal


def verify_optimum(trace, t, valid, limit=None):
    count = np.zeros((len(t),5),np.int16)
    idx = np.arange(len(t))
    for q,y in trace:
        h = np.zeros(len(t),np.uint8)
        for ch in m.WORDS[q]:
            h = t[idx,2*h+(ch=='b')]
        count[idx,h] += 1-2*y
    scores = sum(y for q,y in trace)+count@((np.arange(1,31)>>np.arange(5)[:,None])&1)
    scores[~valid] = 49
    if limit:
        indices = scores.ravel().argsort(kind="stable")[:limit]
        return [(int(scores[i,j]),t[i].tolist(),int(j+1)) for i,j in zip(*np.unravel_index(indices,scores.shape))]
    i,j = np.unravel_index(scores.argmin(),scores.shape)
    return scores.min(), (scores==scores.min()).sum(), t[i].tolist(), j+1


def agreement(machine, target):
    t,a = machine
    u,b = target
    # Backward recursion for probability of agreement given each state pair.
    p = np.equal.outer((a>>np.arange(len(t)//2))&1,(b>>np.arange(5))&1).astype(float)
    edges = [np.ix_(t[k::2],u[k::2]) for k in (0,1)]
    for _ in range(68):
        p = .5*(p[edges[0]]+p[edges[1]])
    return float(p[0,0])


def loss(machine,trace):
    return sum(m.accepts(*machine,m.WORDS[q])!=y for q,y in trace)
