"""Offline generation of a four-slot cold traversal policy per workload family."""
from statistics import median
from time import perf_counter_ns as now
from r807 import (Path,sys,json,np,panel,measure,run,fixed,replay,analyze,
                  choose as baseline)
from r798 import sizes

counts = range(1,8,2)
tasks = [(d,b) for d in (14,18) for b in counts]
builders = ('linear','assisted','direct')
arms = (*fixed,'count','sum',*builders)


def validate(table):
    if set(table)!=set(tasks):
        raise ValueError('unexpected domain')
    for outputs in table.values():
        if len(outputs)!=3 or any(len(row)!=4 or any(m not in fixed for m in row)
                                  for row in outputs):
            raise ValueError('invalid traversal slots')


def features(keys):
    return np.array([[(d-16)/2,(b-4)/4] for d,b in keys])


def fit(log=None):
    from sklearn.neural_network import MLPRegressor
    start = now()
    data = Path(__file__).resolve().parents[1]/'results/r807/runs.jsonl'
    rows = list(map(json.loads,data.read_text().splitlines()))
    anchors = [(d,b) for d in (14,18) for b in range(0,9,2)]
    costs = {}
    for d,b in anchors:
        subset = [r for r in rows if r['key'][1:4]==[d,8,b]]
        assert len(subset)==32
        costs[d,b] = np.mean([[[median(r[str(k)][m]) for m in fixed]
                               for k in sizes] for r in subset],axis=0)
    timing = dict(load_ns=now()-start)
    table = {key:[] for key in tasks}
    for method in builders:
        start = now()
        if method=='linear':
            values = np.array([(costs[d,b-1]+costs[d,b+1])/2 for d,b in tasks])
        else:
            y = np.array(list(costs.values()))
            if method=='direct':
                y = np.eye(3)[y.argmin(2)]
            else:
                y /= y.mean()
            predictions = []
            for seed in (11,22,33):
                model = MLPRegressor(hidden_layer_sizes=(16,),activation='tanh',solver='lbfgs',
                                     alpha=.01,max_iter=500,random_state=seed)
                model.fit(features(anchors),y.reshape(10,12))
                predictions.append(model.predict(features(tasks)).reshape(8,4,3))
            values = np.mean(predictions,axis=0)
        if not np.isfinite(values).all():
            raise ValueError('nonfinite score')
        decoded = values.argmax(2) if method=='direct' else values.argmin(2)
        for key,slots in zip(tasks,decoded,strict=True):
            table[key].append([fixed[i] for i in slots])
        timing[method+'_ns'] = now()-start
    start = now()
    validate(table)
    timing['validation_ns'] = now()-start
    if log is not None:
        log.append(timing)
    return table


def choose(m,g,o,q,table):
    if m not in builders:
        return baseline(m,g,o,q,table)
    d = round(sum(map(len,g.values()))/len(g))
    b = sum(len(g[u])>16 for u in o.values())
    return table[d,b][builders.index(m)][sizes.index(len(q))]


def execute(m,g,o,q,table):
    if m not in fixed:
        m = choose(m,g,o,q,table)
    return run(m,g,o,q,table)


def stream():
    return panel(80801,counts)


if __name__=='__main__':
    root = Path(sys.argv[1])
    if '--check' in sys.argv:
        records = replay(root,fit,stream,execute,choose,arms)
        result = analyze(records,arms,808,counts,arms[:-1],1.05)
        with (root/'summary.json').open('x') as f:
            print(json.dumps(result,indent=2),file=f)
    else:
        log = []
        measure(root,lambda:fit(log),stream,execute,arms,808)
        with (root/'construction.json').open('x') as f:
            print(json.dumps(log,indent=2),file=f)
