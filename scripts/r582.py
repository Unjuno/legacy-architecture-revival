"""Offline tree selection using only the eight input words."""
from pathlib import Path
from time import perf_counter_ns as now
from itertools import combinations
from statistics import median
import os,sys,json,random,subprocess
import numpy as np
import sklearn
from sklearn.tree import DecisionTreeRegressor
from scipy.stats import t
from r581 import grid,arms,draw,builder,ask_one

fits = ['fit0','fit1','fit2']
methods = arms+['stump']+fits


def features(g):
    head = 0x5555
    counts = sorted(x.bit_count() for x in g)
    heads = sorted((x&head).bit_count() for x in g)
    lost = set()
    conflict = 0
    for x,y in combinations(g,2):
        diff = x^y
        minimal = diff&~((diff&head)<<1)
        a,b = (minimal&x).bit_count(),(minimal&y).bit_count()
        if not a:
            lost.add(x)
        if not b:
            lost.add(y)
        conflict += a*b
    return [*counts,*heads,len(set(x&head for x in g)),len(lost),conflict]


def export(tree,k=0):
    if tree.children_left[k]==-1:
        return 'packed' if tree.value[k,0,0]>0 else 'cached'
    return [int(tree.feature[k]),float(tree.threshold[k]),
            export(tree,tree.children_left[k]),export(tree,tree.children_right[k])]


def select(tree,g):
    x = features(g)
    while type(tree) is list:
        i,v,l,r = tree
        tree = l if x[i]<=v else r
    return tree


def train():
    rows = list(map(json.loads,Path('results/r581/runs.jsonl').read_text().splitlines()))
    k = grid.index(90)
    labels = [[[a[k] for a in r[m]['times']] for m in arms] for r in rows]
    prep = dict(label_ns=sum(sum(a)+sum(b) for a,b in labels),models={})
    start = now()
    x = [features(r['group']) for r in rows]
    y = [median(a)-median(b) for a,b in labels]
    prep['features_ns'] = now()-start
    for i,m in enumerate(fits+['stump']):
        start = now()
        model = DecisionTreeRegressor(max_depth=1 if m=='stump' else 3,
            min_samples_leaf=16,random_state=58221+i).fit(x,y)
        mid = now()
        tree = export(model.tree_)
        prep['models'][m] = dict(tree=tree,fit_ns=mid-start,export_ns=now()-mid)
        assert [select(tree,r['group']) for r in rows]==['packed' if v>0 else 'cached' for v in model.predict(x)]
    return prep


def summary(rows,prep):
    assert len(rows)==256
    costs,offline,stats = {},{},{}
    for m in methods:
        jobs = [row[m] for row in rows]
        costs[m] = np.array([median(j['ns']) for j in jobs])
        offline[m] = 0
        if m not in arms:
            model = prep['models'][m]
            offline[m] = prep['label_ns']+prep['features_ns']+model['fit_ns']+model['export_ns']
        stats[m] = dict(offline_ns=offline[m],typical_ns=costs[m].mean(),
                        ns=np.quantile([v for j in jobs for v in j['ns']],[0,.5,1]).tolist(),
                        packed=sum(j['choice']=='packed' for j in jobs),
                        calls=np.mean([len(log) for r in rows for _,log in r[r[m]['choice']]['answers']]))
    oracle = np.minimum(costs['cached'],costs['packed'])
    result = dict(stats=stats,diagnostic_ns=oracle.mean())
    for n in [10000,1000000,None]:
        candidate = np.mean([costs[m]+(offline[m]/n if n else 0) for m in fits],axis=0)
        margins = {}
        for m in arms:
            delta = (.95*costs[m]-candidate).reshape(16,16).mean(axis=1)
            rad = t.ppf(.9875,15)*delta.std(ddof=1)/4
            margins[m] = [delta.mean()-rad,delta.mean(),delta.mean()+rad]
        status = 'FAIL' if min(a[2] for a in margins.values())<0 else 'PASS' if min(a[0] for a in margins.values())>=0 else 'UNCERTAIN'
        result[str(n) if n else 'sunk'] = dict(mean_ns=candidate.mean(),margin_ns=margins,status=status)
    return result


def run(root):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    prep = train()
    prep.update(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,numpy=np.__version__,
                sklearn=sklearn.__version__,cpu=list(os.sched_getaffinity(0)),
                hardware=subprocess.getoutput("grep -m2 -E 'model name|MHz' /proc/cpuinfo"))
    (root/'meta.json').write_text(json.dumps(prep,indent=2)+'\n')
    rows = []
    with (root/'runs.jsonl').open('x') as f:
        for _,seed,data in draw(582):
            rng = random.Random(seed)
            for j,(g,ranks) in enumerate(data):
                row = dict(group=g,seed=seed,j=j)
                answers = {}
                for rep in range(5):
                    for m in rng.sample(methods,len(methods)):
                        start = now()
                        choice = m if m in arms else select(prep['models'][m]['tree'],g)
                        fn = builder(choice,g,8)
                        output = [ask_one(fn,r) for r in ranks]
                        elapsed = now()-start
                        if not rep:
                            row[m] = dict(choice=choice,ns=[])
                        assert row[m]['choice']==choice
                        row[m]['ns'].append(elapsed)
                        assert answers.setdefault(choice,output)==output
                        del fn,output
                for m in arms:
                    row[m]['answers'] = answers[m]
                print(json.dumps(row,separators=(',',':')),file=f)
                rows.append(row)
    result = summary(rows,prep)
    (root/'report.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)


if __name__=='__main__':
    run(Path(sys.argv[1]))
