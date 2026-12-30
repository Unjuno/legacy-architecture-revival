"""Paired fresh process measurements on unseen R602 lemmas."""
from pathlib import Path
from time import perf_counter_ns as now
import json
import os
import random
import resource
import subprocess
import sys

import numpy as np
from scipy.stats import t
from r602 import resource as load_db, routes, digest

arms = ['shared','compiled']
sizes = [1024,8192,32768,65536]


def worker(archive,seed,arm,factory=None):
    lemmas,graph,prep = load_db(archive)
    keys = sorted(lemmas)
    random.Random(602).shuffle(keys)
    workload = random.Random(seed).sample(keys[12288:],sizes[-1])
    chunks = [workload[a:b] for a,b in zip([0]+sizes,sizes)]
    before = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    start = now()
    query = (factory(lemmas,graph,arm) if factory else
             routes(lemmas,graph,arm=='compiled')[0][arm])
    times = [now()-start]
    answers = []
    for chunk in chunks:
        answers.extend(map(query,chunk))
        times.append(now()-start)
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    record = dict(prep=prep,ns=times,rss_kib=[before,rss],output=bytes(answers).hex())
    if hasattr(query, "statistics"):
        record.update(query.statistics())
    print(json.dumps(record))


def run(root,archive):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
                numpy=np.__version__,cpu=list(os.sched_getaffinity(0)),archive=digest,
                hardware=subprocess.getoutput("grep -m2 -E 'model name|MHz' /proc/cpuinfo"))
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    with (root/'runs.jsonl').open('x') as f:
        for seed in range(60301,60309):
            row = dict(seed=seed)
            for arm in random.Random(seed+100).sample(arms,2):
                row[arm] = json.loads(subprocess.check_output([sys.executable,__file__,str(root),
                                                              str(archive),'worker',str(seed),arm]))
            print(json.dumps(row),file=f,flush=True)


def audit(root):
    rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    assert [r['seed'] for r in rows]==list(range(60301,60309))
    equal = True
    report = {}
    totals = {}
    for arm in arms:
        for row in rows:
            rec = row[arm]
            output = bytes.fromhex(rec['output'])
            assert len(output)==sizes[-1] and max(output)<32
            equal &= rec['output']==row['shared']['output']
            assert min(np.diff(rec['ns']))>0 and min(rec['prep'])>0
        a = totals[arm] = np.array([r[arm]['ns'] for r in rows])/1e6
        rss = np.array([r[arm]['rss_kib'] for r in rows])
        prep = np.array([r[arm]['prep'] for r in rows])/1e6
        report[arm] = dict(mean_ms=a.mean(0).tolist(),range_ms=np.quantile(a,[0,.5,1],axis=0).tolist(),
                           peak_kib=np.quantile(rss,[0,.5,1],axis=0).tolist(),prep_ms=prep.mean(0).tolist())
        print(arm,a.mean(0),np.median(rss,axis=0),prep.mean(0))
    delta = totals['shared']-totals['compiled']
    radius = t.ppf(.975,7)*delta.std(0,ddof=1)/np.sqrt(8)
    ci = np.stack([delta.mean(0)-radius,delta.mean(0),delta.mean(0)+radius],axis=1)
    report['saving_ms'] = ci.tolist()
    report['status'] = 'FAIL' if not equal or ci[-1,2]<=0 else 'PASS' if ci[-1,0]>0 else 'UNCERTAIN'
    print(report['status'],ci)
    path = root/'report.json'
    if path.exists():
        assert report==json.loads(path.read_text())
    else:
        path.write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    root,archive = map(Path,sys.argv[1:3])
    if sys.argv[3:4]==['worker']:
        worker(archive,int(sys.argv[4]),sys.argv[5])
    else:
        if sys.argv[3:]!=['check']:
            run(root,archive)
        audit(root)
