"""Frozen random features and checked linear readouts on R804 timings."""
from itertools import product
from r808 import Path,sys,now,median,json,np,measure,run,builders,fixed,sizes,replay
from r804 import workloads
from r805 import choose as prior

arms = (*fixed,'count','single',*builders)
anchors = list(product((14,18),(2,8),(0,1)))
tasks = list(product((14,18),(3,6),(0,1)))


def stream():
    for (seed,d,n,h,t),g,o,q in workloads(80901):
        if n==8:
            for count in (3,6):
                yield (seed,d,count,h,t),g,{i:o[i] for i in range(count)},q


def features(keys,seed):
    x = np.array([[(d-16)/2,(n-5)/3,2*h-1,1] for d,n,h in keys])
    weights = np.random.default_rng(seed).standard_normal((4,16))
    return np.column_stack((np.ones(len(keys)),np.tanh(x@weights)))


def predict(y,seed,anchors=anchors,tasks=tasks):
    x = features(anchors,seed)
    a = x.T@x+.01*np.eye(x.shape[1])
    b = x.T@y.reshape(len(x),12)
    w = np.linalg.solve(a,b)
    residual = float(np.abs(a@w-b).max())
    if not residual<1e-8:
        raise ArithmeticError(residual)
    return (features(tasks,seed)@w).reshape(len(tasks),4,3),residual


def validate(table,tasks=tasks):
    if set(table)!=set(tasks):
        raise ValueError('domain')
    for outputs in table.values():
        if len(outputs)!=3 or any(len(row)!=4 or any(m not in fixed for m in row)
                                  for row in outputs):
            raise ValueError('action')


def fit(log=None):
    start = now()
    path = Path(__file__).resolve().parents[1]/'results/r804/runs.jsonl'
    rows = list(map(json.loads,path.read_text().splitlines()))
    costs = {}
    for key in anchors:
        group = [r for r in rows if tuple(r['key'][1:4])==key]
        assert len(group)==32
        costs[key] = np.mean([[[median(r[str(k)][m]) for m in fixed]
                               for k in sizes] for r in group],axis=0)
    return build(costs,tasks,tasks,interpolate,now()-start,log)


def interpolate(costs,d,n,h):
    return ((8-n)*costs[d,2,h]+(n-2)*costs[d,8,h])/6


def build(costs,keys,inputs,linear,load_ns,log):
    anchors = list(costs)
    stats = dict(load_ns=load_ns)
    table = {key:[] for key in keys}
    for method in builders:
        start = now()
        if method=='linear':
            scores = np.array([linear(costs,*x) for x in inputs])
        else:
            y = np.array(list(costs.values()))
            y = np.eye(3)[y.argmin(2)] if method=='direct' else y/y.mean()
            predictions,residuals = zip(*(predict(y,s,anchors,inputs) for s in (11,22,33)))
            stats[method+'_residuals'] = residuals
            scores = np.mean(predictions,axis=0)
        if not np.isfinite(scores).all():
            raise ValueError('score')
        actions = scores.argmax(2) if method=='direct' else scores.argmin(2)
        for key,slots in zip(keys,actions,strict=True):
            table[key].append([fixed[i] for i in slots])
        stats[method+'_ns'] = now()-start
    start = now()
    validate(table,keys)
    stats['validation_ns'] = now()-start
    if log is not None:
        log.append(stats)
    return table


def choose(m,g,o,q,table):
    if m=='count':
        return 'cold_r' if len(o)==6 else 'selected'
    if m=='single':
        return prior(m,g,o,q,table)
    key = (round(sum(map(len,g.values()))/len(g)),len(o),int(len(g[next(iter(o.values()))])>16))
    return table[key][builders.index(m)][sizes.index(len(q))]


def execute(m,g,o,q,table):
    if m not in fixed:
        m = choose(m,g,o,q,table)
    return run(m,g,o,q,table)


if __name__=='__main__':
    root = Path(sys.argv[1])
    log = []
    measure(root,lambda:fit(log),stream,execute,arms,809)
    with (root/'construction.json').open('x') as f:
        print(json.dumps(log,indent=2),file=f)
