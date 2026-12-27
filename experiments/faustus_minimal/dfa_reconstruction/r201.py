"""Fit conditional logit on historical exact matches and freeze selections."""
import json
import sys
from pathlib import Path
from time import perf_counter_ns as clock

import numpy as np
import scipy
from scipy.optimize import minimize
from scipy.special import logsumexp
import r110_family_generalization as m


def records(folder):
    with (folder/'tasks.jsonl').open() as tasks, (folder/'acquired.jsonl').open() as logs:
        for task, log in zip(map(json.loads,tasks), map(json.loads,logs), strict=True):
            assert task['key']==log['key']
            yield task, log


def features(trace, log):
    bank = bytes.fromhex(log['bank'])
    count = log['errors'].count(log['errors'][0])
    tables = [list(bank[2+19*j:13+19*j]) for j in range(count)]
    assert tables[0]==log['model']
    if count==1:
        return tables, None
    x = []
    for j,t in enumerate(tables):
        initial = sum(m.accepts(t[:10],t[10],m.WORDS[q])!=y for q,y in trace)
        loops = sum(i//2==v for i,v in enumerate(t[:10]))
        x.append([log['ranks'][j]/1024, initial, loops, len(set(t[:10])),
                  t[10].bit_count(), log['mismatch'][j]/256])
    return tables, np.array(x, dtype=float)


def fit():
    start = clock()
    examples = []
    total = ties = archived = 0
    for cycle in (196,197,198,200):
        for task, log in records(Path(f'results/r{cycle}')):
            total += 1
            archived += log['total_ns']+log['teacher_ns']+log['compile_ns']
            tables,x = features(task['trace'],log)
            if x is None:
                continue
            ties += 1
            target = task['gold'][0]+[task['gold'][1]]
            if target in tables:
                examples.append((x,tables.index(target)))
    assert total==2688
    prep = clock()-start

    def objective(beta):
        cost = beta@beta/2
        grad = beta.copy()
        for x,y in examples:
            scores = x@beta
            z = logsumexp(scores)
            cost += z-scores[y]
            grad += np.exp(scores-z)@x-x[y]
        return cost,grad

    start = clock()
    result = minimize(objective,np.zeros(6),jac=True,method='L-BFGS-B',options={'maxiter':500})
    elapsed = clock()-start
    assert result.success, result.message
    return dict(tasks=total,ties=ties,usable=len(examples),beta=result.x.tolist(),
                archived_ns=archived,prepare_ns=prep,fit_ns=elapsed,iterations=result.nit,
                objective=result.fun,scipy=scipy.__version__)


if __name__=='__main__':
    root = Path(sys.argv[1])
    model = fit()
    beta = np.array(model['beta'])
    with (root/'selector.json').open('x') as f:
        json.dump(model,f,indent=2)
    with (root/'selected.jsonl').open('x') as out:
        for task,log in records(root):
            trace = task['trace']
            start = clock()
            tables,x = features(trace,log)
            scores = [0.] if x is None else (x@beta).tolist()
            chosen = int(np.argmax(scores))
            table = tables[chosen]
            elapsed = clock()-start
            print(json.dumps(dict(key=log['key'],scores=scores,chosen=chosen,
                                  table=table,selection_ns=elapsed)),file=out)
