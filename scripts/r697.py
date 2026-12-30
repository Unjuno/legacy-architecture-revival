"""Compile a noisy collision likelihood into a small ordinal table."""
import json
from pathlib import Path
import sys
from statistics import median
from time import perf_counter_ns as now
from r696 import features,likelihood,compile_rule,save


def compile_scores(w):
    table = bytearray([255])*729
    for p in range(9):
        scores = {}
        for f in range(9):
            for t in range(max(0,p+f-8),min(p,f)+1):
                row = [t,f-t,p-t,8-p-f+t]
                scores[81*p+9*f+t] = round(sum(a*b for a,b in zip(row,w)),10)
        order = sorted(set(scores.values()))
        for i,v in scores.items():
            table[i] = order.index(v)
    return bytes(table)


def trial(obs,priority,target,w,table):
    cells = features(obs)
    if table is None:
        scores = [round(sum(a*b for a,b in zip(c,w)),10) for c in cells]
    else:
        offset = (cells[0][0]+cells[0][2])*81
        scores = [table[offset+9*(a+b)+a] for a,b,c,d in cells]
    order = sorted(priority,key=lambda i:-scores[i])
    pick = order[0] if order[0]==target else order[1]
    return order,compile_rule(pick)


def study(seed):
    raw = json.loads(Path(f'results/r696/{seed}.json').read_text())
    result = {}
    for k,rows in raw['data'].items():
        w = likelihood(*raw['fits'][k]['estimates'])
        start = now()
        table = compile_scores(w)
        setup = now()-start
        target,obs,priority,_ = rows[0]
        for opt in (None,table):
            trial(obs,priority,target,w,opt)
        times = []
        for j,(target,obs,priority,arms) in enumerate(rows):
            pair = [[],[]]
            for rep in range(3):
                for i in ((j+rep)%2,1-(j+rep)%2):
                    start = now()
                    order,fn = trial(obs,priority,target,w,table if i else None)
                    pair[i].append(now()-start)
                    assert order[:4]==arms['fitted'][0]
                    if not pair[1-i]:
                        ref = order
                    assert order==ref
            times.append(pair)
        med = [median(median(p[i]) for p in times) for i in (0,1)]
        result[k] = dict(times=times,setup=setup,med=med,ratio=med[0]/med[1],table=table.hex())
    return result


if __name__=='__main__':
    root = Path(sys.argv[1])
    ratios = []
    for s in range(69601,69606):
        run = study(s)
        save(root/f'{s}.json',run)
        ratios.extend(v['ratio'] for v in run.values())
    status = 'PASS' if min(ratios)>=2 else 'FAIL' if max(ratios)<2 else 'UNCERTAIN'
    save(root/'report.json',dict(ratios=ratios,status=status))
    print(status,min(ratios),median(ratios),max(ratios))
