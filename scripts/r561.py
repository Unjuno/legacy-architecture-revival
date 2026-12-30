"""Compile entropy or learned split scores into executable trees."""
from collections import Counter
from functools import cache
from pathlib import Path
from time import perf_counter_ns as now
import json,math,os,random,sys,subprocess
import numpy as np
import sklearn
from sklearn.ensemble import RandomForestRegressor
from scipy.stats import t
from r560 import orders,pairs,masks,root,branches,evaluate


def ids(s):
    while s:
        bit = s&-s
        yield bit.bit_length()-1
        s ^= bit


def labels(g):
    return [max(g,key=lambda x:tuple(x>>i&1 for i in o)) for o in orders]


def vector(q,left,right):
    u,x = left
    v,z = right
    i,j = pairs[q]
    lo,hi = sorted((u,v))
    return [u[2]+v[2],len(x&z),i%2+j%2]+lo+hi


def generate(y,model=None,samples=None):
    @cache
    def dp(s):
        if len({y[i] for i in ids(s)})==1:
            return 0
        return s.bit_count()+min(dp(a)+dp(b) for _,a,b in branches(s))

    def features(s):
        c = Counter(y[i] for i in ids(s))
        n = s.bit_count()
        entropy = n*math.log2(n)-sum(k*math.log2(k) for k in sorted(c.values()))
        return [n,len(c),entropy,max(c.values())],set(c)

    def build(s):
        if len({y[i] for i in ids(s)})==1:
            return y[next(ids(s))]
        moves = branches(s)
        vectors = []
        for q,a,b in moves:
            vectors.append(vector(q,features(a),features(b)))
            if samples is not None:
                samples.append((vectors[-1],(s.bit_count()+dp(a)+dp(b)-dp(s))/s.bit_count()))
        scores = model.predict(vectors) if model is not None else [v[0] for v in vectors]
        q,a,b = moves[min(range(len(scores)),key=scores.__getitem__)]
        return [q,build(a),build(b)]
    tree = build(root)
    dp.cache_clear()
    return tree


def execute(tree,k):
    count = 0
    while type(tree) is list:
        tree = tree[1 if masks[tree[0]]>>k&1 else 2]
        count += 1
    return tree,count


def summary(rows):
    assert len(rows)==512
    methods = ['entropy','fit0','fit1','fit2']
    costs = np.array([[r['jobs'][m]['calls']/90 for m in methods] for r in rows])
    gap = costs[:,0]-costs[:,1:].mean(axis=1)
    rad = t.ppf(.975,511)*gap.std(ddof=1)/np.sqrt(512)
    stats = {}
    for i,m in enumerate(methods):
        stats[m] = dict(mean=costs[:,i].mean())
        for key in ['build_ns','run90_ns','nodes']:
            a = [r['jobs'][m][key] for r in rows]
            stats[m][key] = [min(a),float(np.median(a)),max(a),float(np.mean(a))]
    return dict(stats=stats,interval=[gap.mean()-rad,gap.mean(),gap.mean()+rad],
                first=np.mean([r['repeat'] for r in rows])/90,opt=np.mean([r['opt'] for r in rows])/90,
                status='PASS' if gap.mean()-rad>=.02 else 'FAIL' if gap.mean()+rad<.02 else 'UNCERTAIN')


def run(out):
    out.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    start = now()
    seen = set()
    samples = []
    for line in Path('results/r560/runs.jsonl').read_text().splitlines():
        g = json.loads(line)['group']
        seen.add(tuple(sorted(g)))
        generate(labels(g),samples=samples)
    x,y = zip(*samples)
    meta = dict(sample_ns=now()-start,n=len(y),train_ns=[],sklearn=sklearn.__version__,
                python=sys.version,numpy=np.__version__,revision=subprocess.getoutput('git rev-parse HEAD'),
                hardware=subprocess.getoutput("grep -m2 -E 'model name|MHz' /proc/cpuinfo"),
                cpu=list(os.sched_getaffinity(0)))
    models = {'entropy':None}
    for i in range(3):
        start = now()
        models[f'fit{i}'] = RandomForestRegressor(n_estimators=32,min_samples_leaf=4,
            random_state=56111+i,n_jobs=1).fit(x,y)
        meta['train_ns'].append(now()-start)
    (out/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    rows = []
    with (out/'runs.jsonl').open('x') as f:
        for seed in range(56101,56105):
            rng = random.Random(seed)
            for j in range(128):
                g = rng.sample(range(64),8)
                while tuple(sorted(g)) in seen:
                    g = rng.sample(range(64),8)
                seen.add(tuple(sorted(g)))
                jobs = {}
                for m in random.Random(f'{seed}/{j}').sample(list(models),4):
                    start = now()
                    tree = generate(labels(g),models[m])
                    mid = now()
                    answers = [execute(tree,k) for k in range(90)]
                    end = now()
                    assert [a for a,_ in answers]==labels(g)
                    jobs[m] = dict(tree=tree,nodes=str(tree).count('['),build_ns=mid-start,
                                   run90_ns=end-mid,calls=sum(n for _,n in answers))
                r = dict(seed=seed,j=j,jobs=jobs,**evaluate(g))
                rows.append(r)
                print(json.dumps(r),file=f)
    result = summary(rows)
    (out/'report.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)


if __name__=='__main__':
    run(Path(sys.argv[1]))
