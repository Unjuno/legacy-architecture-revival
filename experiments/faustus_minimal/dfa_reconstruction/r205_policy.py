"""Budgeted decisions. Reads candidate logs only, never target tables."""
import json
import sys
from pathlib import Path
from time import perf_counter_ns as clock

import numpy as np
from r202 import cell

root = Path(sys.argv[1])
base = np.array(json.loads(Path('results/r202/prior.json').read_text())['available'])+1
logs = list(map(json.loads,(root/'runs.jsonl').open()))
assert len(logs)==960
weights = np.array([19**(12-i) if i<=12 else 0 for i in range(49)],np.int64)


def allocate(panel,initial,n,k):
    rates = None
    if n:
        counts = np.bincount([cell(log['model']) for log in panel[:n]],minlength=4)
        rates = (1+counts)/base
    selected = []
    if k:
        losses = np.array([log['loss'] for log in initial])
        mass = weights[losses-losses.min(1,keepdims=True)].sum(1)-weights[0]
        selected = np.argsort(-mass,kind='stable')[:k].tolist()
    return rates,selected


def resolve(log,rates):
    if rates is None or len(log['tied'])==1:
        return [0]
    scores = [rates[cell(t)] for t in log['tied']]
    return [j for j,x in enumerate(scores) if x==max(scores)]


with (root/'plans.jsonl').open('x') as out:
    for b in range(3):
        panel = [r['48'] for r in logs[b*320:b*320+16]]
        test = logs[b*320+64:(b+1)*320]
        initial = [r['48'] for r in test]
        for name,n,k in [('D',0,0),('H',16,0),('Q',0,96),('M',8,48),('V',16,96)]:
            start = clock()
            rates,selected = allocate(panel,initial,n,k)
            use = set(selected)
            ids = [resolve(r['56'] if i in use else initial[i],rates) for i,r in enumerate(test)]
            elapsed = clock()-start
            print(json.dumps(dict(block=b,arm=name,panel=n,selected=selected,
                                  indices=ids,policy_ns=elapsed)),file=out)
