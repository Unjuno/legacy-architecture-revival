"""Use archived scores, never the teacher, to select reviews and execute paths."""
import json
from pathlib import Path
import random
import sys
from time import perf_counter_ns as now
import numpy as np
from scipy.optimize import linear_sum_assignment
from r628 import gen, frame, inventories, r626


def policies(seed,first,second,gold):
    keys = sorted(first)
    order = keys.copy()
    random.Random(seed+20000).shuffle(order)
    for name in ['raw','gap','disagree','nonce','shared','author','balanced']+[f'u{i}' for i in range(8)]:
        start = now()
        table = {k:int(np.argmax(v)) for k,v in first.items()}
        chosen = []
        if name in ('disagree','nonce','shared'):
            alt = {k:int(np.argmax(v)) for k,v in second.items()}
            if name=='nonce':
                table = alt
            elif name=='disagree':
                chosen = [min(order,key=lambda k:table[k]==alt[k])]
            else:
                chosen = [k for k in keys if table[k]==alt[k]!=gold[k]]
        elif name=='gap':
            def gap(k):
                a,b = sorted(first[k])[-2:]
                return b-a
            chosen = [min(order,key=gap)]
        elif name=='author':
            chosen = keys
        elif name=='balanced':
            costs = -np.log(np.array([first[k] for k in keys]))
            _,cols = linear_sum_assignment(np.repeat(costs,2,axis=1))
            table = {k:int(c//2) for k,c in zip(keys,cols,strict=True)}
        elif name.startswith('u'):
            chosen = [keys[int(name[1:])]]
        mid = now()
        table.update({k:gold[k] for k in chosen})
        execute = frame.executor(table,gen.REL)
        yield name,chosen,table,execute,mid-start,now()-mid


def run(root,path):
    probes = iter(map(json.loads,(root/'probes.jsonl').read_text().splitlines()))
    with path.open('x') as out:
        for seed,forms,gold in inventories():
            first,second = next(probes),next(probes)
            cases = list(r626.stories(seed,forms,gold,48))
            rows = {}
            for name,chosen,table,execute,select,compile_time in policies(seed,first['scores'],second['scores'],gold):
                start = now()
                answers = [a for s in cases for a in execute(s)[1]]
                rows[name] = dict(answers=answers,table=table,chosen=chosen,
                                  ns=[select,compile_time,now()-start])
            print(json.dumps(dict(seed=seed,rows=rows)),file=out)


if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]))
