"""Recompute second-round questions with exhaustive scores and stable ranking."""
import gzip
import json
from pathlib import Path
import random
import sys
import numpy as np
from test_r350 import votes
from test_r384 import audit
from r384_analysis import report


def check(root):
    lengths = np.array([(q+1).bit_length()-1 for q in range(511)])
    counts = dict(truncated=0,changed_vs_S=0,gains_vs_S=0,losses_vs_S=0)
    with gzip.open(root/'tasks.jsonl.gz') as src:
        for r in map(json.loads,src):
            z = {t['arm']:t for t in r['runs']}
            trace = z['H']['trace']
            assert trace[:42]==z['B']['trace'][:42]==z['S']['trace'][:42]
            bank = np.frombuffer(bytes.fromhex(r['pool']),np.uint8).reshape(1024,12)
            y = votes(bank[:,1:])
            w = np.array(r['w'])
            factors = np.rint(1e6*np.tanh(w/2000)**2).astype(int)[lengths]
            ids,labels = np.array(trace[:42]).T
            cost = w[lengths[ids]]@(y[ids]!=labels[:,None])
            mass = np.rint(1024*np.exp((cost.min()-cost)/1000)).astype(np.int64)
            counts['truncated']+=int(np.count_nonzero(mass)>128)
            mass[np.argsort(cost,kind='stable')[128:]]=0
            active = np.flatnonzero(mass)
            yes = y[:,active]@mass[active]
            base = yes*(mass.sum()-yes)*factors
            groups = [active]
            order = list(range(511))
            random.Random(r['key']+610000000).shuffle(order)
            order = [q for q in order if q not in ids]
            for q,_ in trace[42:]:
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
            counts['changed_vs_S']+=trace!=z['S']['trace']
            counts['gains_vs_S']+=z['H']['exact'] and not z['S']['exact']
            counts['losses_vs_S']+=z['S']['exact'] and not z['H']['exact']
    return counts


if __name__=='__main__':
    root = Path(sys.argv[1])
    stats = audit(root,fresh=True)
    stats['H'].update(check(root))
    with (root/'audit.json').open('x') as out:
        print(json.dumps(stats,indent=2),file=out)
    with (root/'summary.json').open('x') as out:
        print(json.dumps(report(root,seed=386,rerank=True),indent=2),file=out)
