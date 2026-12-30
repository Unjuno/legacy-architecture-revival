"""Select a continuation from observed packed-tree growth."""
from pathlib import Path
from statistics import median
from time import perf_counter_ns as now
import os,sys,json,random,subprocess
import numpy as np
from scipy.stats import t
from r581 import grid,draw,builder,ask_one

arms = ['cached','packed','always','rule','learned']


def nodes(answers):
    return len({tuple(log[:k]) for _,log in answers[:16] for k in range(len(log)+1)})


def fit():
    rows = list(map(json.loads,Path('results/r581/runs.jsonl').read_text().splitlines()))
    start = now()
    a,b = grid.index(16),grid.index(90)
    samples = []
    cost = 0
    for r in rows:
        packed,scan = r['packed']['times'],r['cached']['times']
        cost += sum(t[b] for t in packed+scan)
        stay = median(t[b] for t in packed)
        switch = median(t[a] for t in packed)+74*median(t[b] for t in scan)/90
        samples.append((nodes(r['packed']['answers']),stay,switch))
    candidates = sorted({0}|{n for n,_,_ in samples})
    threshold = min(candidates,key=lambda k:sum(x if n<=k else y for n,x,y in samples))
    return dict(threshold=threshold,fit_ns=now()-start,label_ns=cost)


def decide(g,ranks,m,threshold):
    fn = builder('cached' if m=='cached' else 'packed',g,8)
    first = [ask_one(fn,r) for r in ranks[:16]]
    change = m=='always' or (m=='rule' and fn.size()>128) or (m=='learned' and fn.size()>threshold)
    if change:
        fn = builder('cached',g,8)
    return first+[ask_one(fn,r) for r in ranks[16:]],change


def summary(rows,meta):
    assert len(rows)==256
    times,stats = {},{}
    for m in arms:
        jobs = [r[m] for r in rows]
        samples = np.array([j['ns'] for j in jobs])
        times[m] = np.median(samples,axis=1).reshape(16,16).mean(axis=1)
        stats[m] = dict(typical_ns=times[m].mean(),raw_ns=samples.mean(),
                        ns=np.quantile(samples,[0,.5,1]).tolist(),switches=sum(j['change'] for j in jobs),
                        calls=np.mean([len(log) for r in rows for _,log in reconstruct(r,m)]))
    result = dict(stats=stats)
    for name,charge in [('charged',(meta['label_ns']+meta['fit_ns'])/10000),('sunk',0)]:
        margins = {}
        for m in arms[:2]:
            d = .95*times[m]-times['learned']-charge
            rad = t.ppf(.9875,15)*d.std(ddof=1)/4
            margins[m] = [d.mean()-rad,d.mean(),d.mean()+rad]
        result[name] = dict(mean_ns=times['learned'].mean()+charge,margin_ns=margins,
                            status='FAIL' if any(v[2]<0 for v in margins.values()) else
                            'PASS' if all(v[0]>=0 for v in margins.values()) else 'UNCERTAIN')
    return result


def reconstruct(row,m):
    if m in arms[:2]:
        return row[m]['answers']
    return row['packed']['answers'][:16]+row['cached' if row[m]['change'] else 'packed']['answers'][16:]


def run(root):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    meta = fit()
    meta.update(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,numpy=np.__version__,
                cpu=list(os.sched_getaffinity(0)),hardware=subprocess.getoutput("grep -m2 -E 'model name|MHz' /proc/cpuinfo"))
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    rows = []
    with (root/'runs.jsonl').open('x') as f:
        for _,seed,data in draw(583):
            rng = random.Random(seed)
            for j,(g,ranks) in enumerate(data):
                row = dict(seed=seed,j=j,group=g)
                for rep in range(5):
                    traces = {}
                    for m in rng.sample(arms,len(arms)):
                        start = now()
                        answers,change = decide(g,ranks,m,meta['threshold'])
                        elapsed = now()-start
                        traces[m] = answers
                        if rep==0:
                            row[m] = dict(ns=[],change=change)
                            if m in arms[:2]:
                                row[m]['answers'] = answers
                        assert change==row[m]['change']
                        row[m]['ns'].append(elapsed)
                    assert all(traces[m]==reconstruct(row,m) for m in arms)
                print(json.dumps(row,separators=(',',':')),file=f)
                rows.append(row)
    result = summary(rows,meta)
    (root/'report.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)


if __name__=='__main__':
    run(Path(sys.argv[1]))
