"""Select ties from archived evidence without evaluation structures."""
import json
import sys
from fractions import Fraction
from pathlib import Path
from time import perf_counter_ns as clock
from r202 import cell, select


def estimates(logs,base):
    start = clock()
    hard = [0]*4
    soft = [Fraction(0)]*4
    for log in logs:
        bank = bytes.fromhex(log['bank'])
        cells = [cell(bank[k:k+11]) for k in range(2,2+19*bank[0],19)]
        weights = [int.from_bytes(bank[k:k+8],'little') for k in range(13,13+19*bank[0],19)]
        hard[cells[0]] += 1
        for j,w in zip(cells,weights):
            soft[j] += Fraction(w,sum(weights))
    assert sum(soft)==sum(hard)==64
    ratios = {k:[(v+1)/(b+1) for v,b in zip(counts,base)]
              for k,counts in [('U',soft),('H',hard)]}
    return ratios,dict(soft=list(map(float,soft)),hard=hard,fit_ns=clock()-start)


if __name__=='__main__':
    root = Path(sys.argv[1])
    prior = json.loads(Path('results/r202/prior.json').read_text())
    logs = list(map(json.loads,(root/'acquired.jsonl').open()))
    assert len(logs)==960
    with (root/'choices.jsonl').open('x') as out, (root/'fit.jsonl').open('x') as fit:
        for i in range(3):
            batch = logs[320*i:320*(i+1)]
            ratios,stats = estimates(batch[:64],prior['available'])
            ratios.update(F=prior['ratios'],K=[9,3,3,1],R=[1]*4)
            print(json.dumps(stats),file=fit)
            for log in batch[64:]:
                print(json.dumps({k:select(log,v) for k,v in ratios.items()}),file=out)
