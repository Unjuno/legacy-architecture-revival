"""Task-level fallback under uncertain evidence. One binary verification."""
from pathlib import Path
import sys
from math import exp
from r705 import tasks,read,save,noisy,RATES,EXTRA
from r699 import likelihood,PAIRS
from r694 import features


def choose(scores,priority,verify):
    first,*rest = sorted(priority,key=lambda i:-scores[i])
    if verify(first):
        return first,first,first
    second = rest[0]
    take = sum(exp(scores[i]-scores[second]) for i in rest[1:])<1
    return None,second if take else None,second


def run(seed):
    old = read(f'results/r705/{seed}.json')
    records = []
    for j,episode in enumerate(old['records']):
        batch = list(tasks(seed*100+j+10000000))
        row = {}
        for k,p in (RATES|EXTRA).items():
            a,b,_,_,_,_,_,outcomes = episode[k]
            weights = likelihood((a+1)/66,(b+1)/66)
            codes = []
            for t,(target,rows,order) in enumerate(batch):
                scores = [round(sum(x*y for x,y in zip(c,weights)),10)
                          for c in features(noisy(rows,p))]
                def code(v):
                    return 0 if v is None else 1 if v==target else -1
                all_keys = choose(scores,order,target.__eq__)
                assert int(all_keys[0]==target)+int(all_keys[2]==target)==outcomes[1][t]
                subset = [i for i in order if PAIRS[i][0]==PAIRS[i][1]]
                restricted = choose(scores,subset,target.__eq__)
                codes.append(list(map(code,all_keys[:2]+restricted[:2])))
            row[k] = codes
        records.append(row)
    return records


if __name__=='__main__':
    for s in range(70501,70506):
        save(Path(sys.argv[1])/f'{s}.json',run(s))
