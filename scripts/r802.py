"""Dispatch cold Table 3 workloads using a table learned from R801."""
from statistics import median,mean
from r801 import (Path,sys,json,random,gc,now,acquire,cases,truth,sizes,answer,
                  incoming,reverse,outgoing,forward,independent_collisions,independent_accepts)
import numpy as np

fixed = ('selected','cold_r','cold_f')
arms = (*fixed,'hand','learned')
degrees = (12,16,20)


def fit():
    data = Path(__file__).resolve().parents[1]/'results/r801/runs.jsonl'
    rows = list(map(json.loads,data.read_text().splitlines()))
    assert len(rows)==256
    costs = {(d,n,k,m):mean(median(r[str(k)][m]) for r in rows if r['key'][2:]==[d,n])
             for d in (8,24) for n in (2,8) for k in sizes for m in fixed}
    return {(d,n,k):min(fixed,key=lambda m:(24-d)*costs[8,n,k,m]+(d-8)*costs[24,n,k,m])
            for d in range(8,25) for n in (2,8) for k in sizes}


def choose(m,g,o,q,table):
    d = round(sum(map(len,g.values()))/len(g))
    n,k = len(o),len(q)
    if m=='learned':
        return table[d,n,k]
    return 'selected' if d<=16 else 'cold_f' if k==24 and n==2 else 'cold_r'


def execute(m,g,o,q,table):
    if m not in fixed:
        m = choose(m,g,o,q,table)
    rules = acquire()
    if m=='cold_r':
        return reverse(incoming(g),o,q,rules)
    if m=='cold_f':
        return forward(outgoing(g),o,q,rules)
    assert m=='selected'
    return answer(g,o,q,rules,m)


def stream():
    return cases(range(80201,80217),degrees)


def measure(root,fit=fit,stream=stream,execute=execute,arms=arms,seed=802):
    rng = random.Random(seed)
    fit_ns = []
    for _ in range(5):
        start = now()
        table = fit()
        fit_ns.append(now()-start)
    with (root/'policy.json').open('x') as f:
        print(json.dumps(dict(fit_ns=fit_ns,entries=[[*x,y] for x,y in table.items()])),file=f)
    with (root/'runs.jsonl').open('x') as f:
        for key,g,o,q in stream():
            expected = truth(g,o,q)
            row = dict(key=key,queries=q,origins=o,expected=expected)
            gc.collect()
            for k in rng.sample(sizes,len(sizes)):
                inputs = q[:k]
                row[k] = {m:[] for m in arms}
                for _ in range(5):
                    for m in rng.sample(arms,len(arms)):
                        gc.disable()
                        try:
                            start = now()
                            out = execute(m,g,o,inputs,table)
                            dt = now()-start
                        finally:
                            gc.enable()
                        assert out==expected[:k]
                        row[k][m].append(dt)
                        del out
            print(json.dumps(row),file=f,flush=True)


if __name__=='__main__':
    measure(Path(sys.argv[1]))
