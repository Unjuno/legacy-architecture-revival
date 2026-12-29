"""Measure reuse by cumulative cold-build prefix times."""
from pathlib import Path
from time import perf_counter_ns as now
import os,json,sys,random,subprocess
import numpy as np
from scipy.stats import t
from r578 import draw,retained
from r579 import builder,ask_one

grid = [1,8,16,32,64,90,128,180]
arms = ['cached','packed']


def data(number):
    for c,seed,groups in draw(number):
        for j,(g,ranks) in enumerate(groups):
            rng = random.Random(f'extend/{seed}/{j}')
            while len(ranks)<180:
                seq = rng.sample(list(range(c))*2,2*c)
                r = [seq.index(i//2) if i%2==0 else 2*c-1-seq[::-1].index(i//2) for i in range(2*c)]
                if r not in ranks:
                    ranks.append(r)
            yield seed,j,g,ranks


def summary(rows):
    assert len(rows)==256
    result = {}
    for k,n in enumerate(grid):
        times = {}
        stats = {}
        for m in arms:
            jobs = [row[m] for row in rows]
            samples = np.array([[a[k] for a in j['times']] for j in jobs])
            times[m] = np.median(samples,axis=1).reshape(16,16).mean(axis=1)
            stats[m] = dict(typical_ns=times[m].mean(),raw_ns=samples.mean(),
                            ns=np.quantile(samples,[0,.5,1]).tolist(),
                            calls=np.mean([len(log) for j in jobs for _,log in j['answers'][:n]]),
                            bytes=np.mean([j['bytes'][k] for j in jobs]))
        delta = .95*times['cached']-times['packed']
        rad = t.ppf(1-.025/len(grid),15)*delta.std(ddof=1)/4
        stats['margin_ns'] = [delta.mean()-rad,delta.mean(),delta.mean()+rad]
        stats['status'] = ('FAIL' if delta.mean()+rad<0 or stats['packed']['calls']>=stats['cached']['calls']
                           else 'PASS' if delta.mean()-rad>=0 else 'UNCERTAIN')
        result[str(n)] = stats
    return result


def run(root):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,numpy=np.__version__,
                cpu=list(os.sched_getaffinity(0)),hardware=subprocess.getoutput("grep -m2 -E 'model name|MHz' /proc/cpuinfo"))
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    rows = []
    with (root/'runs.jsonl').open('x') as f:
        for seed,j,g,ranks in data(581):
            row = dict(seed=seed,j=j,group=g)
            rng = random.Random(f'{seed}:{j}')
            for rep in range(5):
                for m in rng.sample(arms,2):
                    start = now()
                    fn = builder(m,g,8)
                    answers,times = [],[]
                    for i,r in enumerate(ranks,1):
                        answers.append(ask_one(fn,r))
                        if i in grid:
                            times.append(now()-start)
                    if not rep:
                        row[m] = dict(times=[],answers=answers,bytes=[])
                    assert answers==row[m]['answers']
                    row[m]['times'].append(times)
                    del fn,answers
            for m in arms:
                fn = builder(m,g,8)
                for i,r in enumerate(ranks,1):
                    assert ask_one(fn,r)==row[m]['answers'][i-1]
                    if i in grid:
                        row[m]['bytes'].append(retained(fn.root) if m=='packed' else 0)
            print(json.dumps(row,separators=(',',':')),file=f)
            rows.append(row)
    report = summary(rows)
    (root/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    for n,s in report.items():
        print(n,s['status'],s['cached']['typical_ns'],s['packed']['typical_ns'],s['packed']['bytes'],s['margin_ns'])


if __name__=='__main__':
    run(Path(sys.argv[1]))
