"""Route concentrated removals to a grouped scan. Warm phase only."""
from collections import Counter,defaultdict
from pathlib import Path
import json
import os
import random
import subprocess
import sys
from time import perf_counter_ns as now

import numpy as np
import scipy
from scipy.stats import t
from r613 import cuts, hub_cuts, grouped, load_db, digest

arms = ['list','group','route']
seeds = range(61401,61425)


def remove(children,changes,arm):
    if arm=='route':
        arm = 'group' if 8*len({ps[i] for _,ps,i in changes})<=len(changes) else 'list'
    if arm=='group':
        grouped(children,changes)
    else:
        for u,ps,i in changes:
            children[ps[i]].remove(u)
    return arm


def run(root,archive):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    _,graph,_ = load_db(archive)
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
                numpy=np.__version__,scipy=scipy.__version__,archive=digest,cpu=list(os.sched_getaffinity(0)),
                hardware=subprocess.getoutput("grep -m2 -E 'model name|MHz' /proc/cpuinfo"))
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    children = defaultdict(list)
    for u,parents in graph.items():
        for p in parents:
            children[p].append(u)
    with (root/'runs.jsonl').open('x') as f:
        for seed in seeds:
            rng = random.Random(seed)
            for regime,make in rng.sample([('uniform',cuts),('hub',hub_cuts)],2):
                changes = make(graph,seed)[1]
                mask = {u:i for u,ps,i in changes}
                touched = {ps[i] for u,ps,i in changes}
                assert len(mask)==512
                expected = {p:[] for p in touched}
                for u,parents in graph.items():
                    for i,p in enumerate(parents):
                        if p in expected and mask.get(u)!=i:
                            expected[p].append(u)
                row = dict(seed=seed,regime=regime,parents=len(touched))
                for _ in range(9):
                    for arm in rng.sample(arms,3):
                        trial = {p:children[p].copy() for p in touched}
                        start = now()
                        choice = remove(trial,changes,arm)
                        elapsed = now()-start
                        assert trial==expected
                        if arm=='route':
                            row['choice'] = choice
                        row.setdefault(arm,[]).append(elapsed)
                print(json.dumps(row),file=f,flush=True)


def audit(root):
    rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    records = {(r['seed'],r['regime']):r for r in rows}
    assert len(records)==len(rows)==48
    for r in rows:
        assert r['choice']==('group' if r['parents']<=64 else 'list')
    report = dict(choices=dict(Counter(r['choice'] for r in rows)))
    means = {}
    for arm in arms:
        raw = np.array([[records[s,k][arm] for k in ['uniform','hub']] for s in seeds])/1e6
        assert raw.shape==(24,2,9) and raw.min()>0
        mid = np.median(raw,axis=2)
        means[arm] = mid.mean(1)
        report[arm] = dict(mean_ms=mid.mean(0).tolist(),range_ms=np.quantile(raw,[0,.5,1],axis=(0,2)).tolist())
    bounds = []
    for arm in arms[:2]:
        delta = 1-means['route']/means[arm]
        rad = t.ppf(.9875,23)*delta.std(ddof=1)/np.sqrt(24)
        bounds.append([delta.mean()-rad,delta.mean(),delta.mean()+rad])
        report[arm]['saving'] = bounds[-1]
    report['status'] = ('PASS' if min(v[0] for v in bounds)>=.10 else
                        'FAIL' if min(v[2] for v in bounds)<.10 else 'UNCERTAIN')
    print(json.dumps(report))
    path = root/'report.json'
    if path.exists():
        assert json.loads(path.read_text())==report
    else:
        path.write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    root,archive = map(Path,sys.argv[1:3])
    if sys.argv[3:]!=['check']:
        run(root,archive)
    audit(root)
