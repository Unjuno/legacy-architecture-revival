"""Transfer a shared slot ranker with no chosen observations."""
from pathlib import Path
from time import perf_counter_ns as now
import sys
import numpy as np
from r673 import features,train
from r677 import tasks,compile_rules
from r665 import save


def shortlist(method,d,ids,y,head,rng,bank):
    if method=='random':
        pool = rng.choice(bank,16,replace=False)
    else:
        bits = 1<<np.arange(d)
        x = ((np.array(ids)[:,None]&bits)>0).astype(int)
        labels = np.array(y)
        scores = (head.decision_function(features(x,labels)) if method=='learned'
                  else (x==labels[:,None]).mean(0))
        rank = np.argsort(-scores,kind='stable')
        mask = int(bits[rank[:5]].sum())
        swaps = sorted((scores[i]-scores[j],int(mask^bits[i]^bits[j]))
                       for i in rank[:5] for j in rank[5:])
        pool = np.array([mask]+[m for _,m in swaps[:15]])
    errors = [sum(((int(m)&x).bit_count()>=3)!=v for x,v in zip(ids,y)) for m in pool]
    return int(pool[errors.index(min(errors))]),pool


def study(seed):
    head,offline = train(np.random.default_rng(np.random.SeedSequence(seed-400).spawn(4)[0]))
    order,rng = [np.random.default_rng(s) for s in np.random.SeedSequence(seed+200).spawn(2)]
    runs = {}
    for d in (10,12,14,16):
        start = now()
        select,_ = compile_rules(d,'factored')
        elapsed = now()-start
        bank = np.array([m for m in range(1<<d) if m.bit_count()==5])
        rows = []
        for _,ids,y in tasks(d,seed):
            row = {}
            for method in order.permutation(['factored','random','hand','learned']):
                start = now()
                if method=='factored':
                    pick,pool = select(ids,y),[]
                else:
                    pick,pool = shortlist(method,d,ids,y,head,rng,bank)
                assert type(pick)==int and pick.bit_count()==5 and 0<pick<1<<d
                row[str(method)] = dict(ns=now()-start,pick=pick,pool=list(map(int,pool)))
            rows.append(row)
        runs[str(d)] = dict(setup=elapsed,rows=rows)
    return dict(seed=seed,offline=offline,runs=runs)


if __name__=='__main__':
    for seed in range(67701,67704):
        save(Path(sys.argv[1])/f'{seed}.json',study(seed))
