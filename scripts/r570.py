"""Five paired rounds with identical order samples and retained tails."""
import json,random,sys,os,subprocess
from pathlib import Path
from time import perf_counter_ns as now
import numpy as np
from scipy.stats import t
from r567 import synth,execute,calls,setup
from r569 import train,draw

arms = ['binary','combined','screen','all']


def summary(rows,meta,methods):
    assert len(rows)==512
    stats,typical = {},{}
    for m in methods:
        costs = []
        for r in rows:
            job = r['jobs'][m]
            assert job['tree']==r['jobs']['all']['tree']
            assert len(job['rounds'])==5
            assert job['rounds'][0]==[job['build_ns'],job['run_ns']]
            costs.append([a+b for a,b in job['rounds']])
        extra = (meta['setup_ns']+meta[m]['ns'])/10000
        typical[m] = np.median(costs,axis=1)+extra
        stats[m] = dict(typical_ns=typical[m].mean(),mean_ns=np.mean(costs)+extra,
                        online_ns=np.quantile(costs,[0,.5,.95,1]).tolist())
    delta = .95*typical['binary']-typical['combined']
    rad = t.ppf(.975,511)*delta.std(ddof=1)/np.sqrt(512)
    return dict(stats=stats,interval_ns=[delta.mean()-rad,delta.mean(),delta.mean()+rad],
                status='PASS' if delta.mean()-rad>=0 else 'FAIL' if delta.mean()+rad<0 else 'UNCERTAIN')


def run(root):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,numpy=np.__version__,
                cpu=list(os.sched_getaffinity(0)),hardware=subprocess.getoutput("grep -m2 -E 'model name|MHz' /proc/cpuinfo"))
    start = now()
    ctx = setup()
    meta['setup_ns'] = now()-start
    policies = {}
    for m in arms:
        start = now()
        _,policies[m] = train([],ctx,m)
        meta[m] = dict(ns=now()-start,entries=0)
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    rows = []
    with (root/'runs.jsonl').open('x') as f:
        for seed,j,g in list(draw(570))[128:]:
            rng = random.Random(f'{seed}/{j}')
            ks = rng.sample(range(2520),90)
            jobs = {}
            for i in range(5):
                for m in rng.sample(arms,len(arms)):
                    start = now()
                    tree,_ = synth(g,ctx,m,{},choose=policies[m])
                    mid = now()
                    answers = [execute(tree,k,ctx) for k in ks]
                    end = now()
                    if not jobs:
                        expected = answers
                    assert answers==expected
                    if not i:
                        jobs[m] = dict(tree=tree,calls=calls(tree,ctx[3],ctx),hits=[0,0],
                                       build_ns=mid-start,run_ns=end-mid,rounds=[])
                    assert tree==jobs[m]['tree']
                    jobs[m]['rounds'].append([mid-start,end-mid])
            rows.append(dict(seed=seed,j=j,group=g,jobs=jobs))
            print(json.dumps(rows[-1]),file=f)
    result = summary(rows,meta,arms)
    (root/'report.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)


if __name__=='__main__':
    if sys.argv[2:]==['check']:
        from check_r567 import audit
        audit(Path(sys.argv[1]),570,arms,train,draw,summary)
    else:
        run(Path(sys.argv[1]))
