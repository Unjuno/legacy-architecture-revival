"""Autoregressive panel synthesis with the R770 exact verifier fallback."""
import numpy as np
from itertools import combinations
from r769 import (masks, index, features, greedy, compile_panel, all_ids,
                  static_ns, maps, json, Path, sys, Random, now)
from r770 import solve, prepare
from r771 import prior

modes = ['rare','first','full','short','marginal','joint']


def signature(ids):
    return min(tuple(sorted(p[k] for k in ids)) for p in maps)


def history():
    seen = prior()
    for line in Path('results/r771/runs.jsonl').read_text().splitlines():
        seen.add(signature(json.loads(line)['ids']))
    assert len(seen)==2136
    return seen


def sample(rng,size,n,seen):
    tasks = []
    while len(tasks)<n:
        ids = sorted(rng.sample(range(35),size))
        key = signature(ids)
        if key not in seen:
            tasks.append(ids)
            seen.add(key)
    return tasks


def conditional(ids,prefix):
    code = {k:sum(((masks[i]>>k)&1)<<j for j,i in enumerate(prefix)) for k in ids}
    return (features(ids)+[631+i for i in prefix]+
            [757+index[a,b] for a,b in combinations(ids,2) if code[a]==code[b]])


def fit(train, joint):
    models = []
    for slot in range(4 if joint else 1):
        x = np.zeros((len(train),1352 if joint else 631))
        y = np.zeros((len(train),126))
        for j,(ids,panel) in enumerate(train):
            if joint:
                x[j,conditional(ids,panel[:slot])] = 1
                y[j,panel[slot]] = 1
            else:
                x[j,features(ids)] = 1
                y[j,panel] = 1
        models.append(x.T@np.linalg.solve(x@x.T+np.eye(len(train)),y))
    return models


def propose(ids,mode,models,support):
    if mode=='rare':
        return solve(ids,support,True)
    if mode=='first':
        return solve(ids,support,True,first_only=True)
    if mode=='full':
        return greedy(ids,all_ids)
    if mode=='joint':
        panel = []
        for weights in models['joint']:
            scores = weights[conditional(ids,panel)].sum(axis=0)
            scores[panel] = -np.inf
            panel.append(int(scores.argmax()))
        return panel
    ranks = (-models['marginal'][0][features(ids)].sum(axis=0)).argsort(kind='stable').tolist()
    return greedy(ids,ranks[:16]) if mode=='short' else ranks[:4]


def trial(ids,mode,models,support):
    start = now()
    panel = proposal = propose(ids,mode,models,support)
    built = now()
    table = compile_panel(ids,panel)
    first = table is not None
    checked = now()
    if not first and mode!='rare':
        panel = solve(ids,support,True)
        table = compile_panel(ids,panel)
    end = now()
    return dict(proposal=proposal,first=first,panel=panel,table=table,
                ns=[built-start,checked-built,end-checked])


def run(root):
    seen = history()
    start = now()
    support = prepare()
    setup = now()-start
    for size in [8,10]:
        for seed in range(7721,7724):
            rng = Random(size*10000+seed)
            start = now()
            tasks = sample(rng,size,512,seen)
            sampled = now()
            labels = [solve(ids,support,True) for ids in tasks]
            train = [(ids,p) for ids,p in zip(tasks,labels) if p is not None]
            assert all(compile_panel(ids,p) for ids,p in train)
            taught = now()
            models = {'marginal':fit(train,False)}
            fitted = now()
            models['joint'] = fit(train,True)
            end = now()
            log = dict(size=size,seed=seed,ids=tasks,labels=labels,static_ns=static_ns,
                       support_ns=setup,ns=[sampled-start,taught-sampled,fitted-taught,end-fitted],
                       bytes={m:sum(w.nbytes for w in ws) for m,ws in models.items()})
            with (root/f'train{size}_{seed}.json').open('x') as f:
                print(json.dumps(log),file=f)
            with (root/f'test{size}_{seed}.jsonl').open('x') as f:
                for ids in sample(rng,size,100,seen):
                    rows = {}
                    for rep in range(3):
                        order = modes.copy()
                        rng.shuffle(order)
                        for mode in order:
                            row = trial(ids,mode,models,support)
                            if not rep:
                                rows[mode] = row
                                row['ns'] = [row['ns']]
                            else:
                                assert row['panel']==rows[mode]['panel']
                                rows[mode]['ns'].append(row['ns'])
                    print(json.dumps(dict(ids=ids,rows=rows)),file=f)
            print(size,seed,len(train),flush=True)


if __name__=='__main__':
    run(Path(sys.argv[1]))
