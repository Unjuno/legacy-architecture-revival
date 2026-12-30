"""Compile an empirical choice among two rankings and two fallback policies."""
import json
import math
from pathlib import Path
import random
import sys
from time import perf_counter_ns as now
from r699 import tasks,fits,route,compile_scores,bit_scores,noisy,save
from r702 import RATES

EXTRA = dict(low=(.10,.15),mixed=(.30,.25),weak=(.40,.50),reverse=(.60,.70))
INDEX = Path('results/r704/index').read_bytes()
BANK = Path('results/r704/bank').read_bytes()


def read(path):
    return json.loads(Path(path).read_text())


def evaluate(batch,p,frozen,idx,address,ref=None):
    offset = INDEX[address]*729
    options = [frozen[idx],BANK[offset:offset+729]]
    outcomes = [[],[]]
    for target,rows,priority in batch:
        obs = noisy(rows,p)
        for i,table in enumerate(options):
            score = bit_scores(obs,table)
            first,second = sorted(priority,key=lambda x:-score[x])[:2]
            chosen = first if first==target else second
            outcomes[i].append(2 if first==target else int(chosen==target))
    if ref is not None:
        for i,name in enumerate(('force','rebuild')):
            assert [bool(v) for v in outcomes[i]]==[t==x for (t,_,_),x in zip(batch,ref[name][0])]
    return outcomes


def returns(outcomes):
    return [u for seq in outcomes for u in (seq.count(2),20-2*seq.count(0))]


def policy(means):
    lookup,hard = bytearray(),bytearray()
    for a in range(65):
        for b in range(65):
            weights = [m**a*(1-m)**(64-a)*f**b*(1-f)**(64-b) for m,f in RATES.values()]
            values = [sum(w*v for w,v in zip(weights,col)) for col in zip(*means)]
            row = means[weights.index(max(weights))]
            hard.append(row.index(max(row)))
            lookup.append(values.index(max(values)))
    return bytes(lookup),bytes(hard)


def run(seed):
    old = read(f'results/r703/{seed-200}.json')
    region = bytes.fromhex(read('results/r702/128.json')['runs'][seed-70501]['table'])
    weights = fits(seed-600)
    frozen = list(map(compile_scores,weights))
    start = now()
    totals = [[0]*4 for _ in RATES]
    for j in range(100):
        batch = list(tasks((seed-200)*100+j+10000000))
        for i,(name,p) in enumerate(RATES.items()):
            a,b,idx,_,_,ref = old[name][j]
            r = returns(evaluate(batch,p,frozen,idx,65*a+b,ref))
            totals[i] = [x+y for x,y in zip(totals[i],r)]
    mid = now()
    lookup,hard = policy(totals)
    end = now()
    records = []
    for j in range(100):
        e = seed*100+j
        rng = random.Random(e)
        controls = [rng.random() for _ in range(128)]
        batch = list(tasks(e+10000000))
        episode = {}
        for name,p in (RATES|EXTRA).items():
            a,b = [sum(v<p[i] for v in controls[i::2]) for i in range(2)]
            t = now()
            key = 65*a+b
            action = lookup[key]
            ns = now()-t
            idx = route(weights,64,a,b,0)
            outcomes = evaluate(batch,p,frozen,idx,key)
            episode[name] = [a,b,idx,action,hard[key],1+2*region[key],ns,outcomes]
        records.append(episode)
    return dict(seed=seed,train=totals,cost=[mid-start,end-mid],lookup=lookup.hex(),
                hard=hard.hex(),records=records)


if __name__=='__main__':
    for s in range(70501,70506):
        save(Path(sys.argv[1])/f'{s}.json',run(s))
