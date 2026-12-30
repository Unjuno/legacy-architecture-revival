"""Apply precomputed rejection decisions without using the environment label."""
import json
from pathlib import Path
import random
import sys
from time import perf_counter_ns as now
from r699 import tasks,fits,route,compile_scores,likelihood,bit_scores,compile_rule,noisy,save
from r702 import RATES


def run(seed):
    weights = fits(seed-400)
    region = bytes.fromhex(json.loads(Path('results/r702/128.json').read_text())['runs'][seed-70301]['table'])
    frozen = list(map(compile_scores,weights))
    match = compile_scores([1,0,0,1])
    result = {k:[] for k in RATES}
    for j in range(100):
        e = seed*100+j
        rng = random.Random(e)
        draws = [rng.random() for _ in range(128)]
        batch = list(tasks(e+10000000))
        for k,p in RATES.items():
            errors = [int(u<p[i%2]) for i,u in enumerate(draws)]
            start = now()
            a,b = sum(errors[::2]),sum(errors[1::2])
            idx = route(weights,64,a,b,0)
            mid = now()
            routing = mid-start
            flag = region[65*a+b]
            step = now()
            rebuilt = compile_scores(likelihood((a+1)/66,(b+1)/66))
            end = now()
            choices = dict(force=frozen[idx],rebuild=rebuilt,match=match,oracle=compile_scores(likelihood(*p)))
            obs = [(i,noisy(rows,p),order) for i,rows,order in batch]
            outcomes = {}
            for name in rng.sample(list(choices),4):
                seq = []
                start = now()
                for target,rows,order in obs:
                    score = bit_scores(rows,choices[name])
                    top = sorted(order,key=lambda i:-score[i])
                    pick = top[0] if target==top[0] else top[1]
                    compile_rule(pick)
                    seq.append(pick)
                outcomes[name] = [seq,now()-start]
            result[k].append([a,b,idx,flag,[routing,step-mid,end-step],outcomes])
    return result


if __name__=='__main__':
    for seed in range(70301,70306):
        save(Path(sys.argv[1])/f'{seed}.json',run(seed))
