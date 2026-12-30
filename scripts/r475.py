"""Compile transcript-indexed adoption policies. No optimizer during use."""
import json
import os
from pathlib import Path
import subprocess
import sys
from time import perf_counter_ns as clock

import numpy as np
import scipy
from scipy.optimize import linprog
from scipy.sparse import csr_matrix, hstack, kron, eye, vstack
from r472 import ORDERS, priority, certificate, recover


def paths(tree):
    queries = {}
    leaves = []
    for i in range(512):
        bits = format(i,'09b')
        def ask(s):
            key = bits[:len(history)]
            assert queries.setdefault(key,s)==s
            history.append(s)
            return int(bits[len(key)])*2
        history = []
        o,_ = recover(ask,'direct')
        if tree is None:
            for s in certificate(o)[:3]:
                ask(s)
        else:
            node = tree[bits[:6]][1]
            for _ in range(3):
                node = node[1+ask(tuple(node[0]))//2]
        leaves.append(history)
    return queries,leaves


def compile_policy(tree,individual=False):
    start = clock()
    queries,leaves = paths(tree)
    adj = {(1<<j)|(1<<((j+1)%10)) for j in range(10)}
    weights = np.zeros((2,512,48),dtype=np.int64)
    for i,h in enumerate(leaves):
        for j,o in enumerate(ORDERS):
            m = sum((priority(s,o)//2 ^ ((i>>(8-k))&1))<<k for k,s in enumerate(h))
            weights[0,i,j] = 19**(9-m.bit_count())
            weights[1,i,j] = 30*int(m==0)+int(m in adj)+int(m+512 in adj)
    normal = np.array([48*20**9,48*40])
    assert np.array_equal(weights.sum(axis=(1,2)),normal)
    right = weights/normal[:,None,None]
    wrong = right.sum(axis=2,keepdims=True)-right
    prep = clock()
    # Scale the global constraints to keep small probabilities visible.
    scale = 10000
    global_rows = np.column_stack([np.vstack([-right.reshape(2,-1),wrong.reshape(2,-1)]),
                                   [1,1,0,0]])
    rows = hstack([kron(eye(512),np.ones((1,48))),csr_matrix((512,1))])
    if individual:
        # For target j, wrong mass at a leaf is the sum of all
        # installation probabilities other than j, times its likelihood.
        offdiag = np.ones((48,48))-np.eye(48)
        caps = vstack([hstack([csr_matrix(((law.T*48)[:,:,None]*
                                           offdiag[:,None,:]).reshape(48,-1)),
                               csr_matrix((48,1))]) for law in right])
        assert caps.shape==(96,512*48+1)
        constraints = vstack([csr_matrix(global_rows[:2]*scale),caps*scale,rows])
        limits = np.r_[0,0,np.full(96,.01*scale),np.ones(512)]
    else:
        constraints = vstack([csr_matrix(global_rows*scale),rows])
        limits = np.r_[0,0,.01*scale,.01*scale,np.ones(512)]
    sol = linprog(np.r_[np.zeros(512*48),-1],
                  A_ub=constraints,
                  b_ub=limits,method='highs',
                  options={'threads':1})
    if not sol.success:
        raise RuntimeError(sol.message)
    probs = sol.x[:-1].reshape(512,48)
    action = np.where(probs.max(axis=1)>.999999,probs.argmax(axis=1),-1)
    end = clock()
    return dict(queries=queries,actions=action.tolist(),relaxed=float(-sol.fun),
                dual=(-sol.ineqlin.marginals[:len(limits)-512]*scale).tolist(),
                prep_ns=prep-start,solve_export_ns=end-prep)


if __name__=='__main__':
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    root = Path(sys.argv[1])
    root.mkdir()
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
                scipy=scipy.__version__,numpy=np.__version__,cpu=list(os.sched_getaffinity(0)),
                hw=subprocess.getoutput("grep -m1 'model name' /proc/cpuinfo"),
                MHz=subprocess.getoutput("grep -m1 MHz /proc/cpuinfo"))
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    prior = json.loads(Path('results/r474/policy.json').read_text())['policies']
    for name,tree in [('V',None),('lookahead',prior)]:
        result = compile_policy(tree,individual=sys.argv[2:]==["individual"])
        with (root/f'{name}.json').open('x') as f:
            print(json.dumps(result),file=f)
        print(name,result['relaxed'],result['dual'])
