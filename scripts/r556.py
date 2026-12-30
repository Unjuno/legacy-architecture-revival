"""Offline rank supervision for first-conflict certificates."""
import json
import os
import sys
import warnings
from pathlib import Path
from time import perf_counter_ns as now
import numpy as np
import sklearn
from sklearn.neural_network import MLPRegressor
from scipy.stats import t
from r555 import draw, initialize, insert, solve, report, main

pairs = [(p,s) for p in range(24) for s in reversed(range(24-p))]
fits = ['fit0','fit1','fit2']
arms = ['first','balance','ratio'] + fits


def training():
    counts = np.zeros((24,24,2),dtype=int)
    for line in Path('results/r555/runs.jsonl').read_text().splitlines():
        r = json.loads(line)
        rows,d,g,_,rank = draw(r['seed'],r['trial'],1)
        pred,succ,_ = initialize(rows.tolist(),d.tolist(),g.tolist())
        for code in [None]+r['jobs']['first']['calls']:
            if code is not None:
                a,b = divmod(code//2,24)
                insert(pred,succ,a,b) if code%2 else insert(pred,succ,b,a)
            np.add.at(counts,([x.bit_count() for x in pred],[x.bit_count() for x in succ]),
                      np.column_stack((np.ones(24,int),rank[0])))
    return np.array([counts[x] for x in pairs])


def compile_table(scores):
    projected = {}
    for (p,s),v in zip(pairs,scores,strict=True):
        projected[p,s] = max(v,projected.get((p-1,s),-np.inf),projected.get((p,s+1),-np.inf))
    table = [[None]*24 for _ in range(24)]
    for i,(p,s) in enumerate(sorted(pairs,key=projected.get)):
        table[p][s] = i
    return table


def build():
    start = now()
    data = training()
    w,y = data.T
    x = np.array(pairs)/23
    log = dict(sklearn=sklearn.__version__,counts_sums=data.tolist(),extract_ns=now()-start,fits={})
    for i,key in enumerate(fits):
        start = now()
        model = MLPRegressor(hidden_layer_sizes=(16,),solver='lbfgs',max_iter=500,random_state=55611+i)
        with warnings.catch_warnings(record=True) as msgs:
            model.fit(x[w>0],y[w>0]/w[w>0]/23,sample_weight=w[w>0])
        mid = now()
        table = compile_table(model.predict(x))
        log['fits'][key] = dict(train_ns=mid-start,compile_ns=now()-mid,table=table,
                                warnings=[str(m.message) for m in msgs],
                                weights=[a.tolist() for a in model.coefs_+model.intercepts_])
    return log


def executor(log):
    tables = dict(first=None,balance=compile_table([p-s for p,s in pairs]),
                  ratio=compile_table([(p+1)/(p+s+2) for p,s in pairs]))
    tables.update({k:v['table'] for k,v in log['fits'].items()})
    def policy(rows,d,g,oracle,mode):
        return solve(rows,d,g,oracle,'first',tables[mode])
    return policy


def summary(rows,methods):
    stats = report(rows,methods)['arms']
    delta = np.array([.9*len(j['first']['calls'])-np.mean([len(j[k]['calls']) for k in fits])
                      for j in (r['jobs'] for r in rows)])
    rad = t.ppf(.975,1023)*delta.std(ddof=1)/32
    status = ('FAIL' if delta.mean()+rad<0 or any(stats[k]['correct']!=1024 for k in fits)
              else 'PASS' if delta.mean()-rad>=0 else 'UNCERTAIN')
    return dict(status=status,interval=[delta.mean()-rad,delta.mean(),delta.mean()+rad],arms=stats)


if __name__=='__main__':
    root = Path(sys.argv[1])
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    log = build()
    main(root,556,arms,executor(log),summary)
    (root/'training.json').write_text(json.dumps(log)+'\n')
