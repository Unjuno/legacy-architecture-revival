"""Check paired R237 executions and bootstrap the fastest teacher."""
import json
from pathlib import Path
import sys
import random

import numpy as np

root = Path(sys.argv[1])
base = root
scores = list(map(json.loads,(base/'scores.jsonl').open()))
assert len(scores)==768
arms = 'DIPAGC'
report = {}
all_times = []
gates = []
repeats = []
for i,seed in enumerate(range(23701,23704)):
    group = scores[i*256:i*256+256]
    peaks = json.load(open(root/f'{seed}.peak'))+json.load(open(root/'repeat'/f'{seed}.peak'))
    runs = list(map(json.loads,open(root/'repeat'/f'{seed}.jsonl')))
    refs = list(map(json.loads,open(base/f'{seed}.jsonl')))
    times = []
    for r,ref,s in zip(runs,refs,group,strict=True):
        key = r['key']
        assert key==ref['key']==s['key']
        rng = random.Random(key+700000000)
        order = rng.sample(arms,6)
        assert [a for a,t in r['samples']]==sum([order[j:]+order[:j] for j in range(6)],[])
        task = []
        for a in arms:
            k = 'A' if a in 'IP' else a
            assert r['outputs'][a]==ref['outputs'][k]
            values = [v for label,v in r['samples'] if label==a]
            assert len(values)==6 and min(values)>0
            task.append(np.mean(values)/16)
        times.append(task)
    times = np.array(times)
    primary = np.array([[s[a][1] for a in arms] for s in group])
    repeats.append(np.stack([primary,times]))
    times = (primary+times)/2
    all_times.append(times)
    ix = np.random.default_rng(seed).integers(256,size=(10000,256))
    draws = times[ix].sum(1)
    block = report[seed] = {}
    for j,a in enumerate(arms):
        mem = [v for k,v in peaks if k==a]
        assert len(mem)==6 and min(mem)>0
        block[a] = dict(mean_us=times[:,j].mean()/1000,peak_KiB=np.median(mem),
                        task_us=np.percentile(times[:,j]/1000,[0,50,100]).tolist())
    flags = []
    d,t,c = np.array([[s[a][0] for s in group] for a in 'DAC'])
    for label,v,cut in [('quality',t,.95),('gain',t-d,0),('transfer',c-t,-.01)]:
        lo,hi = np.quantile(v[ix].mean(1),[.00625,.99375])
        block[label] = [v.mean(),lo,hi]
        good = lo>cut if label=='gain' else lo>=cut
        bad = hi<=cut if label=='gain' else hi<cut
        flags.append(1 if good and lo<hi else -1 if bad else 0)
    lo,hi = np.quantile(draws[:,5]/draws[:,1:5].min(1),[.00625,.99375])
    block['fastest'] = min('IPAG',key=lambda a:block[a]['mean_us'])
    block['ratio'] = [times[:,5].mean()/times[:,1:5].mean(0).min(),lo,hi]
    flags.extend([1 if lo<hi<=.5 else -1 if lo>.5 else 0,
                  1 if block['C']['peak_KiB']<=min(block[a]['peak_KiB'] for a in 'IPAG') else -1,1])
    block['checks'] = flags
    gates.append(flags)
    print(seed,block['fastest'],block['ratio'],flags,[block[a]['peak_KiB'].item() for a in arms])
gates = np.array(gates)
report['H2'] = 'PASS' if np.all(gates==1) else 'FAIL' if np.any(np.all(gates==-1,axis=0)) else 'UNCERTAIN'
times = np.concatenate(all_times)
for name,subset in [('all',times),('majority',times[[bool(s['dominant']) for s in scores]]),
                    ('unresolved',times[[not s['dominant'] for s in scores]])]:
    report[name] = dict(n=len(subset),mean_us=dict(zip(arms,subset.mean(0)/1000)))
    print(name,report[name])
report['speed'] = sum(report[s][report[s]['fastest']]['mean_us'] for s in range(23701,23704))/3/report['all']['mean_us']['C']
means = np.stack(repeats).mean(2)
report['run_speed'] = (means[:,:,1:5].min(2).sum(0)/means[:,:,5].sum(0)).tolist()
report['accuracy'] = {a:np.mean([s[a][0] for s in scores]) for a in 'DAC'}
report['exact'] = {a:sum(s[a+'_exact'] for s in scores) for a in 'DC'}
logs = list(map(json.loads,open(root/'acquired.jsonl')))
report['build_ms'] = {k:np.mean([r[k] for r in logs])/1e6 for k in ('total_ns','teacher_ns','compile_ns')}
print(report['run_speed'],report['accuracy'],report['exact'],report['build_ms'])
print(report['H2'],report['speed'])
with (root/'audit.json').open('x') as fh:
    print(json.dumps(report,indent=2),file=fh)
