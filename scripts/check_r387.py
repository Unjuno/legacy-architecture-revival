"""Recompute first-round questions with exhaustive scores and stable ranking."""
import gzip
import json
from pathlib import Path
import random
import sys
import numpy as np
from test_r350 import votes
from test_r384 import audit
from r384_analysis import report


def verify_questions(r,trace,ids,y,mass,factors):
    active = np.flatnonzero(mass)
    yes = y[:,active]@mass[active]
    base = yes*(mass.sum()-yes)*factors
    groups = [active]
    order = list(range(511))
    random.Random(r['key']+610000000).shuffle(order)
    order = [q for q in order if q not in ids]
    for q,_ in trace[36:42]:
        scores = np.zeros(511,int)
        for g in groups:
            yes = y[:,g]@mass[g]
            scores += yes*(mass[g].sum()-yes)*factors
        if not scores[order].any():
            scores = base
        assert q==max(order,key=scores.__getitem__)
        order.remove(q)
        groups = [h for g in groups for bit in (0,1)
                  if len(h:=g[y[q,g]==bit])>1]


def check(root,first_seed=38501):
    lengths = np.array([(q+1).bit_length()-1 for q in range(511)])
    models = {}
    for i in range(3):
        with np.load(f'results/r339/{33901+i}.npz') as net:
            models[first_seed+i] = tuple(x.astype(float) for x in net.values())
    counts = dict(changed_membership=0,truncated=0,changed_vs_S=0,gains_vs_S=0,losses_vs_S=0)
    with gzip.open(root/'tasks.jsonl.gz') as src:
        for r in map(json.loads,src):
            z = {t['arm']:t for t in r['runs']}
            trace = z['H']['trace']
            assert trace[:36]==z['B']['trace'][:36]==z['S']['trace'][:36]
            bank = np.frombuffer(bytes.fromhex(r['pool']),np.uint8).reshape(1024,12)
            y = votes(bank[:,1:])
            w = np.array(r['w'])
            factors = np.rint(1e6*np.tanh(w/2000)**2).astype(int)[lengths]
            ids,labels = np.array(trace[:36]).T
            cost = w[lengths[ids]]@(y[ids]!=labels[:,None])
            mass = np.rint(1024*np.exp((cost.min()-cost)/1000)).astype(np.int64)
            counts['truncated']+=int(np.count_nonzero(mass)>64)
            W,V,b,c = models[r['key']//10000]
            x = np.zeros(511)
            x[ids] = 2*labels-1
            pred = (np.maximum(x@W+b,0)@V+c)>=0
            unused = np.ones(511,bool)
            unused[ids] = False
            errors = (y[unused]!=pred[unused,None]).sum(0)
            selected = {}
            for arm in 'SH':
                ranking = np.lexsort((np.arange(1024),errors,cost)) if arm=='H' else np.argsort(cost,kind='stable')
                weights = mass.copy()
                weights[ranking[64:]]=0
                selected[arm] = np.flatnonzero(weights)
                verify_questions(r,z[arm]['trace'],ids,y,weights,factors)
            counts['changed_membership']+=int(not np.array_equal(selected['H'],selected['S']))
            counts['changed_vs_S']+=trace!=z['S']['trace']
            counts['gains_vs_S']+=z['H']['exact'] and not z['S']['exact']
            counts['losses_vs_S']+=z['S']['exact'] and not z['H']['exact']
    return counts


if __name__=='__main__':
    root = Path(sys.argv[1])
    stats = audit(root,fresh=True,shared=36)
    stats['H'].update(check(root))
    with (root/'audit.json').open('x') as out:
        print(json.dumps(stats,indent=2),file=out)
    with (root/'summary.json').open('x') as out:
        print(json.dumps(report(root,seed=387,rerank=True),indent=2),file=out)
