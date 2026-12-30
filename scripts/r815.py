"""Size-conditioned offline generators with identical executable output format."""
from time import perf_counter_ns as now
from r814 import (Path,sys,json,np,fixed,fixed_run,measure,paired,vertices,anchors,
                  sizes,tasks,decode,replay)
from check_r814 import analyze

builders = ('pooled','scaled','assisted','direct')
arms = (*fixed,*builders)
domain = [(*key,v) for key in tasks for v in vertices]


def stream():
    return paired(first=81501,vertices=vertices)


def features(keys,seed):
    x = np.array([[(d-16)/2,(n-4.5)/1.5,2*b/n-1,(v-64)/32,1] for d,n,b,v in keys])
    w = np.random.default_rng(seed).standard_normal((5,16))
    return np.column_stack((np.ones(len(keys)),np.tanh(x@w)))


def predict(costs,direct):
    y = np.array(list(costs.values()))
    y = np.eye(3)[y.argmin(2)] if direct else y/y.mean()
    predictions,residuals = [],[]
    for seed in (11,22,33):
        x = features(costs,seed)
        a = x.T@x+.01*np.eye(x.shape[1])
        b = x.T@y.reshape(len(x),12)
        w = np.linalg.solve(a,b)
        residual = float(np.abs(a@w-b).max())
        if not residual<1e-8:
            raise ArithmeticError(residual)
        residuals.append(residual)
        predictions.append(features(domain,seed)@w)
    scores = np.mean(predictions,0).reshape(len(domain),4,3)
    return (-scores if direct else scores),residuals


def validate(table):
    if set(table)!=set(domain):
        raise ValueError('unexpected domain')
    for rows in table.values():
        if len(rows)!=4 or any(len(row)!=4 or not set(row)<=set(fixed) for row in rows):
            raise ValueError('invalid routing slots')


def fit(log=None):
    start = now()
    costs = anchors()
    stats = dict(load_ns=now()-start)
    table = {key:[] for key in domain}
    for m in builders:
        start = now()
        if m in ('pooled','scaled'):
            scores = []
            for d,n,b,v in domain:
                a,c = costs[d,n,b,32],costs[d,n,b,96]
                scores.append((a+c)/2 if m=='pooled' else ((96-v)*a+(v-32)*c)/64)
        else:
            scores,stats[m+'_residuals'] = predict(costs,m=='direct')
        for key,score in zip(domain,scores,strict=True):
            table[key].append(decode(score))
        stats[m+'_ns'] = now()-start
    start = now()
    validate(table)
    stats['validation_ns'] = now()-start
    if log is not None:
        log.append(stats)
    return table


def choose(m,g,o,q,table):
    key = (round(sum(map(len,g.values()))/len(g)),len(o),sum(len(g[u])>16 for u in o.values()),len(g))
    return table[key][builders.index(m)][sizes.index(len(q))]


def execute(m,g,o,q,table):
    if m not in fixed:
        m = choose(m,g,o,q,table)
    return fixed_run(m,g,o,q,table)


if __name__=='__main__':
    root = Path(sys.argv[1])
    if '--check' in sys.argv:
        records = replay(root,fit,stream,execute,choose,arms)
        result = analyze(root,records,arms,815)
        with (root/'summary.json').open('x') as f:
            print(json.dumps(result,indent=2),file=f)
    else:
        log = []
        measure(root,lambda:fit(log),stream,execute,arms,815)
        with (root/'construction.json').open('x') as f:
            print(json.dumps(log,indent=2),file=f)
