"""Replicate the R772 last slot with alternative inverse supervision."""
from r772 import (Path, sys, json, np, Random, masks, index, conditional, solve,
                  prepare, compile_panel, now, history, signature, sample)

targets = ['single','uniform','binary']
methods = targets+['random','scan','intersection']


def prior():
    seen = history()
    for path in Path('results/r772').glob('train*.json'):
        seen.update(map(signature,json.loads(path.read_text())['ids']))
    for path in Path('results/r772').glob('test*.jsonl'):
        seen.update(signature(json.loads(line)['ids']) for line in path.read_text().splitlines())
    assert len(seen)==5808
    return seen


def allowed(ids,prefix,bits):
    choices = (1<<126)-1
    for i in prefix:
        choices &= ~(1<<i)
    last = {}
    x,y,z = (masks[i] for i in prefix)
    for k in ids:
        code = ((x>>k)&1)+2*((y>>k)&1)+4*((z>>k)&1)
        if code in last:
            choices &= bits[index[last[code],k]]
            if not choices:
                break
        last[code] = k
    return choices


def fit(train,target):
    x = np.zeros((len(train),1352))
    y = np.zeros((len(train),126))
    for j,r in enumerate(train):
        x[j,conditional(r['ids'],r['teacher'][:3])] = 1
        if target=='single':
            y[j,r['teacher'][3]] = 1
        else:
            y[j,r['valid']] = 1/len(r['valid']) if target=='uniform' else 1
    return x.T@np.linalg.solve(x@x.T+np.eye(len(x)),y)


def choose(ids,prefix,method,models,bits,rng):
    if method=='intersection':
        a = allowed(ids,prefix,bits)
        return (a&-a).bit_length()-1
    if method=='scan':
        return next(i for i in range(126) if i not in prefix and compile_panel(ids,prefix+[i]))
    if method=='random':
        while True:
            i = rng.randrange(126)
            if i not in prefix:
                return i
    scores = models[method][conditional(ids,prefix)].sum(axis=0)
    scores[prefix] = -np.inf
    return int(scores.argmax())


def trial(ids,prefix,method,models,bits,seed):
    rng = Random(seed)
    start = now()
    i = choose(ids,prefix,method,models,bits,rng)
    proposed = now()
    table = compile_panel(ids,prefix+[i])
    checked = now()
    final = i
    if table is None:
        final = choose(ids,prefix,'intersection',models,bits,rng)
        table = compile_panel(ids,prefix+[final])
    end = now()
    assert table
    return dict(choice=i,final=final,ns=[proposed-start,checked-proposed,end-checked])


def block(size,seed,seen,support,bits,setup):
    rng = Random(size*10000+seed)
    tasks,rejected = [],[]
    sampling = teacher = 0
    for _ in range(6000):
        start = now()
        ids = sample(rng,size,1,seen)[0]
        split = now()
        panel = solve(ids,support,True)
        sampling += split-start
        teacher += now()-split
        if panel is None:
            rejected.append(ids)
        else:
            tasks.append(dict(ids=ids,teacher=panel))
        if len(tasks)==356:
            break
    assert len(tasks)==356
    start = now()
    for r in tasks:
        legal = allowed(r['ids'],r['teacher'][:3],bits)
        r['valid'] = [i for i in range(126) if legal>>i&1]
        assert r['teacher'][3] in r['valid']
        if r is tasks[255]:
            labeling = now()-start
    models,training = {},{}
    for m in targets:
        start = now()
        models[m] = fit(tasks[:256],m)
        training[m] = now()-start
    for j,r in enumerate(tasks[256:]):
        rows = {}
        for rep in range(3):
            order = methods.copy()
            rng.shuffle(order)
            for m in order:
                result = trial(r['ids'],r['teacher'][:3],m,models,bits,size*10000000+seed*100+j)
                if not rep:
                    rows[m] = result
                    result['ns'] = [result['ns']]
                else:
                    assert rows[m]['choice']==result['choice']
                    rows[m]['ns'].append(result['ns'])
        r['rows'] = rows
    return dict(size=size,seed=seed,setup_ns=setup,sampling_ns=sampling,
                teacher_ns=teacher,train_label_ns=labeling,train_ns=training,
                tasks=tasks,rejected=rejected)


if __name__=='__main__':
    seen = prior()
    t = now()
    support = prepare()
    mid = now()
    bits = [sum(1<<i for i in row) for row in support]
    setup = [mid-t,now()-mid]
    for size in [8,10]:
        for seed in range(7741,7744):
            row = block(size,seed,seen,support,bits,setup)
            with (Path(sys.argv[1])/f'{size}_{seed}.json').open('x') as f:
                print(json.dumps(row),file=f)
            print(size,seed,len(row['rejected']),flush=True)
