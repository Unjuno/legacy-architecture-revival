"""Check paired R237 executions and bootstrap the fastest teacher."""
import json
from pathlib import Path
import sys
import random

import numpy as np

root = Path(sys.argv[1])
replay = len(sys.argv)==4 and sys.argv[2]=='--r244'
seeds = range(24201,24204) if replay else range(23701,23704)
grouped = replay or sys.argv[2:]==['--r238']
base = Path(sys.argv[3]) if replay else Path('results/r237') if grouped else root
scores = list(map(json.loads,(base/'scores.jsonl').open()))
assert len(scores)==768
arms = 'DGJCdc' if grouped else 'DIPAGC'
teachers = 'GJ' if grouped else 'IPAG'
teacher_slice = slice(1,1+len(teachers))
student = arms[-1]
bounds = []
report = {}
all_times = []
gates = []
repeats = []
for i,seed in enumerate(seeds):
    group = scores[i*256:i*256+256]
    peaks = json.load(open(root/f'{seed}.peak'))+json.load(open(root/'repeat'/f'{seed}.peak'))
    runs = list(map(json.loads,open(root/'repeat'/f'{seed}.jsonl')))
    refs = list(map(json.loads,open(base/f'{seed}.jsonl')))
    if grouped:
        first = list(map(json.loads,open(root/f'{seed}.jsonl')))
        primary = []
        for r,ref in zip(first,refs,strict=True):
            assert r['key']==ref['key']
            rng = random.Random(r['key']+500000000)
            rng.choices(b'ab',k=70*64)
            order = rng.sample(arms,6)
            assert [a for a,t in r['samples']]==sum([order[j:]+order[:j] for j in range(6)],[])
            task = []
            for a in arms:
                assert r['outputs'][a]==ref['outputs']['A' if a in teachers else a.upper()]
                values = [v for label,v in r['samples'] if label==a]
                assert len(values)==6 and min(values)>0
                task.append(np.mean(values)/16)
            primary.append(task)
        primary = np.array(primary)
    times = []
    for r,ref,s in zip(runs,refs,group,strict=True):
        key = r['key']
        assert key==ref['key']==s['key']
        rng = random.Random(key+700000000)
        order = rng.sample(arms,6)
        assert [a for a,t in r['samples']]==sum([order[j:]+order[:j] for j in range(6)],[])
        task = []
        for a in arms:
            k = 'A' if a in teachers else a.upper()
            assert r['outputs'][a]==ref['outputs'][k]
            values = [v for label,v in r['samples'] if label==a]
            assert len(values)==6 and min(values)>0
            task.append(np.mean(values)/16)
        times.append(task)
    times = np.array(times)
    if not grouped:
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
    lo,hi = np.quantile(draws[:,5]/draws[:,teacher_slice].min(1),[.00625,.99375])
    block['fastest'] = min(teachers,key=lambda a:block[a]['mean_us'])
    block['ratio'] = [times[:,5].mean()/times[:,teacher_slice].mean(0).min(),lo,hi]
    flags.extend([1 if lo<hi<=.5 else -1 if lo>.5 else 0,
                  1 if block[student]['peak_KiB']<=min(block[a]['peak_KiB'] for a in teachers) else -1,1])
    if grouped:
        ci = np.quantile(draws[:,5]/draws[:,3],[.025,.975]).tolist()
        bounds.append(ci)
        block['grouped_over_plain'] = [times[:,5].sum()/times[:,3].sum(),*ci]
        print(block['grouped_over_plain'])
    block['checks'] = flags
    gates.append(flags)
    print(seed,block['fastest'],block['ratio'],flags,[block[a]['peak_KiB'].item() for a in arms])
if grouped:
    report['H02'] = ('PASS' if all(lo<hi<=.9 for lo,hi in bounds) else
                     'FAIL' if all(lo>.9 for lo,hi in bounds) else 'UNCERTAIN')
    print('H02',report['H02'])
gates = np.array(gates)
report['H2'] = 'PASS' if np.all(gates==1) else 'FAIL' if np.any(np.all(gates==-1,axis=0)) else 'UNCERTAIN'
times = np.concatenate(all_times)
for name,subset in [('all',times),('majority',times[[bool(s['dominant']) for s in scores]]),
                    ('unresolved',times[[not s['dominant'] for s in scores]])]:
    report[name] = dict(n=len(subset),mean_us=dict(zip(arms,subset.mean(0)/1000)))
    print(name,report[name])
report['speed'] = sum(report[s][report[s]['fastest']]['mean_us'] for s in seeds)/3/report['all']['mean_us'][student]
means = np.stack(repeats).mean(2)
report['run_speed'] = (means[:,:,teacher_slice].min(2).sum(0)/means[:,:,5].sum(0)).tolist()
report['accuracy'] = {a:np.mean([s[a][0] for s in scores]) for a in 'DAC'}
report['exact'] = {a:sum(s[a+'_exact'] for s in scores) for a in 'DC'}
logs = list(map(json.loads,open(base/'acquired.jsonl')))
report['build_ms'] = {k:np.mean([r[k] for r in logs])/1e6 for k in ('total_ns','teacher_ns','compile_ns')}
print(report['run_speed'],report['accuracy'],report['exact'],report['build_ms'])
print(report['H2'],report['speed'])
with (root/'audit.json').open('x') as fh:
    print(json.dumps(report,indent=2),file=fh)
